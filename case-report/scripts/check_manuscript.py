#!/usr/bin/env python3
"""증례보고 원고(manuscript.md)를 case.json과 대조해 점검한다.

사용법:
    python check_manuscript.py manuscript.md case.json \
        [--abstract-limit 250] [--main-limit 2000] [--ref-limit 20] [--json]

점검하는 것
  오류(고쳐야 함)
    - 존재하지 않는 fact 번호
    - 본문 인용 번호와 참고문헌 목록의 불일치
    - 실제 날짜·주민번호 등 식별정보
    - 분량 제한 초과
    - CARE 필수 섹션·요소 누락
  경고(하나씩 판단)
    - 근거 표시가 없는 증례 문장
    - 근거 fact에 없는 숫자 (계산한 값이면 정상)
    - 과장된 인과 표현, 환자를 탓하는 표현
    - [MISSING] / [VERIFY] / [AUTHOR] 자리표시
    - 검증되지 않은 참고문헌

종료 코드: 오류가 있으면 1.
"""
import argparse
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from deid_scan import scan_text
except Exception:  # deid_scan.py가 없어도 나머지 점검은 한다
    scan_text = None

FACT_TAG = re.compile(r"\[(F\d+(?:\s*[,;]\s*F\d+)*)\]")
CITE_TAG = re.compile(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\]")
PLACEHOLDER = re.compile(r"\[(MISSING|VERIFY|AUTHOR)\b[^\]]*\]")
NUMBER = re.compile(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?")
THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")
ABBREV = re.compile(r"\b(e\.g|i\.e|vs|Fig|No|Dr|approx|et al|cf|ca|St)\.\s")

CASE_HEADINGS = re.compile(
    r"case (presentation|report|description)|^case$|^patient information|^clinical findings|^timeline|"
    r"^diagnostic assessment|^therapeutic intervention|^follow-up and outcomes|^(treatment|outcome)", re.I)
MAIN_EXCLUDE = re.compile(
    r"abstract|declaration|reference|table|figure|acknowledg|keyword|title page|supplement|"
    r"abbreviation|ethic|consent|funding|competing|contribution|availability", re.I)

OVERCLAIM = [
    (r"\bcured?\b", "cured → 'symptoms resolved' 등으로"),
    (r"\bprove[ds]?\b|\bproven\b", "proved → 'was associated with'"),
    (r"\bdemonstrat\w+ (the )?(efficacy|effectiveness)", "효과를 입증했다는 표현"),
    (r"\b(is|was|are|were) (highly |very )?effective\b", "'effective' 단정"),
    (r"\bsafe and effective\b", "'safe and effective' 단정"),
    (r"\bmiracle|miraculous|dramatic(ally)?|remarkabl[ey]|amazing\b", "과장 형용사 → 수치로"),
    (r"\bfirst (case|report) ever\b", "'first ever' → 'to our knowledge' + 검색 범위"),
    (r"\b(statistically )?significant(ly)?\b", "'significant'는 통계적 의미로 오해됨 → 'clinically meaningful'(MCID 인용) 또는 수치"),
    (r"\bdue to the (treatment|intervention|acupuncture|herbal)", "인과 단정 → 'following', 'temporally associated with'"),
    (r"\bno side effects?\b", "'no side effects' → 'no adverse events were observed/reported' + 확인 방법"),
]
BLAMING = [
    (r"\bdenie[ds]\b", "denied → 'reported no'"),
    (r"\bcomplain(ed|s|ing)? of\b", "complained of → 'reported'"),
    (r"\bnon-?complian\w+", "non-compliant → 'did not take … as prescribed'"),
    (r"\bfailed (the |prior |previous )?(treatment|therapy)", "failed treatment → 'did not respond to'"),
    (r"\bsuffer(s|ed|ing)? from\b", "suffering from → 'had' / 'with'"),
]


def strip_md(text):
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = FACT_TAG.sub("", text)
    text = CITE_TAG.sub("", text)
    text = re.sub(r"[*_`#>|]", " ", text)
    return text


def count_words(text):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./%-]*", strip_md(text)))


