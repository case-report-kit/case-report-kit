#!/usr/bin/env python3
"""마크다운 원고를 투고용 Word 파일로 바꾼다.

사용법:
    python build_docx.py manuscript.md -o output/manuscript.docx [--line-numbers]
                         [--single-spaced] [--keep-tags] [--font "Times New Roman"] [--size 12]

하는 일
  - 근거 표시 [F1,F2]와 표의 'Source' 열을 지운다 (--keep-tags면 남긴다. 저자 검토용)
  - [MISSING …] [VERIFY …] [AUTHOR …] 자리표시를 노란 형광으로 칠한다
  - 2줄 간격, 쪽 번호, (선택) 줄 번호
  - 지원하는 마크다운: # ## ### 제목, 문단, **굵게**, *기울임*, <sup>위첨자</sup>, <sub>아래첨자</sub>,
    - 글머리표, 1. 번호 목록, | 표 |, ![설명](그림 경로), <!-- pagebreak -->

필요: python-docx (pip install python-docx)
"""
import argparse
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt
except ImportError:
    print("python-docx가 필요합니다: pip install python-docx", file=sys.stderr)
    sys.exit(2)

FACT_TAG = re.compile(r"\s*\[F\d+(?:\s*[,;]\s*F\d+)*\]")
INLINE = re.compile(
    r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|<sup>.+?</sup>|<sub>.+?</sub>|\[(?:MISSING|VERIFY|AUTHOR)\b[^\]]*\])")


def set_font(run, font, size=None):
    run.font.name = font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), "Malgun Gothic")
    if size:
        run.font.size = Pt(size)


