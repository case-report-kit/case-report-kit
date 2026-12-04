# 증례보고 키트 (Case Report Kit)

환자 차트를 넣으면 국제 학술지 투고용 영문 증례보고(case report) 원고까지 만들어 주는 Claude 스킬입니다. 의학과 한의학 증례를 모두 지원합니다.

*A Claude skill that turns a patient chart into an English case report manuscript for journal submission. [English summary below](#english).*

> **이 키트는 초안을 만드는 도구입니다.** 원고의 모든 임상 사실, 참고문헌, 환자 동의, 윤리 심의는 저자가 직접 확인하고 책임져야 합니다.

## 받기

**[최신 버전 받기 (Releases)](../../releases/latest)** 로 가서, 페이지 아래쪽 **Assets**에서 아래 세 파일만 받으세요.

| 파일 | 내용 | 필요 여부 |
|---|---|---|
| `case-report.skill` | 키트 본체. Claude에 올리는 파일 | **필수** |
| `CaseReportKit_UserGuide_KO.docx` | 한글 사용 설명서 | 권장 |
| `CaseReportKit_UserGuide_EN.docx` | 영문 사용 설명서 | 영어권 사용자 |

**Source code (zip), Source code (tar.gz)는 받지 않아도 됩니다.** GitHub가 자동으로 붙이는 저장소 전체 묶음으로, 키트를 고쳐 보려는 개발자용입니다. 이 페이지의 초록색 "Code" 버튼으로 받는 것도 같은 묶음이라 필요 없습니다.

설명서는 이 저장소에서도 바로 읽을 수 있습니다: [한글](docs/사용설명서.md) · [English](docs/USER_GUIDE.md)

## 받은 파일 사용법

### `case-report.skill` — Claude에 설치하는 파일

이 파일은 열어 보는 문서가 아니라 Claude에 올려 설치하는 파일입니다. 더블클릭해도 열리지 않으며, 압축을 풀 필요도 없습니다.

1. Claude 앱 또는 claude.ai에 로그인합니다.
2. 설정(Settings) → 기능(Capabilities)에서 **코드 실행 및 파일 생성**을 켭니다. 꺼져 있으면 그림과 Word 파일이 만들어지지 않습니다.
3. 같은 화면의 스킬(Skills)에서 **스킬 업로드**를 눌러 받은 `case-report.skill`을 선택합니다.
4. 스킬 목록에 `case-report`가 켜진 상태로 보이면 설치가 끝난 것입니다.

한 번 설치하면 계속 쓸 수 있습니다. 새 버전이 나오면 기존 스킬을 지우고 새 파일을 다시 올립니다. 스킬 메뉴가 보이지 않으면 요금제나 조직 설정에서 스킬 업로드가 허용되는지 확인해 주세요.

### 설명서 (`CaseReportKit_UserGuide_KO.docx`, `_EN.docx`)

Word나 한글, Google 문서로 여는 일반 문서입니다. 설치 방법, 사용법, 결과물 읽는 법, 주의사항, 자주 묻는 것이 들어 있습니다. **5장 "주의사항"은 처음 쓰기 전에 꼭 읽어 주세요.**

### 설치한 뒤 쓰는 법

1. **차트 준비** — EMR에서 복사한 차트, 손으로 정리한 요약 등 형식은 무엇이든 됩니다. 붙여 넣기 전에 이름, 주민번호, 연락처, 차트번호를 지웁니다.
2. **실행** — 새 대화에 차트를 붙여 넣고 말합니다: **"이 환자 증례보고로 써 줘. 영문 SCI 저널 목표야."** 목표 저널이 있으면 함께 말합니다.
3. **기다리기** — Claude가 중간에 멈추지 않고 초안을 끝까지 만듭니다. 보통 10분 안팎 걸립니다.
4. **확인 요약부터 읽기** — 결과물 중 `확인요약.md`를 먼저 봅니다. 원고에 쓴 사실 목록, 질문 목록, 투고 전 할 일이 정리돼 있습니다.
5. **질문에 답하기** — 같은 대화에서 번호로 답하면 해당 부분이 채워집니다. 기록이 없으면 "기록 없음"이라고 답합니다.
6. **원 차트와 대조** — 원고의 임상 사실을 원 차트와 대조하고, 참고문헌 원문을 확인합니다.

무엇을 줘야 할지 모르겠으면 Claude에게 **"증례 입력지 줘"** 라고 하면 채울 양식을 줍니다.

### 결과로 받는 파일

| 파일 | 내용 |
|---|---|
| `확인요약.md` | 가장 먼저 볼 문서. 사실 목록, 질문, 보고 가치 판단, 투고 전 할 일 |
| `manuscript.docx` | 표와 그림이 본문에 배치된 원고. 읽고 검토하는 용도 |
| `manuscript_투고형식.docx` | 표는 맨 뒤, 그림은 별도 파일로 내는 판. 많은 저널이 요구하는 형식 |
| `manuscript_근거표시.docx` | 문장마다 근거 번호가 남아 있는 대조용. 투고하지 않음 |
| `figure_course.tiff` / `.pdf` / `.png` | 경과 그림. 저널에는 보통 TIFF나 PDF를 올림 |
| `CARE_checklist.docx` | 채운 CARE 체크리스트 |
| `cover_letter.docx` | 커버레터 초안 |
| `consent_form` | 환자 동의서 양식. 아직 동의를 받지 않았을 때 |

원고의 노란 형광 `[MISSING: …]`은 차트에 없어 비워 둔 정보, `[VERIFY]`는 저자가 확인할 것, `[AUTHOR: …]`는 저자 이름·소속처럼 직접 채울 자리입니다.

## 무엇을 해 주나

1. **비식별화** — 이름, 주민번호, 연락처, 실제 날짜를 지우고 날짜를 "4주째" 같은 상대 시점으로 바꿉니다.
2. **빈칸 점검** — 국제 표준인 CARE와 분야별 지침(SCARE, STRICTA, CARC, TIDieR, Naranjo, RUCAM 등)에 비추어 차트에서 빠진 것을 찾아 질문으로 돌려줍니다.
3. **표와 그림** — 타임라인 표와 학술지 형식의 경과 그림(600 dpi TIFF, PDF)을 자동으로 만듭니다.
4. **문헌 검색** — 비슷한 증례를 찾아 보고 가치를 정리합니다. 실제 검색으로 확인된 문헌만 넣습니다.
5. **영문 초안** — 문장마다 차트의 어느 기록에서 나왔는지 근거 번호를 달아 씁니다.
6. **자동 검증** — 근거 없는 문장, 차트에 없는 숫자, 과장 표현, 남은 식별정보, 분량 초과를 잡습니다.
7. **투고 묶음** — Word 원고, CARE 체크리스트, 커버레터, 환자 동의서, 한국어 확인 요약.

차트에 없는 내용은 지어내지 않고 원고에 `[MISSING]`으로 표시한 뒤 질문으로 묻습니다.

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

**Download.** Go to [Releases](../../releases/latest) and, under **Assets**, download only these files: `case-report.skill` (required), `CaseReportKit_UserGuide_EN.docx` (English guide), and `CaseReportKit_UserGuide_KO.docx` (Korean guide). You do not need "Source code (zip)" or "Source code (tar.gz)"; GitHub adds those automatically and they are for developers. The guide is also readable here: [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

**Using the files.** `case-report.skill` is not a document to open. It is installed into Claude: in Settings → Capabilities, turn on code execution and file creation, then upload the file under Skills. The guides are ordinary Word documents; read Section 5, "Cautions," before first use.

**What it does:** de-identifies the chart; checks it against CARE and specialty guidelines (SCARE, STRICTA, CARC, TIDieR, Naranjo, RUCAM) and returns the gaps as questions; builds a timeline table and a journal-style figure; searches the literature and includes only references it confirmed; writes the draft with a source tag on every sentence; runs automatic checks; and produces the Word manuscript, CARE checklist, cover letter, and consent form. Information missing from the chart is marked `[MISSING]` and never invented.

**After installing:** open a new conversation, paste a chart (with the patient's name, ID numbers, and contact details removed), and ask Claude to write it up as a case report for your target journal. Claude completes the draft in about ten minutes and then lists its questions. Read the verification summary first, answer the questions in the same conversation, and check every clinical fact against the original chart.

**Note for English-speaking users:** the kit's internal instructions, the verification summary, and some output file names are in Korean. Claude will still work with you in English, and the manuscript is written in English.

**Limitations:** tested in Claude Code on three fictional cases; other specialties and the Claude app have not been tested thoroughly. The kit does not replace medical judgment, legal advice, or ethics review.

Author: ChoFooyoung · Contact: chofy1989@gmail.com · License: [MIT](LICENSE)
