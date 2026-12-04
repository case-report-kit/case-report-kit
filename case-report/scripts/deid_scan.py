#!/usr/bin/env python3
"""남은 식별정보 찾기.

사용법:
    python deid_scan.py <파일 ...> [--names 홍길동,김철수] [--json]

텍스트·마크다운·JSON 파일에서 환자를 알아볼 수 있는 흔한 패턴을 찾는다.
흔한 패턴만 잡으므로, 통과했다고 안전이 보장되지는 않는다.

종료 코드: high 등급 발견 시 1, 아니면 0.
"""
import argparse
import json
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MONTHS = (
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
)

# (이름, 등급, 정규식, 설명)
PATTERNS = [
    ("rrn", "high", r"(?<!\d)\d{6}\s?-\s?[1-8]\d{6}(?!\d)", "주민등록번호·외국인등록번호"),
    ("phone", "high", r"(?<!\d)0\d{1,2}[-.\s]\d{3,4}[-.\s]\d{4}(?!\d)", "전화번호"),
    ("phone", "high", r"(?<!\d)01[016789]\d{7,8}(?!\d)", "휴대전화번호"),
    ("email", "high", r"[\w.+-]+@[\w-]+\.[\w.-]+", "이메일"),
    ("chart_no", "high",
     r"(?:차트\s?번호|등록\s?번호|환자\s?번호|병록\s?번호|접수\s?번호|MRN|Chart\s?No\.?|Patient\s?ID)\s*[:#]?\s*[A-Za-z]?\d{3,}",
     "차트·등록번호"),
    ("date", "high", r"(?<!\d)(?:19|20)\d{2}\s?[-./]\s?\d{1,2}\s?[-./]\s?\d{1,2}(?!\d)", "실제 날짜(연-월-일)"),
    ("date", "high", r"(?:19|20)\d{2}\s?년\s?\d{1,2}\s?월\s?\d{1,2}\s?일", "실제 날짜(년 월 일)"),
    ("date", "review", r"(?:19|20)\d{2}\s?년\s?\d{1,2}\s?월(?!\s?\d{1,2}\s?일)",
     "연·월(환자 진료 시점이면 삭제, 검색일·확인일이면 무방)"),
    ("date", "high", rf"\b{MONTHS}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+(?:19|20)\d{{2}}\b", "실제 날짜(영문)"),
    ("date", "high", rf"\b\d{{1,2}}\s+{MONTHS}\.?,?\s+(?:19|20)\d{{2}}\b", "실제 날짜(영문)"),
    ("date", "review", r"(?<!\d)\d{1,2}/\d{1,2}/(?:19|20)?\d{2}(?!\d)", "날짜로 보이는 표기"),
    ("date", "review", r"(?<![\d.])\d{1,2}\s?월\s?\d{1,2}\s?일", "날짜(월 일)"),
    ("date", "review", r"(?<![\d/.])(?:1[0-2]|0?[1-9])/(?:3[01]|[12]\d|0?[1-9])(?![\d/])",
     "월/일로 보이는 표기(점수·분수면 무방)"),
    ("birth", "high", r"(?:생년월일|출생일|DOB|Date of birth)\s*[:：]?\s*\S+", "생년월일"),
    ("name_ko", "review", r"[가-힣]{2,4}\s?(?:님|씨|환자분|환자\b)", "이름으로 보이는 표기"),
    ("name_field", "high", r"(?:성명|이름|환자명|Name)\s*[:：]\s*\S+", "이름 항목"),
    ("initials", "review", r"\b(?:Mr|Mrs|Ms|Miss|Dr|Prof)\.?\s+[A-Z][a-z]*\b", "호칭 + 이름"),
    ("facility", "review",
     r"[가-힣A-Za-z0-9]{2,}(?:대학교병원|대학병원|한방병원|병원|한의원|의원|보건소|요양원)",
     "의료기관 이름(저자 소속이면 무방)"),
    ("facility", "review", r"\b[A-Z][\w&'-]+(?:\s+[A-Z][\w&'-]+)*\s+(?:Hospital|Clinic|Medical Center)\b",
     "의료기관 이름(저자 소속이면 무방)"),
    ("address", "review", r"[가-힣]{2,6}(?:시|군|구)\s[가-힣0-9]{1,8}(?:동|읍|로|길)(?![가-힣])", "주소"),
    ("age90", "review", r"(?<!\d)(?:9\d|1[01]\d)\s?(?:세|살|-year-old|years? old)", "90세 이상(범주로 표기 권장)"),
    ("url", "review", r"https?://(?!doi\.org|dx\.doi\.org|pubmed|www\.ncbi|www\.care-statement|www\.equator)\S+", "URL"),
]