def add_inline(paragraph, text, font, size, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        run = None
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("<sup>"):
            run = paragraph.add_run(part[5:-6])
            run.font.superscript = True
        elif part.startswith("<sub>"):
            run = paragraph.add_run(part[5:-6])
            run.font.subscript = True
        elif re.match(r"\[(MISSING|VERIFY|AUTHOR)\b", part):
            run = paragraph.add_run(part)
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            run = paragraph.add_run(part)
        if bold:
            run.bold = True
        set_font(run, font, size)


def add_field(paragraph, code):
    run = paragraph.add_run()
    for kind, text in (("begin", None), (None, code), ("end", None)):
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._element.append(el)
    return run


def split_row(line):
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


FLOAT_HEAD = re.compile(r"^\*\*(Table|Figure|Fig\.?)\s*(\d+)[.:]?\*\*", re.I)
SECTION = re.compile(r"^##\s+(.*)$")


def place_floats(text, base_dir):
    """맨 뒤 'Tables' / 'Figure legends' 섹션의 표와 그림을 본문에서 처음 언급된 문단 바로 뒤로 옮긴다.

    - 표: 제목(**Table N.** …) → 표 → 각주 순서로 넣는다.
    - 그림: 그림 파일 → 설명(**Figure N.** …) 순서로 넣는다. 그림 파일은 설명 아래의
      ![](경로) 줄에서 찾고, 없으면 Figure 1에 한해 figures/figure_course.png를 쓴다.
    - 본문에서 언급되지 않은 표·그림은 원래 자리(맨 뒤)에 남긴다.
    반환: (새 마크다운, 배치 내역 목록)
    """
    lines = text.split("\n")
    # 섹션 나누기
    sections, cur = [], {"title": None, "lines": []}
    for line in lines:
        m = SECTION.match(line)
        if m and not line.startswith("###"):
            sections.append(cur)
            cur = {"title": m.group(1).strip(), "lines": [line]}
        else:
            cur["lines"].append(line)
    sections.append(cur)

    def kind_of(title):
        if title is None:
            return "front"
        t = title.lower()
        if re.match(r"^tables?$", t):
            return "tables"
        if re.match(r"^(figure legends?|figures?|figure captions?)$", t):
            return "figures"
        if re.match(r"^(abstract|references?|declarations?)", t):
            return "skip"
        return "body"

    # 표·그림 묶음 떼어내기
    floats = {}  # ("table", 1) → [줄…]
    for sec in sections:
        kind = kind_of(sec["title"])
        if kind not in ("tables", "figures"):
            continue
        key, block, rest = None, [], []
        for line in sec["lines"][1:]:
            m = FLOAT_HEAD.match(line.strip())
            if m:
                if key:
                    floats[key] = block
                key = ("table" if m.group(1).lower().startswith("t") else "figure", int(m.group(2)))
                block = [line]
            elif key:
                if re.match(r"<!--\s*pagebreak\s*-->", line.strip(), re.I):
                    continue
                block.append(line)
            else:
                rest.append(line)
        if key:
            floats[key] = block
        sec["rest"] = rest

    for key, block in floats.items():
        while block and not block[-1].strip():
            block.pop()
        if key[0] == "figure":
            image = [l for l in block if l.strip().startswith("![")]
            legend = [l for l in block if not l.strip().startswith("![")]
            if not image and key[1] == 1:
                for cand in ("figures/figure_course.png", "figure_course.png", "output/figure_course.png"):
                    if os.path.exists(os.path.join(base_dir, cand)):
                        image = [f"![]({cand})"]
                        break
            image = [re.sub(r"^!\[[^\]]*\]", "![]", l.strip()) for l in image]
            floats[key] = image + [""] + legend if image else legend

    placed, log, out = set(), [], []
    mention = re.compile(r"\b(Tables?|Figures?|Figs?\.?)\s*(\d+)", re.I)
    for sec in sections:
        kind = kind_of(sec["title"])
        if kind in ("tables", "figures"):
            continue
        if kind != "body":
            out += sec["lines"]
            continue
        # 문단 단위로 훑으며, 언급된 표·그림을 그 문단 뒤에 붙인다
        # 긴 표(8행 초과)는 문단 사이에 끼면 읽기 흐름이 끊기므로 그 소절의 끝으로 보낸다.
        para, buf, pending = [], [], []
        where = {"name": sec["title"]}

        def is_long(key):
            rows = [l for l in floats[key] if l.strip().startswith("|")]
            return key[0] == "table" and len(rows) - 2 > 8

        def flush_pending():
            while buf and not buf[-1].strip():
                buf.pop()
            for key in pending:
                buf.extend([""] + floats[key])
            if pending:
                buf.append("")
            pending.clear()

        def flush():
            if not para:
                return
            joined = " ".join(para)
            if re.match(r"^#{3,4}\s", joined):  # 새 소절이 시작되기 전에 미뤄 둔 표를 넣는다
                flush_pending()
                where["name"] = re.sub(r"^#+\s*", "", para[0]).strip()
            buf.extend(para)
            if not joined.lstrip().startswith(("#", "|", "![")):
                for m in mention.finditer(joined):
                    key = ("table" if m.group(1).lower().startswith("t") else "figure", int(m.group(2)))
                    if key in floats and key not in placed:
                        placed.add(key)
                        if is_long(key):
                            pending.append(key)
                            log.append(f"{key[0].capitalize()} {key[1]} → '{where['name']}' 끝 (긴 표)")
                        else:
                            log.append(f"{key[0].capitalize()} {key[1]} → '{where['name']}', 언급 문단 뒤")
                            buf.extend([""] + floats[key] + [""])
            para.clear()

        for line in sec["lines"]:
            if line.strip():
                para.append(line)
            else:
                flush()
                buf.append(line)
        flush()
        flush_pending()
        out += buf

    # 언급되지 않은 것은 맨 뒤에 남긴다
    left_tables = [k for k in sorted(floats) if k[0] == "table" and k not in placed]
    left_figs = [k for k in sorted(floats) if k[0] == "figure" and k not in placed]
    while out and (not out[-1].strip() or re.match(r"<!--\s*pagebreak\s*-->", out[-1].strip(), re.I)):
        out.pop()
    if left_tables:
        out += ["", "<!-- pagebreak -->", "", "## Tables", ""]
        for k in left_tables:
            out += floats[k] + [""]
            log.append(f"Table {k[1]}: 본문에서 언급되지 않아 맨 뒤에 둠")
    if left_figs:
        out += ["", "## Figures", ""]
        for k in left_figs:
            out += floats[k] + [""]
            log.append(f"Figure {k[1]}: 본문에서 언급되지 않아 맨 뒤에 둠")
    return "\n".join(out) + "\n", log


def picture_width(path, max_in=6.3):
    """그림의 원래 크기(해상도 기준)를 쓰되 본문 폭을 넘지 않게 한다."""
    try:
        from docx.image.image import Image
        im = Image.from_file(path)
        return Inches(min(max_in, im.px_width / float(im.horz_dpi or 96)))
    except Exception:
        return Inches(max_in)


def build(md_path, out_path, opts):
    with open(md_path, encoding="utf-8") as fh:
        text = fh.read()
    base_dir = os.path.dirname(os.path.abspath(md_path))
    placement = []
    if opts.floats == "inline":
        text, placement = place_floats(text, base_dir)
    font, size = opts.font, opts.size
    spacing = 1.15 if opts.single_spaced else 2.0

    doc = Document()
    sec = doc.sections[0]
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(1))
    normal = doc.styles["Normal"]
    normal.font.name = font
    normal.font.size = Pt(size)
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Malgun Gothic")

    if opts.line_numbers:
        ln = OxmlElement("w:lnNumType")
        ln.set(qn("w:countBy"), "1")
        ln.set(qn("w:restart"), "continuous")
        sec._sectPr.append(ln)

    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(add_field(footer, "PAGE"), font, size - 2)

    def para(style=None):
        p = doc.add_paragraph(style=style)
        p.paragraph_format.line_spacing = spacing
        p.paragraph_format.space_after = Pt(6 if opts.single_spaced else 0)
        return p

    def clean(s):
        return s if opts.keep_tags else FACT_TAG.sub("", s)

    lines = text.splitlines()
    i, n = 0, len(lines)
    title_done = False
    missing_images = []
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if re.match(r"<!--\s*pagebreak\s*-->", stripped, re.I):
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            i += 1
            continue
        if stripped.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)", stripped)
        if m:
            level, content = len(m.group(1)), clean(m.group(2))
            p = para()
            p.paragraph_format.keep_with_next = True
            if level == 1 and not title_done:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_inline(p, content, font, size + 2, bold=True)
                title_done = True
            else:
                p.paragraph_format.space_before = Pt(12 if level <= 2 else 6)
                add_inline(p, content, font, size + (1 if level <= 2 else 0), bold=True)
                if level >= 3:
                    for r in p.runs:
                        r.italic = level >= 4
            i += 1
            continue

        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if m:
            caption, path = m.group(1), m.group(2)
            if opts.floats == "end":  # 그림은 별도 파일로 내는 형식
                i += 1
                continue
            full = path if os.path.isabs(path) else os.path.join(base_dir, path)
            if os.path.exists(full):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.paragraph_format.space_before = Pt(6)
                p.add_run().add_picture(full, width=picture_width(full))
            else:
                missing_images.append(path)
                p = para()
                add_inline(p, f"[MISSING: figure file {path}]", font, size)
            if caption:
                p = para()
                add_inline(p, clean(caption), font, size - 1)
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < n and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
            header = split_row(lines[i])
            rows = []
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            drop = [k for k, h in enumerate(header) if h.strip("* ").lower() == "source"] if not opts.keep_tags else []
            keep = [k for k in range(len(header)) if k not in drop]
            table = doc.add_table(rows=1, cols=len(keep))
            table.style = "Table Grid"
            for col, k in enumerate(keep):
                cell = table.rows[0].cells[col]
                cell.paragraphs[0].paragraph_format.line_spacing = 1.0
                add_inline(cell.paragraphs[0], clean(header[k]).strip("*"), font, size - 2, bold=True)
            for row in rows:
                cells = table.add_row().cells
                for col, k in enumerate(keep):
                    value = clean(row[k]) if k < len(row) else ""
                    cells[col].paragraphs[0].paragraph_format.line_spacing = 1.0
                    add_inline(cells[col].paragraphs[0], value, font, size - 2)
            doc.add_paragraph().paragraph_format.space_after = Pt(0)
            continue

        if stripped.startswith(">"):  # 인용(예시 문장): 들여 쓴 기울임 문단
            p = para()
            p.paragraph_format.left_indent = Inches(0.4)
            add_inline(p, clean(stripped.lstrip("> ").strip()), font, size)
            for r in p.runs:
                r.italic = True
            i += 1
            continue

        m = re.match(r"^[-*+]\s+(.*)", stripped)
        if m:
            p = para("List Bullet")
            add_inline(p, clean(m.group(1)), font, size)
            i += 1
            continue

        m = re.match(r"^(\d+)[.)]\s+(.*)", stripped)
        if m:
            p = para()
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.first_line_indent = Inches(-0.4)
            add_inline(p, f"{m.group(1)}. " + clean(m.group(2)), font, size)
            i += 1
            continue

        # 일반 문단: 빈 줄이나 다른 블록이 나올 때까지 이어 붙인다
        buf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith(("#", "|", "![", "<!--")) or re.match(r"^[-*+]\s+", nxt)
                    or re.match(r"^\d+[.)]\s+", nxt)):
                break
            # '**Authors:** …'처럼 굵은 머리말로 시작하는 줄은 새 문단으로
            if re.match(r"^\*\*[^*]+:\*\*", nxt):
                break
            buf.append(nxt)
            i += 1
        p = para()
        joined = clean(" ".join(buf))
        if FLOAT_HEAD.match(joined):
            # 표 제목·그림 설명: 한 줄 간격, 조금 작은 글씨. 표 제목은 표와 떨어지지 않게.
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = joined.lower().startswith("**table")
            add_inline(p, joined, font, size - 1)
        else:
            add_inline(p, joined, font, size)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    doc.save(out_path)
    return missing_images, placement


def main():
    ap = argparse.ArgumentParser(description="마크다운 원고 → Word")
    ap.add_argument("markdown")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--line-numbers", action="store_true", help="줄 번호(심사용 원고에 흔히 요구)")
    ap.add_argument("--single-spaced", action="store_true", help="체크리스트·커버레터·동의서용")
    ap.add_argument("--keep-tags", action="store_true", help="근거 표시를 남긴다(저자 검토용)")
    ap.add_argument("--floats", choices=["inline", "end"], default="inline",
                    help="inline: 표·그림을 본문에서 처음 언급된 문단 뒤에 넣는다(기본). "
                         "end: 표는 맨 뒤, 그림은 넣지 않는다(저널이 그렇게 요구할 때)")
    ap.add_argument("--font", default="Times New Roman")
    ap.add_argument("--size", type=int, default=12)
    opts = ap.parse_args()

    missing, placement = build(opts.markdown, opts.output, opts)
    print(f"저장: {opts.output}")
    for line in placement:
        print(f"  배치: {line}")
    for path in missing:
        print(f"  그림 파일을 찾지 못했습니다: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
