# 증례보고 키트 (Case Report Kit)

환자 차트를 넣으면 국제 학술지 투고용 영문 증례보고(case report) 원고까지 만들어 주는 Claude 스킬입니다. 의학과 한의학 증례를 모두 지원합니다.

*A Claude skill that turns a patient chart into an English case report manuscript for journal submission. [English summary below](#english).*

> **이 키트는 초안을 만드는 도구입니다.** 원고의 모든 임상 사실, 참고문헌, 환자 동의, 윤리 심의는 저자가 직접 확인하고 책임져야 합니다.

## 받기

**[최신 버전 받기 (Releases)](../../releases/latest)** 에서 세 파일을 받습니다.

| 파일 | 내용 |
|---|---|
| `case-report.skill` | 키트 본체. Claude에 올리는 파일 |
| `CaseReportKit_UserGuide_KO.docx` | 한글 사용 설명서 |
| `CaseReportKit_UserGuide_EN.docx` | 영문 사용 설명서 |

설명서는 이 저장소에서도 바로 읽을 수 있습니다: [한글](docs/사용설명서.md) · [English](docs/USER_GUIDE.md)

## 무엇을 해 주나

1. **비식별화** — 이름, 주민번호, 연락처, 실제 날짜를 지우고 날짜를 "4주째" 같은 상대 시점으로 바꿉니다.
2. **빈칸 점검** — 국제 표준인 CARE와 분야별 지침(SCARE, STRICTA, CARC, TIDieR, Naranjo, RUCAM 등)에 비추어 차트에서 빠진 것을 찾아 질문으로 돌려줍니다.
3. **표와 그림** — 타임라인 표와 학술지 형식의 경과 그림(600 dpi TIFF, PDF)을 자동으로 만듭니다.
4. **문헌 검색** — 비슷한 증례를 찾아 보고 가치를 정리합니다. 실제 검색으로 확인된 문헌만 넣습니다.
5. **영문 초안** — 문장마다 차트의 어느 기록에서 나왔는지 근거 번호를 달아 씁니다.
6. **자동 검증** — 근거 없는 문장, 차트에 없는 숫자, 과장 표현, 남은 식별정보, 분량 초과를 잡습니다.
7. **투고 묶음** — Word 원고, CARE 체크리스트, 커버레터, 환자 동의서, 한국어 확인 요약.

차트에 없는 내용은 지어내지 않고 원고에 `[MISSING]`으로 표시한 뒤 질문으로 묻습니다.

## 빠른 시작

1. Claude 앱 또는 claude.ai의 설정 → 기능(Capabilities)에서 **코드 실행 및 파일 생성**을 켭니다.
2. 같은 화면의 스킬(Skills)에서 `case-report.skill`을 올립니다.
3. 새 대화에 차트를 붙여 넣고 말합니다: **"이 환자 증례보고로 써 줘. 영문 SCI 저널 목표야."**

차트를 붙여 넣기 전에 이름, 주민번호, 연락처, 차트번호는 지워 주세요. 자세한 사용법과 주의사항은 [사용 설명서](docs/사용설명서.md)에 있습니다.

`examples/` 폴더에 시험용 가상 증례 세 건이 있습니다. 실제 환자가 아닙니다.

## 지원 분야

| 분야 | 주 지침 |
|---|---|
| 침·전침·약침·뜸·부항 | STRICTA, CARC |
| 한약·한약제제 | CARC |
| 추나·도수·운동·재활 | TIDieR |
| 내과계 일반 | CARE |
| 수술·시술·마취 | SCARE |
| 약물·한약·시술 부작용 | Naranjo, WHO-UMC, RUCAM |
| 신경·정신·통증 | CARE + 평가척도 |
| 피부·영상·병리 | CARE + 이미지 규정 |
| 소아·산부인과 | CARE + 동의 규정 |
| 종양 | CARE + 병기·반응평가 |
| 감염 | CARE + 미생물 보고 |
| 유전·희귀질환 | CARE + HGVS/ACMG |
| 치과 | PRICE |

## 꼭 알아 둘 것

- 초안의 모든 임상 사실을 원 차트와 대조해 주세요.
- 참고문헌은 대부분 초록만 확인한 것입니다. 원문을 직접 읽어 주세요.
- 환자 서면 동의와 IRB 확인은 저자가 직접 챙겨야 합니다.
- AI 사용 사실은 저널 규정에 따라 원고에 밝혀야 합니다. AI는 저자가 될 수 없습니다.
- 저널의 색인 상태와 투고 규정은 자주 바뀝니다. 투고 직전에 다시 확인해 주세요.
- 환자 정보를 AI 서비스에 입력하는 것이 소속 기관 규정과 법령에 맞는지는 사용자가 확인해야 합니다.

## 알려진 한계

- Claude Code 환경에서 가상 증례 세 건(편두통 전침·한약, 항생제 간손상, 오십견 침·약침·추나)으로 시험했습니다. 그 밖의 분야와 Claude 앱 환경에서는 충분히 시험하지 못했습니다.
- 저널 투고 규정 페이지가 자동 접속을 막는 경우가 많아 규정 확인이 "미확인"으로 남는 일이 흔합니다.
- 식별정보 자동 검사는 흔한 패턴만 잡습니다.
- 이 키트는 의학적 판단, 법률 자문, 윤리 심의를 대신하지 않습니다.

## 폴더 구성

```
case-report/            스킬 본체
├── SKILL.md            작업 순서
├── references/         공통 설명서와 분야별 점검표 13종
├── scripts/            식별정보 검사, 타임라인·그림, 원고 검증, Word 변환
└── assets/             증례 입력지, 원고 틀, 동의서, 커버레터, 체크리스트
docs/                   사용 설명서 (한글, 영문)
dist/case-report.skill  배포 파일
examples/               시험용 가상 증례
```

## 문의

만든 사람: ChoFooyoung
문의와 개선 의견: chofy1989@gmail.com 또는 이 저장소의 [Issues](../../issues)

## 라이선스

[MIT](LICENSE). 자유롭게 쓰고 고치고 다시 나눌 수 있습니다. 보증은 없습니다.

---

<a name="english"></a>

## English

Case Report Kit is a Claude skill that turns a patient chart into an English case report manuscript for submission to an international journal. It covers conventional medicine and Korean (East Asian) medicine.

**It produces a draft.** Every clinical fact, every reference, patient consent, and ethics review remain the authors' responsibility.

**Download** the three files from [Releases](../../releases/latest): `case-report.skill`, the Korean guide (`CaseReportKit_UserGuide_KO.docx`), and the English guide (`CaseReportKit_UserGuide_EN.docx`). The guide is also readable here: [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

**What it does:** de-identifies the chart; checks it against CARE and specialty guidelines (SCARE, STRICTA, CARC, TIDieR, Naranjo, RUCAM) and returns the gaps as questions; builds a timeline table and a journal-style figure; searches the literature and includes only references it confirmed; writes the draft with a source tag on every sentence; runs automatic checks; and produces the Word manuscript, CARE checklist, cover letter, and consent form. Information missing from the chart is marked `[MISSING]` and never invented.

**Quick start:** in Claude's Settings, turn on code execution and file creation, upload `case-report.skill` under Skills, then paste a chart (with the patient's name, ID numbers, and contact details removed) and ask Claude to write it up as a case report.

**Note for English-speaking users:** the kit's internal instructions, the verification summary, and some output file names are in Korean. Claude will still work with you in English, and the manuscript is written in English.

**Limitations:** tested in Claude Code on three fictional cases; other specialties and the Claude app have not been tested thoroughly. The kit does not replace medical judgment, legal advice, or ethics review.

Author: ChoFooyoung · Contact: chofy1989@gmail.com · License: [MIT](LICENSE)
