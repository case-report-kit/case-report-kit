# 윤리, 동의, 투고 전 선언

저널 편집부가 원고 내용보다 먼저 보는 것이 이 부분이다. 빠지면 심사 전에 반려된다.

## 1. 환자 동의 (Informed consent)

- **서면 동의가 기본이다.** 대부분의 저널이 "Written informed consent was obtained from the patient for publication of this case report and any accompanying images."라는 문장을 요구한다.
- **저널 고유 양식**을 요구하는 곳이 있다(예: BMJ 계열, 일부 Elsevier·Springer 저널). 6단계에서 저널을 정하면 양식 요구 여부를 확인한다. 요구가 없으면 `assets/consent_form_ko.md`(환자용 한국어)와 `assets/consent_form_en.md`(저널 제출·보관용 영어)를 쓴다.
- 동의서는 저자가 보관하고 저널이 요청하면 제출한다. 환자 이름이 적힌 동의서를 원고 파일과 함께 올리지 않는다(저널이 명시적으로 요구하는 경우 제외).
- **미성년자**: 법정대리인 동의 + 가능한 나이면 본인 승낙(assent).
- **의사결정 능력이 없는 성인**: 법정대리인 또는 가족 동의.
- **사망한 환자**: 유족(가장 가까운 가족) 동의.
- **연락이 닿지 않는 경우**: 동의 없이 내려면 철저한 비식별화와 함께 기관 IRB 또는 저널 편집부의 승인이 필요하다. 연락 시도 내용을 기록해 두라고 안내한다. 동의를 받은 것처럼 쓰지 않는다.
- 환자가 원고를 읽어 보기를 원하면 보여 주는 것이 좋다. 환자 관점(CARE 12번) 문단을 환자가 직접 쓰거나 검토할 수도 있다.

동의를 아직 받지 않았다면 초안 작업은 계속하되, 확인 요약의 "투고 전 할 일" 맨 위에 올린다.

## 2. IRB / 윤리위원회

- 단일 증례보고(보통 환자 1~3명)는 많은 기관에서 "연구"가 아닌 것으로 보아 심의 면제 대상이지만, **면제 여부를 연구자가 스스로 판단할 수 없는 기관이 많다.** 소속 기관 IRB에 면제 확인서를 신청하는 것이 안전하다.
- 소속 IRB가 없는 개원의: 한국은 보건복지부 지정 공용기관생명윤리위원회(공용 IRB)에 심의·면제 확인을 신청할 수 있다. 저널에 따라 IRB 확인이 없으면 받지 않는 곳도 있으니 저널 규정을 확인한다.
- 새로운 치료를 계획적으로 시도했거나, 미리 정한 프로토콜에 따라 자료를 수집했다면 증례보고가 아니라 연구로 간주될 수 있다. 이 경우 IRB 사전 승인이 필요했을 수 있으므로 사용자에게 사실관계를 묻는다.
- 원고 문구 예: "This case report was exempt from review by the Institutional Review Board of [기관] (No. [번호])." 또는 "According to institutional policy, ethical approval is not required for single case reports."(실제로 그런 정책일 때만)

## 3. 저자 자격 (ICMJE 기준)

저자는 다음 네 가지를 모두 충족해야 한다: (1) 구상·설계 또는 자료의 획득·분석·해석에 실질적 기여, (2) 초안 작성 또는 중요한 수정, (3) 최종본 승인, (4) 전체 내용에 대한 책임 동의.

- 환자를 직접 진료한 임상가가 주 저자인 것이 보통이다.
- 진료에 관여하지 않고 이름만 올리는 것(gift authorship)은 부적절하다.
- **AI는 저자가 될 수 없다.** 책임을 질 수 없기 때문이다.

## 4. AI 사용 고지

ICMJE와 대부분의 출판사는 원고 작성에 생성형 AI를 썼다면 이를 밝히도록 요구한다. 고지 위치(Acknowledgments, Methods, 별도 선언문)와 문구는 저널마다 다르므로 투고 규정을 확인한다.

문구 예:

> During the preparation of this work the authors used Claude (Anthropic) to assist with drafting and language editing. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article.

일부 저널(예: Frontiers)은 도구의 이름·버전·모델·출처까지 요구한다. Claude가 자기 모델명을 확실히 알 수 없으면 `[AUTHOR: 사용한 AI 도구의 이름과 버전]`으로 남겨 저자가 채우게 한다.

저자는 실제로 전체 내용을 검토하고 책임져야 한다. 일부 저널은 AI가 만든 그림을 금지하거나, AI 사용 범위를 언어 교정으로 제한한다. 제한이 있으면 사용자에게 알리고 그에 맞춘다.

## 5. 원고 끝에 들어가는 선언 (Declarations)

저널마다 이름과 순서가 다르지만 보통 다음을 요구한다.

| 항목 | 내용 |
|---|---|
| Ethics approval / Consent to participate | IRB 승인 또는 면제 문구 |
| Consent for publication | 환자 서면 동의 문구 |
| Availability of data and materials | "All data are included in this article." 등 |
| Competing interests | 이해상충. 없으면 "The authors declare no competing interests." |
| Funding | 연구비. 없으면 "None." |
| Authors' contributions | 저자별 역할 (CRediT 분류를 쓰는 저널이 많다) |
| Acknowledgments | 감사의 글, AI 사용 고지(저널이 여기에 요구하는 경우) |

이해상충은 폭넓게 본다. 본인이 개발한 처방·기기·제품을 보고하는 경우, 해당 제품 회사와 금전 관계가 있는 경우는 반드시 밝힌다. 임상가가 자신의 치료를 보고하는 것 자체는 이해상충이 아니지만, 제품 판매나 특허가 걸려 있으면 다르다.

## 6. 그 밖에

- **중복 게재**: 같은 증례를 국문 학회지에 이미 냈다면 영문 저널에 다시 낼 수 없다(이차 게재는 양쪽 편집인의 허가가 있을 때만). 학회 초록·포스터 발표는 대개 괜찮지만 커버레터에 밝힌다.
- **허가 외 사용(off-label)·미승인 치료**: 사용 사실과 근거, 환자에게 설명하고 동의받은 사실을 적는다.
- **표·그림 재사용**: 다른 논문의 그림을 가져오려면 저작권자 허가가 필요하다. 가급적 직접 만든다.
- **약탈적 학술지**: 투고 전 Clarivate Master Journal List에서 색인 여부를 직접 확인한다(`journals.md` 참조).