# 문헌 인용 등에서 흔한 오탐을 줄이기 위한 문맥
REFERENCE_HINT = re.compile(r"doi|PMID|;\s?\d+\(\d+\)|\bet al\b", re.I)


def scan_text(text, names=()):
    findings = []
    lines = text.splitlines()
    in_refs = False
    for lineno, line in enumerate(lines, 1):
        if re.match(r"^#{1,3}\s*(References|참고문헌)", line, re.I):
            in_refs = True
        elif re.match(r"^#{1,3}\s", line):
            in_refs = False
        # 문헌 검색일·규정 확인일은 환자 정보가 아니다
        admin_date = bool(re.search(r"search_date|verified_on|checked|verified|retrieved|as of |검색일|확인일|확인:|확인함|accessed|searched|through\s", line, re.I))
        for kind, level, pattern, desc in PATTERNS:
            for m in re.finditer(pattern, line):
                # 참고문헌의 연도·권호는 날짜가 아니다
                if kind == "date" and (in_refs or admin_date or REFERENCE_HINT.search(line)):
                    continue
                if kind in ("facility", "url") and in_refs:
                    continue
                findings.append({
                    "line": lineno, "kind": kind, "level": level,
                    "desc": desc, "match": m.group(0).strip(),
                })
        for name in names:
            if name and name in line:
                findings.append({
                    "line": lineno, "kind": "name", "level": "high",
                    "desc": "지정한 이름", "match": name,
                })
    # 같은 줄·같은 문자열 중복 제거
    seen, unique = set(), []
    for f in findings:
        key = (f["line"], f["match"], f["kind"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def mask(s):
    """보고서에 식별정보를 그대로 되풀이하지 않도록 일부만 보여 준다."""
    s = s.strip()
    if len(s) <= 4:
        return s[0] + "*" * (len(s) - 1)
    return s[:2] + "*" * (len(s) - 4) + s[-2:]


def main():
    ap = argparse.ArgumentParser(description="남은 식별정보 찾기")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--names", default="", help="쉼표로 구분한 환자·가족 이름(있으면 무조건 잡는다)")
    ap.add_argument("--json", action="store_true", help="JSON으로 출력")
    ap.add_argument("--show", action="store_true", help="찾은 문자열을 가리지 않고 보여 준다")
    args = ap.parse_args()

    names = [n.strip() for n in args.names.split(",") if n.strip()]
    report, high = {}, 0
    for path in args.files:
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as e:
            print(f"[오류] {path}: {e}", file=sys.stderr)
            return 2
        findings = scan_text(text, names)
        report[path] = findings
        high += sum(1 for f in findings if f["level"] == "high")

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for path, findings in report.items():
            print(f"== {path}")
            if not findings:
                print("   흔한 식별정보 패턴이 발견되지 않았습니다.")
                continue
            for f in sorted(findings, key=lambda x: (x["level"] != "high", x["line"])):
                tag = "삭제 필요" if f["level"] == "high" else "확인"
                shown = f["match"] if args.show else mask(f["match"])
                print(f"   [{tag}] {f['line']}행  {f['desc']}: {shown}")
        print()
        if high:
            print(f"삭제가 필요한 항목 {high}건. 고친 뒤 다시 돌리세요.")
        else:
            print("삭제 필요 항목 없음. '확인' 항목과 최종 원고는 저자가 직접 읽어 확인해야 합니다.")
    return 1 if high else 0


if __name__ == "__main__":
    sys.exit(main())
