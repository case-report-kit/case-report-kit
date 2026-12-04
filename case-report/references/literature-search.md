# 보고 가치 판단과 문헌 검색

## 1. 보고 가치를 한 문장으로

초안을 쓰기 전에 아래 유형 중 어디에 해당하는지 정하고 한 문장으로 적는다(`case.json`의 `meta.novelty_statement`). 이 문장이 제목, 초록 첫 줄, Introduction 마지막 줄, Discussion 첫 줄을 결정한다.

| 유형 | 예 |
|---|---|
| 드문 질환·드문 조합 | 보고가 수십 건 이하인 질환, 두 질환의 드문 동반 |
| 흔한 질환의 드문 양상 | 비전형적 증상, 비전형적 연령, 예상 밖 경과 |
| 새로운 치료 또는 기존 치료의 새로운 적용 | 표준 치료가 안 듣거나 못 쓰는 환자에서의 대안 |
| 예상치 못한 이상반응·상호작용 | 약물, 한약, 시술의 드문 부작용 |
| 진단 함정 | 오진되기 쉬운 상황, 진단 지연의 원인 |
| 기존 지식에 대한 반례 | 알려진 것과 다른 반응·경과 |
| 교육적 가치 | 드물지 않아도 임상 추론이 잘 드러나는 증례(이 유형을 받는 저널은 한정적) |
| 실패·부정적 결과 | 기대한 치료가 듣지 않은 경우(가치 있지만 받는 저널이 적다) |

"흔한 질환을 흔한 치료로 치료해 좋아졌다"는 국제 저널에서 받기 어렵다. 이럴 때는 사용자에게 솔직하게 말하고, 살릴 각도를 함께 찾는다: 특이한 환자군(표준 치료 금기, 고령, 임신), 객관적 지표의 변화(영상·검사), 긴 추적 기간, 여러 증례를 모은 증례군.

## 2. 검색

쓸 수 있는 검색 도구를 모두 쓴다(PubMed 커넥터, 웹 검색 등).

**검색식 짜기**: 질환 + 중재(또는 소견) + 증례 유형.

```
("lumbar disc herniation"[Title/Abstract]) AND (electroacupuncture OR acupuncture) AND (case reports[Publication Type] OR "case report"[Title])
```

- 처음엔 좁게(질환 + 중재 + case report), 결과가 적으면 넓힌다(중재 계열 전체, 관찰 연구·종설 포함).
- MeSH 용어와 일반 표현을 함께 쓴다. 동의어, 구 명칭, 약어를 OR로 묶는다.
- 한의학 증례는 중국어·한국어·일본어 문헌이 많다. 가능하면 다음도 확인한다.
  - 한국: OASIS(전통의학정보포털), KoreaMed, KMbase, RISS, KISS, ScienceON
  - 중국: CNKI, Wanfang
  - 일본: J-STAGE, CiNii
  - 공통: Embase, Cochrane Library, Scopus, Google Scholar
  접근할 수 없는 DB는 검색하지 않았다고 솔직하게 적는다.
- 배경용으로 최신 종설·진료지침·체계적 문헌고찰 2~4편을 찾는다(유병률, 표준 치료, 치료 근거).

**기록할 것**: 검색일, 검색한 DB, 검색식, 결과 수. "to our knowledge" 문장의 근거가 되고 심사 답변에도 쓰인다. `case.json`의 `literature` 항목에 적는다.

## 3. 문헌을 원고에 쓰는 규칙

- **검색 도구로 실제 존재를 확인한 문헌만 참고문헌 목록에 넣는다.** PMID나 DOI를 함께 기록한다. 기억에만 있는 문헌은 검색으로 확인되면 넣고, 확인되지 않으면 넣지 않거나 `[VERIFY]`로 표시한다.
- 초록만 읽고 인용한 문헌은 그 사실을 확인 요약에 표시한다("원문 미확인"). 저자가 원문을 읽어야 한다.
- 인용한 문장이 그 문헌의 실제 내용과 맞는지 확인한다. 수치(유병률, 반응률)를 옮길 때는 특히.
- 유사 증례가 3건 이상이면 Discussion에 요약 표를 만든다.
- 참고문헌 양식은 저널을 따른다. 정해지지 않았으면 Vancouver 양식(본문 인용 순 번호).

Vancouver 예:

```
1. Gagnier JJ, Kienle G, Altman DG, Moher D, Sox H, Riley D; CARE Group. The CARE guidelines: consensus-based clinical case report guideline development. J Clin Epidemiol. 2014;67(1):46-51. doi:10.1016/j.jclinepi.2013.08.003
```

반드시 인용할 것: 사용한 보고 지침(CARE와 분야 지침), 사용한 진단 기준, 결과 척도의 타당도·MCID 문헌, 인과성 평가 도구(Naranjo 등).

## 4. "최초 보고" 주장

검색에서 유사 증례가 하나도 안 나왔을 때만, 다음 형태로 쓴다.

> To our knowledge, this is the first reported case of … . A search of PubMed, Embase, and [DB] through [month year] using the terms … identified no similar reports.

검색 범위가 PubMed뿐이었다면 그렇게 쓴다. 영어 문헌만 봤다면 "in the English-language literature"를 붙인다.

## 5. 검색 도구가 없을 때

- 검색식을 만들어 사용자에게 주고, PubMed에서 돌린 결과(제목 목록이나 PMID)를 붙여 달라고 한다.
- 초안의 문헌 인용 자리는 `[VERIFY: 배경 – 유병률 근거 필요]`처럼 무엇이 필요한지 적어 둔다.
- 참고문헌을 기억으로 채우지 않는다.