def parse_sections(md):
    """## 제목 기준으로 나눈다. 반환: [(제목, 본문, 시작 줄)]"""
    sections, title, buf, start = [], "_front", [], 1
    for i, line in enumerate(md.splitlines(), 1):
        m = re.match(r"^##\s+(.*)", line)
        if m and not line.startswith("###"):
            sections.append((title, "\n".join(buf), start))
            title, buf, start = m.group(1).strip(), [], i
        else:
            buf.append(line)
    sections.append((title, "\n".join(buf), start))
    return sections


def split_units(body):
    """문장과 표의 행을 '사실 단위'로 나눈다."""
    units = []
    for para in re.split(r"\n\s*\n", body):
        lines = [l for l in para.splitlines() if l.strip()]
        if not lines:
            continue
        if all(l.lstrip().startswith("|") for l in lines):
            for l in lines[2:]:  # 머리글과 구분선 제외
                units.append(("row", l.strip()))
            continue
        text = " ".join(l.strip() for l in lines if not l.startswith("#") and not l.lstrip().startswith("|"))
        text = re.sub(r"^\*\*[^*]+:\*\*\s*", "", text)  # '**Background:**' 같은 머리말
        text = ABBREV.sub(lambda m: m.group(0).replace(". ", ".@@ABBR@@"), text)
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[\"'])", text):
            s = s.replace("@@ABBR@@", " ").strip()
            if len(s) > 3:
                units.append(("sentence", s))
    return units


def norm(num):
    try:
        f = float(num)
    except ValueError:
        return num
    return f"{f:g}"


def numbers_in(text):
    text = FACT_TAG.sub("", text)
    text = CITE_TAG.sub("", text)
    text = PLACEHOLDER.sub("", text)
    text = re.sub(r"\b(Table|Figure|Fig\.?)\s*\d+[A-Za-z]?", "", text)
    text = THOUSANDS.sub("", text)  # 1,210 → 1210
    text = re.sub(r"(?<![\w.])\d{1,2}[a-g]\b\.?", "", text)  # 체크리스트 항목 번호(1a, 10d)
    text = re.sub(r"\(\s*\d+\s*[-–]\s*\d+\s*\)", "", text)  # 척도 범위 (0-10)
    text = re.sub(r"^\|\s*\d{1,2}\.?\s*\|", "|", text)  # 표 첫 칸의 항목 번호
    return {norm(n) for n in NUMBER.findall(text)}


def allowed_numbers(fact_ids, facts, case):
    allowed = set()
    days = set()
    for fid in fact_ids:
        f = facts.get(fid)
        if not f:
            continue
        for key in ("text", "text_original"):
            allowed |= {norm(n) for n in NUMBER.findall(THOUSANDS.sub("", str(f.get(key, ""))))}
        if isinstance(f.get("day"), (int, float)):
            days.add(f["day"])
    for oc in case.get("outcomes", []):
        for v in oc.get("values", []):
            if v.get("fact") in fact_ids:
                allowed.add(norm(v["value"]))
                days.add(v["day"])
    for coll, keys in (("interventions", ("start_day", "end_day")), ("events", ("day",))):
        for item in case.get(coll, []):
            if set(item.get("facts", [])) & set(fact_ids):
                for k in keys:
                    if isinstance(item.get(k), (int, float)):
                        days.add(item[k])
                allowed |= {norm(n) for n in NUMBER.findall(str(item.get("detail", "")))}
    for d in days:  # 일수에서 계산한 주·개월도 허용
        d = abs(d)
        allowed |= {norm(d), norm(round(d / 7)), norm(round(d / 7, 1)), norm(round(d / 30.44)), norm(round(d / 365.25))}
    age = re.findall(r"\d+", str(case.get("patient", {}).get("age", "")))
    allowed |= {norm(a) for a in age}
    return allowed


def expand_cites(spec):
    nums = []
    for part in re.split(r"\s*,\s*", spec):
        m = re.match(r"(\d+)\s*[-–]\s*(\d+)$", part)
        if m:
            nums += list(range(int(m.group(1)), int(m.group(2)) + 1))
        elif part.strip().isdigit():
            nums.append(int(part))
    return nums


