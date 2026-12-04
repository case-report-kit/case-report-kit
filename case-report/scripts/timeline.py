#!/usr/bin/env python3
"""case.json에서 타임라인 표와 학술지 형식의 경과 그림을 만든다.

사용법:
    python timeline.py case.json --out-dir figures
        [--unit auto|day|week|month] [--no-figure] [--value-labels] [--grayscale]

산출물:
    timeline.md                원고 Table 1에 붙일 표(근거 fact 번호 포함)
    figure_course.png          Word 원고에 넣는 그림 (300 dpi)
    figure_course.tiff         저널 제출용 (600 dpi, LZW 압축)
    figure_course.pdf          저널 제출용 벡터 파일
    figure_course_legend.md    그림 설명 초안

그림 형식 (학술지 관행)
    - 산세리프 글꼴(Arial), 8 pt, 격자선 없음, 위·오른쪽 테두리 없음
    - 패널 표기 A, B, C …
    - 색맹 대응 색(Okabe–Ito) + 지표마다 다른 표식·선 모양 → 흑백 인쇄에서도 구별됨
    - 폭: 패널 1~2개는 1.5단(114 mm), 3개 이상은 2단(174 mm) 2열 배치
    - 치료 기간은 각 패널에 옅은 회색 띠로, 중재별 기간은 맨 아래 패널에 막대로 표시

case.json에서 읽는 것
    events[]         day, label, detail, facts
    interventions[]  name, start_day, end_day, detail, facts
                     ongoing_before: true  → Day 0 이전부터 계속하던 치료(시작일 불명 포함)
                     ongoing_after: true   → 마지막 추적 시점에도 계속 중
                     background: true      → 기저 약물 등. 회색 띠(치료 기간) 계산에서 뺀다
    outcomes[]       measure, unit, values[{day, value, fact}]
                     reference_upper / reference_lower → 정상 상·하한 점선
                     panel: "이름"  → 같은 이름끼리 한 패널에 그린다(없으면 단위가 같은 것끼리)

그림의 가로축은 치료·평가가 이루어진 기간에 맞춘다. 그보다 훨씬 이전의 사건(몇 년 전 발병 등)은
표에만 넣고 그림에서는 뺀다. 그림의 글자는 영어다.
"""
import argparse
import json
import math
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MM = 1 / 25.4
# Okabe–Ito 색맹 대응 팔레트
PALETTE = ["#000000", "#D55E00", "#0072B2", "#009E73", "#CC79A7", "#E69F00"]
GRAYS = ["#000000", "#555555", "#888888", "#000000", "#555555", "#888888"]
MARKERS = ["o", "s", "^", "D", "v", "X"]
LINESTYLES = ["-", "--", "-.", ":", "-", "--"]