def check(md, case, limits):
    errors, warnings, notes = [], [], []
    facts = {f["id"]: f for f in case.get("facts", []) if "id" in f}
    sections = parse_sections(md)
    titles = [t for t, _, _ in sections]

    def find(pattern):
        return [(t, b, s) for t, b, s in sections if re.search(pattern, t, re.I)]

    # --- 1. fact 번호 ---
    used = set()
    for m in FACT_TAG.finditer(md):
        for fid in re.split(r"\s*[,;]\s*", m.group(1)):
            used.add(fid)
            if fid not in facts:
                errors.append(f"존재하지 않는 근거 번호 [{fid}] — case.json에 없습니다.")
    inferred = sorted(fid for fid in used if facts.get(fid, {}).get("inferred"))
    if inferred:
        notes.append("해석·추정으로 표시된 fact를 근거로 쓴 곳이 있습니다(저자 확인 필요): " + ", ".join(inferred))
    unused = [fid for fid, f in facts.items()
              if fid not in used and f.get("category") in
              ("diagnosis", "intervention", "outcome", "adverse_event", "test", "imaging")]
    if unused:
        notes.append("원고에 쓰이지 않은 주요 fact(일부러 뺐는지 확인): " + ", ".join(sorted(unused, key=lambda x: int(x[1:]))))

    # --- 2. 증례 문장의 근거 표시와 숫자 ---
    case_secs = [s for s in sections if CASE_HEADINGS.search(s[0])]
    if not case_secs:
        errors.append("'Case presentation' 섹션(## 제목)이 없습니다.")
    untagged, number_issues = [], []
    scan = [s for s in sections if s[0] != "_front" and not re.search(r"^references?$", s[0], re.I)]
    for title, body, _ in scan:
        is_abstract = bool(re.search(r"abstract", title, re.I))
        is_case = bool(CASE_HEADINGS.search(title))
        is_tables = bool(re.search(r"^tables?$", title, re.I))
        for kind, unit in split_units(body):
            if unit.startswith("**Keywords") or unit.lower().startswith("keywords"):
                continue
            tags = [fid for m in FACT_TAG.finditer(unit) for fid in re.split(r"\s*[,;]\s*", m.group(1))]
            plain = FACT_TAG.sub("", unit)
            if not tags:
                if not (is_abstract or is_case or is_tables):
                    continue  # 고찰 등은 근거 표시가 달린 문장의 숫자만 본다
                if is_tables and kind != "row":
                    continue
                if PLACEHOLDER.search(unit):
                    continue
                if re.search(r"\b(Table|Figure|Fig\.?)\s*\d", unit) and len(unit) < 220:
                    continue
                if is_abstract and not (numbers_in(unit) or re.search(r"\b(patient|she|he|presented)\b", unit, re.I)):
                    continue  # 초록의 배경·결론 문장
                if kind == "row" and (not numbers_in(unit) or CITE_TAG.search(unit)):
                    continue  # 숫자 없는 행, 문헌 요약표의 행(인용 번호가 근거)
                untagged.append((title, plain[:140]))
                continue
            extra = numbers_in(unit) - allowed_numbers(tags, facts, case)
            if extra:
                number_issues.append((title, sorted(extra, key=float), plain[:120], tags))
    for title, s in untagged:
        warnings.append(f"근거 표시 없는 문장 ({title}): “{s}”")
    for title, nums, s, tags in number_issues:
        warnings.append(f"근거 fact {tags}에 없는 숫자 {nums} ({title}): “{s}” — 계산한 값이면 정상, 아니면 확인")

    # --- 3. 자리표시 ---
    for kind, label in (("MISSING", "빠진 정보"), ("VERIFY", "확인 필요"), ("AUTHOR", "저자가 채울 것")):
        items = re.findall(r"\[" + kind + r"\b[^\]]*\]", md)
        if items:
            warnings.append(f"{label} {len(items)}곳: " + " / ".join(dict.fromkeys(items)))

    # --- 4. 인용과 참고문헌 ---
    ref_secs = find(r"^references?$")
    ref_nums, ref_lines = [], {}
    if not ref_secs:
        errors.append("'References' 섹션이 없습니다.")
    else:
        for line in ref_secs[0][1].splitlines():
            m = re.match(r"^\s*(\d+)[.)]\s+(.*)", line)
            if m:
                ref_nums.append(int(m.group(1)))
                ref_lines[int(m.group(1))] = m.group(2)
        if ref_nums != list(range(1, len(ref_nums) + 1)):
            errors.append("참고문헌 번호가 1부터 순서대로 이어지지 않습니다.")
    body_no_refs = "\n".join(b for t, b, _ in sections if not re.search(r"^references?$", t, re.I))
    cited_order = []
    for m in CITE_TAG.finditer(body_no_refs):
        for n in expand_cites(m.group(1)):
            if n not in cited_order:
                cited_order.append(n)
    for n in cited_order:
        if n not in ref_lines:
            errors.append(f"본문에서 인용한 [{n}]이 참고문헌 목록에 없습니다.")
    for n in ref_nums:
        if n not in cited_order:
            errors.append(f"참고문헌 {n}번이 본문에서 인용되지 않았습니다.")
    if cited_order and cited_order != sorted(cited_order):
        warnings.append("본문 인용 번호가 처음 나오는 순서대로가 아닙니다(Vancouver 양식이면 순서대로 매겨야 함).")
    abstract_only = []
    lit = {r.get("n"): r for r in case.get("literature", {}).get("references", []) if isinstance(r, dict)}
    for n, line in ref_lines.items():
        if "[VERIFY" in line:
            continue  # 자리표시 점검에서 이미 알림
        rec = lit.get(n)
        has_id = bool(re.search(r"doi|PMID|pmid|https?://", line))
        if rec is not None and not rec.get("verified"):
            warnings.append(f"참고문헌 {n}번: case.json에 '검증 안 됨'으로 기록돼 있습니다.")
        elif rec is None and not has_id:
            warnings.append(f"참고문헌 {n}번: DOI·PMID가 없고 검증 기록도 없습니다. 실제 존재하는지 확인하세요.")
        if rec is not None and rec.get("verified") and not rec.get("full_text_read"):
            abstract_only.append(str(n))
    if abstract_only:
        notes.append("초록만 확인한 참고문헌(저자가 원문을 읽어야 함): " + ", ".join(abstract_only) + "번")
    if limits.get("refs") and len(ref_nums) > limits["refs"]:
        errors.append(f"참고문헌 {len(ref_nums)}개 — 제한 {limits['refs']}개 초과.")

    # --- 5. 분량 ---
    abstract = find(r"^abstract")
    abstract_words = 0
    if abstract:
        body = re.sub(r"\*\*Keywords?:?\*\*.*", "", abstract[0][1], flags=re.I)
        abstract_words = count_words(body)
    main_words = sum(count_words(b) for t, b, _ in sections if t != "_front" and not MAIN_EXCLUDE.search(t))
    notes.append(f"분량: 초록 {abstract_words}단어, 본문 {main_words}단어, 참고문헌 {len(ref_nums)}개")
    if limits.get("abstract") and abstract_words > limits["abstract"]:
        errors.append(f"초록 {abstract_words}단어 — 제한 {limits['abstract']}단어 초과.")
    if limits.get("main") and main_words > limits["main"]:
        errors.append(f"본문 {main_words}단어 — 제한 {limits['main']}단어 초과.")

    # --- 6. CARE 필수 요소 ---
    m = re.search(r"^#\s+(.+)$", md, re.M)
    title_line = m.group(1) if m else ""
    if not title_line:
        errors.append("제목(# 한 줄)이 없습니다.")
    elif not re.search(r"case (report|series)", title_line, re.I):
        errors.append("제목에 'case report'가 없습니다 (CARE 1).")
    kw = re.search(r"\*\*Keywords?:?\*\*:?\s*(.+)", md, re.I)
    if not kw:
        errors.append("Keywords 줄이 없습니다 (CARE 2).")
    else:
        kws = [k.strip() for k in re.split(r"[;,]", kw.group(1)) if k.strip()]
        if not 2 <= len(kws) <= 8:
            warnings.append(f"핵심어가 {len(kws)}개입니다. CARE는 2~5개를 권하지만 저널 규정이 우선입니다.")
        if not any("case report" in k.lower() for k in kws):
            warnings.append("핵심어에 'case report'가 없습니다 (CARE 2).")
    required = [
        (r"^abstract", "Abstract (CARE 3)"),
        (r"^(introduction|background)", "Introduction (CARE 4)"),
        (r"^discussion", "Discussion (CARE 11)"),
    ]
    if not find(r"^conclusions?"):
        warnings.append("Conclusion 섹션이 없습니다(저널이 요구하지 않으면 무방. 그 경우 고찰 끝에 핵심 교훈이 있어야 함).")
    for pattern, label in required:
        if not find(pattern):
            errors.append(f"{label} 섹션이 없습니다.")
    if not re.search(r"timeline|Table\s*1|Figure\s*1", md, re.I):
        errors.append("타임라인(표 또는 그림)이 언급되지 않았습니다 (CARE 7).")
    if not re.search(r"informed consent|consent for publication|consent was obtained|\[MISSING[^\]]*(consent|동의)", md, re.I):
        errors.append("환자 동의 문장이 없습니다 (CARE 13).")
    if not re.search(r"adverse (event|effect|reaction)", md, re.I):
        warnings.append("이상반응에 관한 문장이 없습니다. 없었더라도 명시해야 합니다 (CARE 10d).")
    if not re.search(r"patient('?s)?[ -]perspective", md, re.I):
        warnings.append("환자 관점(Patient perspective) 섹션이 없습니다 (CARE 12, 권장).")
    if not re.search(r"limitation", md, re.I):
        warnings.append("한계(limitations)에 관한 서술이 없습니다 (CARE 11a).")
    if not re.search(r"\bCARE\b", md):
        warnings.append("CARE 지침을 따랐다는 문장과 인용이 없습니다(대부분의 저널이 요구).")

    # --- 7. 표현 ---
    prose = "\n".join(b for t, b, _ in sections if not re.search(r"^references?$", t, re.I))
    for patterns, label in ((OVERCLAIM, "과장·단정 표현"), (BLAMING, "환자를 탓하는 표현")):
        for pattern, advice in patterns:
            hits = [m.group(0) for m in re.finditer(pattern, prose, re.I)]
            if hits:
                warnings.append(f"{label} “{hits[0]}” {len(hits)}곳 — {advice}")

    # --- 8. 식별정보 ---
    if scan_text:
        for f in scan_text(md):
            msg = f"{f['line']}행 {f['desc']}"
            if f["level"] == "high":
                errors.append(f"식별정보: {msg} — 삭제하거나 상대 시점으로 바꾸세요.")
            elif f["kind"] not in ("facility", "url"):
                warnings.append(f"식별정보 확인: {msg}")

    # --- 9. 남은 질문 ---
    open_gaps = [g for g in case.get("gaps", []) if g.get("status", "open") == "open"]
    crit = [g for g in open_gaps if g.get("priority") == "critical"]
    if open_gaps:
        notes.append(f"답을 기다리는 질문 {len(open_gaps)}개(필수 {len(crit)}개).")

    return {"errors": errors, "warnings": warnings, "notes": notes,
            "counts": {"abstract_words": abstract_words, "main_words": main_words, "references": len(ref_nums)}}


def main():
    ap = argparse.ArgumentParser(description="증례보고 원고 점검")
    ap.add_argument("manuscript")
    ap.add_argument("case_json")
    ap.add_argument("--abstract-limit", type=int, default=0)
    ap.add_argument("--main-limit", type=int, default=0)
    ap.add_argument("--ref-limit", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    with open(args.manuscript, encoding="utf-8") as fh:
        md = fh.read()
    with open(args.case_json, encoding="utf-8") as fh:
        case = json.load(fh)
    result = check(md, case, {"abstract": args.abstract_limit, "main": args.main_limit, "refs": args.ref_limit})

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for key, label in (("errors", "오류 — 고쳐야 합니다"), ("warnings", "경고 — 하나씩 판단하세요"), ("notes", "참고")):
            items = result[key]
            print(f"\n■ {label} ({len(items)})")
            for item in items:
                print(f"  - {item}")
        print()
        if result["errors"]:
            print("오류를 고친 뒤 다시 돌리세요.")
        else:
            print("오류 없음. 경고를 검토한 뒤 내보내기로 넘어가세요.")
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