def load_case(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def window(case):
    """그림의 가로 범위: 평가 시점과 (Day 0 이후의) 중재 기간."""
    days = []
    for oc in case.get("outcomes", []):
        days += [v["day"] for v in oc.get("values", []) if is_num(v.get("day"))]
    early = []
    for iv in case.get("interventions", []):
        for key in ("start_day", "end_day"):
            if is_num(iv.get(key)):
                (days if iv[key] >= 0 else early).append(iv[key])
    early += [e["day"] for e in case.get("events", []) if is_num(e.get("day")) and e["day"] < 0]
    if not days:
        days = [e["day"] for e in case.get("events", []) if is_num(e.get("day"))] or [0]
    lo, hi = min(days + [0]), max(days + [0])
    # Day 0 직전의 일(원인 약물 복용 등)은 그림에 넣는다. 치료 기간보다 더 먼 과거는 표에만 둔다.
    reach = max(hi - lo, 14)
    near = [d for d in early if -d <= reach]
    if near:
        lo = min(lo, min(near))
    return lo, hi


def pick_unit(span, unit):
    if unit != "auto":
        return unit
    if span <= 21:
        return "day"
    if span <= 180:
        return "week"
    return "month"


def to_unit(day, unit):
    return {"day": day, "week": day / 7.0, "month": day / 30.44}[unit]


def time_label(day, unit):
    """표에 쓸 시점 표기."""
    if day == 0:
        return "Day 0"
    if day < 0:
        d = -day
        if d >= 365:
            y = d / 365.25
            return f"About {y:.0f} year{'s' if round(y) != 1 else ''} before day 0"
        if d >= 60:
            return f"About {d / 30.44:.0f} months before day 0"
        if d >= 14 and d % 7 == 0:
            return f"{d // 7} weeks before day 0"
        return f"{d} day{'s' if d != 1 else ''} before day 0"
    if unit == "week" and day % 7 == 0:
        return f"Week {day // 7}"
    if unit == "month":
        m = day / 30.44
        return f"Day {day} (month {m:.0f})" if abs(m - round(m)) < 0.2 and round(m) >= 1 else f"Day {day}"
    return f"Day {day}"


def fact_tag(ids):
    ids = list(dict.fromkeys(i for i in (ids or []) if i))
    return "[" + ",".join(ids) + "]" if ids else ""


def physical_unit(u):
    """mg/dL, U/L, %, mm 같은 물리 단위인가('0-10', 'score'는 아님)."""
    u = str(u or "")
    return u == "%" or "/" in u or u in ("mm", "cm", "kg", "mmHg", "°", "degrees")


def build_rows(case):
    """타임라인 표의 행: (day, 정렬순서, 종류, 내용, fact들)."""
    rows = []
    for ev in case.get("events", []):
        if not is_num(ev.get("day")):
            continue
        text = ev.get("label", "")
        if ev.get("detail"):
            text += f": {ev['detail']}"
        rows.append((ev["day"], 0, "Event", text, ev.get("facts", [])))
    for iv in case.get("interventions", []):
        detail = f" ({iv['detail']})" if iv.get("detail") else ""
        facts = iv.get("facts", [])
        start, end = iv.get("start_day"), iv.get("end_day")
        before, after = iv.get("ongoing_before"), iv.get("ongoing_after")
        if before:
            rows.append((0, 1, "Intervention", f"{iv['name']} ongoing from before day 0{detail}", facts))
        elif is_num(start):
            if is_num(end) and end != start or after:
                rows.append((start, 1, "Intervention", f"{iv['name']} started{detail}", facts))
            else:
                rows.append((start, 1, "Intervention", f"{iv['name']}{detail}", facts))
        if is_num(end) and not after and (before or (is_num(start) and end != start)):
            rows.append((end, 3, "Intervention", f"{iv['name']} ended", facts))
    by_day = {}
    for oc in case.get("outcomes", []):
        for v in oc.get("values", []):
            if not is_num(v.get("day")):
                continue
            u = str(oc.get("unit") or "")
            unit = (u if u in ("%", "°") else f" {u}") if physical_unit(u) else ""
            by_day.setdefault(v["day"], []).append((f"{oc['measure']} {v['value']:g}{unit}", v.get("fact")))
    for day, items in by_day.items():
        rows.append((day, 2, "Assessment", "; ".join(t for t, _ in items), [f for _, f in items]))
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def write_table(case, unit, out_path):
    rows = build_rows(case)
    lines = [
        "**Table 1.** Timeline of the clinical course",
        "",
        "| Time point | Type | Event | Source |",
        "|---|---|---|---|",
    ]
    for day, _, kind, text, facts in rows:
        lines.append(f"| {time_label(day, unit)} | {kind} | {text} | {fact_tag(facts)} |")
    day0 = case.get("meta", {}).get("day0_definition", "first visit")
    ongoing = [iv["name"] for iv in case.get("interventions", []) if iv.get("ongoing_after")]
    note = f"Day 0 = {day0}."
    if ongoing:
        note += " Still ongoing at last follow-up: " + ", ".join(ongoing) + "."
    lines += ["", note]
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return len(rows)


def group_panels(outcomes):
    """같은 panel 이름, 없으면 같은 단위끼리 한 패널."""
    groups, order = {}, []
    for o in outcomes:
        key = o.get("panel") or ("unit:" + str(o.get("unit", "")))
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(o)
    return [(k, groups[k]) for k in order][:6]


def nice_ticks(ax, x_lo, x_hi, unit):
    from matplotlib.ticker import MaxNLocator, MultipleLocator
    span = x_hi - x_lo
    if unit == "week" and span <= 16:
        ax.xaxis.set_major_locator(MultipleLocator(2 if span > 8 else 1))
    elif unit == "week" and span <= 40:
        ax.xaxis.set_major_locator(MultipleLocator(4))
    else:
        ax.xaxis.set_major_locator(MaxNLocator(nbins=7, integer=True))


def draw_figure(case, unit, out_path, lo_day, hi_day, value_labels=False, grayscale=False):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": 8,
        "axes.linewidth": 0.8,
        "axes.labelsize": 8,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "legend.fontsize": 7,
        "pdf.fonttype": 42,   # 글자를 글꼴 그대로 넣어 저널 편집 프로그램에서 수정 가능하게
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })
    colors = GRAYS if grayscale else PALETTE

    outcomes = [o for o in case.get("outcomes", [])
                if len([v for v in o.get("values", []) if is_num(v.get("day"))]) >= 2]
    interventions = [i for i in case.get("interventions", [])
                     if is_num(i.get("start_day")) or i.get("ongoing_before")]
    margin_days = max((hi_day - lo_day) * 0.06, 1)
    events_all = [e for e in case.get("events", []) if is_num(e.get("day"))]
    events = [e for e in events_all if lo_day <= e["day"] <= hi_day + margin_days]
    omitted = [e for e in events_all if e not in events]
    if not outcomes and not interventions:
        return False

    x_lo = to_unit(min([lo_day] + [e["day"] for e in events]), unit)
    x_hi = to_unit(max([hi_day] + [e["day"] for e in events]), unit)
    pad = (x_hi - x_lo) * 0.05 or 0.5

    # 옅은 회색 띠: 이 증례의 주된 치료 기간(기저 약물과 '이전부터 계속'은 제외)
    active = [i for i in interventions
              if not i.get("background") and not i.get("ongoing_before")
              and is_num(i.get("start_day")) and i["start_day"] >= 0
              and (is_num(i.get("end_day")) and i["end_day"] > i["start_day"])]
    band = None
    if active:
        band = (to_unit(min(i["start_day"] for i in active), unit),
                to_unit(max(i["end_day"] for i in active), unit))

    panels = group_panels(outcomes)
    n = len(panels)
    ncols = 2 if n >= 3 else 1
    nrows = math.ceil(n / ncols) if n else 0
    has_iv = bool(interventions or events)
    width = (174 if ncols == 2 else 114) * MM
    panel_h = 1.9 if ncols == 2 else 2.1
    iv_h = (0.2 * max(len(interventions), 1) + 0.55 + (0.3 if events else 0)) if has_iv else 0
    fig = plt.figure(figsize=(width, panel_h * nrows + iv_h + 0.25), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.06, w_pad=0.06, hspace=0.04, wspace=0.04)
    gs = fig.add_gridspec(nrows + (1 if has_iv else 0), ncols,
                          height_ratios=[panel_h] * nrows + ([iv_h] if has_iv else []))
    xlabel = {"day": "days", "week": "weeks", "month": "months"}[unit]
    day0 = case.get("meta", {}).get("day0_definition", "first visit")
    letters = "ABCDEFGH"
    axes = []

    for idx, (key, items) in enumerate(panels):
        ax = fig.add_subplot(gs[idx // ncols, idx % ncols])
        axes.append(ax)
        if band:
            ax.axvspan(band[0], band[1], color="#000000", alpha=0.06, linewidth=0, zorder=0)
        for k, o in enumerate(items):
            vals = sorted((v for v in o["values"] if is_num(v.get("day"))), key=lambda v: v["day"])
            xs = [to_unit(v["day"], unit) for v in vals]
            ys = [v["value"] for v in vals]
            color = colors[k % 6]
            ax.plot(xs, ys, marker=MARKERS[k % 6], linestyle=LINESTYLES[k % 6], color=color,
                    linewidth=1.2, markersize=4.5, markeredgewidth=0.9,
                    markerfacecolor=color if k % 2 == 0 else "white", markeredgecolor=color,
                    label=o["measure"], clip_on=False, zorder=3)
            if value_labels:
                for x, y in zip(xs, ys):
                    ax.annotate(f"{y:g}", (x, y), textcoords="offset points",
                                xytext=(0, 5) if k % 2 == 0 else (0, -10),
                                ha="center", fontsize=6.5, color=color)
            for rkey, word in (("reference_upper", "ULN"), ("reference_lower", "LLN")):
                if is_num(o.get(rkey)):
                    ax.axhline(o[rkey], color=color, linewidth=0.7, linestyle=(0, (4, 3)), zorder=1)
                    ax.annotate(word if len(items) == 1 else f"{word} ({o['measure']})",
                                (x_hi + pad, o[rkey]), textcoords="offset points", xytext=(-1, 2),
                                ha="right", fontsize=6, color=color)
        unit_label = str(items[0].get("unit") or "")
        if len(items) == 1:
            ylabel = items[0]["measure"] + (f" ({unit_label})" if unit_label else "")
        else:
            name = "" if key.startswith("unit:") else key
            generic = "Angle" if unit_label in ("°", "degrees") else ("Value" if physical_unit(unit_label) else "Score")
            ylabel = (name or generic) + (f" ({unit_label})" if unit_label else "")
            # 범례는 그래프 위쪽 바깥에 둔다(선과 겹치지 않게).
            ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.0),
                      ncol=len(items) if sum(len(o["measure"]) for o in items) <= (36 if ncols == 2 else 50) else 2,
                      handlelength=2.4, columnspacing=1.2,
                      borderaxespad=0.2, handletextpad=0.5)
        if len(ylabel) > 24 and " (" in ylabel:  # 긴 축 이름은 단위 앞에서 줄을 바꾼다
            ylabel = ylabel.replace(" (", chr(10) + "(", 1)
        ax.set_ylabel(ylabel)
        lo, hi = ax.get_ylim()
        ax.set_ylim(0 if lo >= 0 else lo, hi + (hi - max(lo, 0)) * 0.08)
        ax.set_xlim(x_lo - pad, x_hi + pad)
        nice_ticks(ax, x_lo, x_hi, unit)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        last_row = idx // ncols == nrows - 1 or idx + ncols >= n
        if last_row and not has_iv:
            ax.set_xlabel(f"Time since {day0} ({xlabel})")
        elif not last_row or has_iv:
            ax.set_xlabel(f"Time ({xlabel})" if ncols == 2 else "")
            if ncols == 1:
                ax.tick_params(labelbottom=False)
        ax.text(-0.16 if ncols == 2 else -0.13, 1.04, letters[idx], transform=ax.transAxes, fontsize=10,
                fontweight="bold", ha="left", va="bottom")

    if has_iv:
        ax = fig.add_subplot(gs[nrows, :])
        n_iv = len(interventions)
        for k, iv in enumerate(interventions):
            y = n_iv - 1 - k
            shade = "#B0B0B0" if iv.get("background") or iv.get("ongoing_before") else "#404040"
            start_day = lo_day - margin_days * 2 if iv.get("ongoing_before") else iv["start_day"]
            end_day = iv.get("end_day")
            if iv.get("ongoing_after") or (iv.get("ongoing_before") and end_day is None):
                end_day = hi_day + margin_days * 2
            start = max(to_unit(start_day, unit), x_lo - pad)
            if end_day is None or (end_day == iv.get("start_day") and not iv.get("ongoing_after")):
                ax.plot([start], [y], marker="D", color=shade, markersize=4.5, clip_on=False)
                continue
            end = min(to_unit(end_day, unit), x_hi + pad)
            ax.barh(y, end - start, left=start, height=0.55, color=shade, linewidth=0)
            if start <= x_lo - pad + 1e-9 and (iv.get("ongoing_before") or to_unit(start_day, unit) < x_lo - pad):
                ax.annotate("", xy=(start, y), xytext=(start + pad * 0.9, y),
                            arrowprops=dict(arrowstyle="-|>", color="white", lw=0.8, mutation_scale=7))
            if iv.get("ongoing_after") or (iv.get("ongoing_before") and iv.get("end_day") is None):
                ax.annotate("", xy=(end, y), xytext=(end - pad * 0.9, y),
                            arrowprops=dict(arrowstyle="-|>", color="white", lw=0.8, mutation_scale=7))
        ax.set_yticks(range(n_iv))
        ax.set_yticklabels([iv["name"] for iv in reversed(interventions)])
        ax.tick_params(axis="y", length=0)
        top = max(n_iv, 1) - 0.4
        ax.set_ylim(-0.6, top + 0.1)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ev_sorted = sorted(events, key=lambda e: e["day"])
        last_x, level = None, 0
        for num, ev in enumerate(ev_sorted, 1):
            x = to_unit(ev["day"], unit)
            level = (level + 1) % 3 if last_x is not None and abs(x - last_x) < (x_hi - x_lo) * 0.05 else 0
            last_x = x
            ytop = top + 0.25 + 0.42 * level
            ax.plot([x], [ytop], marker="v", color="black", markersize=4, clip_on=False)
            ax.annotate(str(num), (x, ytop), textcoords="offset points", xytext=(0, 3.5),
                        ha="center", fontsize=6.5)
            ax.set_ylim(-0.6, max(ax.get_ylim()[1], ytop + 0.5))
        ax.set_xlim(x_lo - pad, x_hi + pad)
        nice_ticks(ax, x_lo, x_hi, unit)
        ax.set_xlabel(f"Time since {day0} ({xlabel})")
        axes.append(ax)

    fig.align_ylabels([a for a in axes[:n] if a.get_subplotspec().colspan.start == 0])
    fig.canvas.draw()  # 배치를 확정한 뒤 아래 패널의 글자 위치를 잡는다
    if has_iv and n:
        pos0, posb = axes[0].get_position(), axes[-1].get_position()
        fig.text(pos0.x0 + (-0.16 if ncols == 2 else -0.13) * pos0.width, posb.y1 + 0.004, letters[n],
                 fontsize=10, fontweight="bold", ha="left", va="bottom")
    elif has_iv:
        fig.text(0.01, axes[-1].get_position().y1 + 0.004, letters[0], fontsize=10, fontweight="bold")
    stem = os.path.splitext(out_path)[0]
    fig.savefig(out_path, dpi=300)
    made = [out_path]
    try:
        fig.savefig(stem + ".tiff", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
        made.append(stem + ".tiff")
    except Exception as e:  # Pillow가 없으면 TIFF만 건너뛴다
        print(f"TIFF 생략: {e}")
    fig.savefig(stem + ".pdf")
    made.append(stem + ".pdf")
    plt.close(fig)

    # 그림 설명 초안
    parts = ["**Figure 1.** Clinical course. "]
    for idx, (key, items) in enumerate(panels):
        names = ", ".join(o["measure"] for o in items)
        parts.append(f"({letters[idx]}) {names}. ")
    if has_iv:
        parts.append(f"({letters[n]}) Periods of each intervention")
        if any(i.get("ongoing_before") or i.get("ongoing_after") for i in interventions):
            parts.append("; light gray bars with arrowheads indicate treatment that began before or continued beyond the period shown")
        parts.append(". ")
    if band:
        parts.append("The shaded area in each panel indicates the treatment period. ")
    if any(is_num(o.get("reference_upper")) or is_num(o.get("reference_lower")) for o in outcomes):
        parts.append("Dashed horizontal lines indicate the upper (ULN) or lower (LLN) limit of normal. ")
    if events:
        ev_sorted = sorted(events, key=lambda e: e["day"])
        parts.append("Numbered triangles indicate key events: " + "; ".join(
            f"{num}, {e.get('label', '')}" for num, e in enumerate(ev_sorted, 1)) + ". ")
    parts.append("[Spell out all abbreviations here.]")
    with open(stem + "_legend.md", "w", encoding="utf-8") as fh:
        fh.write("".join(parts) + "\n")
    return {"files": made, "omitted": [e.get("label", "") for e in omitted],
            "size_mm": (round(fig.get_figwidth() / MM), round(fig.get_figheight() / MM))}


def main():
    ap = argparse.ArgumentParser(description="타임라인 표와 학술지 형식 경과 그림 만들기")
    ap.add_argument("case_json")
    ap.add_argument("--out-dir", default="figures")
    ap.add_argument("--unit", choices=["auto", "day", "week", "month"], default="auto")
    ap.add_argument("--no-figure", action="store_true")
    ap.add_argument("--value-labels", action="store_true", help="각 점 옆에 값을 적는다(기본은 적지 않음)")
    ap.add_argument("--grayscale", action="store_true", help="흑백으로 그린다(컬러 게재료가 있는 저널)")
    args = ap.parse_args()

    case = load_case(args.case_json)
    if not (case.get("events") or case.get("interventions") or case.get("outcomes")):
        print("타임라인에 넣을 자료가 없습니다. case.json의 events / interventions / outcomes를 채우세요.")
        return 1
    lo_day, hi_day = window(case)
    unit = pick_unit(hi_day - lo_day, args.unit)

    os.makedirs(args.out_dir, exist_ok=True)
    table_path = os.path.join(args.out_dir, "timeline.md")
    n = write_table(case, unit, table_path)
    print(f"표: {table_path} ({n}행, 단위 {unit})")

    if not args.no_figure:
        fig_path = os.path.join(args.out_dir, "figure_course.png")
        try:
            result = draw_figure(case, unit, fig_path, lo_day, hi_day,
                                 value_labels=args.value_labels, grayscale=args.grayscale)
            if result is False:
                print("그림 생략: 2시점 이상 측정한 결과 지표나 중재 기간이 없습니다.")
            else:
                w, h = result["size_mm"]
                print(f"그림: {', '.join(os.path.basename(p) for p in result['files'])} ({w} × {h} mm)")
                print(f"그림 설명 초안: {os.path.splitext(fig_path)[0]}_legend.md")
                if result["omitted"]:
                    print("치료 기간보다 훨씬 이전이라 그림에서 뺀 사건(표에는 있음): " + ", ".join(result["omitted"]))
        except ImportError:
            print("그림 생략: matplotlib이 없습니다 (pip install matplotlib). 표는 만들어졌습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
