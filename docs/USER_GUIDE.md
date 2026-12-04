# Case Report Kit: User Guide

Version 1.0 · December 2026

A Claude skill that turns a patient chart into an English case report manuscript ready for submission to an international journal. It supports both conventional medicine and Korean (East Asian) medicine cases.

**Read this first.** The kit produces a draft. Every clinical fact, every reference, patient consent, and ethics review remain the authors' responsibility. Please read Section 5, "Cautions," before you use it.

## 1. What it does

| Step | What happens |
|---|---|
| De-identification | Removes names, ID numbers, contact details, and real dates, and converts dates to relative time points such as "week 4" |
| Gap check | Compares the chart with the CARE guidelines and specialty guidelines, and returns what is missing as questions |
| Tables and figures | Builds a timeline table and a journal-style figure of the clinical course |
| Literature search | Finds similar cases and frames what the case adds. Only references confirmed by an actual search are included |
| English draft | Writes the manuscript with a source tag on each sentence showing which chart entry it came from |
| Automatic checks | Flags unsupported sentences, numbers not found in the chart, overstated claims, leftover identifiers, and word-limit overruns |
| Submission package | Produces the Word manuscript, CARE checklist, cover letter, consent form, and a verification summary |

Specialties covered: acupuncture, electroacupuncture, pharmacopuncture, moxibustion, and cupping; herbal medicine; Chuna, manual therapy, and rehabilitation; internal medicine; surgery and procedures; adverse drug and herb reactions; neurology, psychiatry, and pain; dermatology, imaging, and pathology; pediatrics and obstetrics/gynecology; oncology; infectious disease; genetic and rare disease; dentistry.

## 2. What you need

- **A Claude account** on a plan that allows skill upload and code execution. If you cannot find a Skills menu in Settings, check your plan or your organization's settings.
- **The distribution file** `case-report.skill`.
- **Recommended: a literature search tool.** With the PubMed connector or web search turned on, the kit fills in references. Without one, reference slots are left marked for verification.

## 3. Installation

### Claude app or claude.ai

1. Open Settings.
2. Under Capabilities, turn on **Code execution and file creation**. Without it, figures and Word files cannot be created.
3. In the Skills section of the same page, choose **Upload skill** and select `case-report.skill`.
4. When `case-report` appears in the list and is switched on, installation is complete.

Menu names and locations may differ slightly between app versions.

### Claude Code

`case-report.skill` is a zip file. Unzip it and copy the `case-report` folder into `.claude/skills/` in your home directory. Python with the `python-docx` and `matplotlib` packages is required.

### Updating

Skills do not update automatically. When you receive a new version, remove the old skill and upload the new file.

## 4. How to use it

### 4.1 Prepare the chart

Any format works: text copied from your EMR, a handwritten summary, test results. Before you paste it, **remove the patient's name, ID numbers, contact details, and chart number.**

If you are unsure what to provide, ask Claude for the "case intake form." The items that matter most are:

- Age, sex, chief complaint, history, and current medications
- Basis for the diagnosis (test values with units, imaging reports)
- Treatment details (dose, frequency, duration; for acupuncture, the points, depth, and retention time)
- **Outcome scores before and after treatment** (at least two time points)
- Whether adverse events occurred and how this was checked
- Whether the patient has given consent

The kit's source documents and conversation prompts are written mainly in Korean. Claude will work with you in the language you write in, and the manuscript is written in English.

### 4.2 Run it

Open a new conversation, paste the chart, and say:

> Write this patient up as a case report for an SCI-indexed journal.

Name a target journal if you have one. Claude does not stop to ask questions along the way. It completes the draft first and then asks for all the missing information at once. A run usually takes about ten minutes.

### 4.3 What you receive

| File | Contents |
|---|---|
| Verification summary (`확인요약.md`) | **Read this first.** The facts used in the manuscript, what Claude calculated or inferred, the question list, an assessment of the case's reporting value, and a pre-submission to-do list |
| `manuscript.docx` | Manuscript with tables and figures placed in the body, for reading and review |
| `manuscript_투고형식.docx` | Submission layout: tables at the end, figures as separate files. Many journals require this |
| `manuscript_근거표시.docx` | Review copy that keeps the source tags (F1, F2, …). Not for submission |
| `figure_course.tiff` / `.pdf` / `.png` | Clinical course figure. Journals usually take TIFF or PDF |
| `CARE_checklist.docx` | Completed CARE checklist, which most journals require |
| `cover_letter.docx` | Draft cover letter |
| `consent_form` | Consent form templates in Korean and English, provided when consent has not yet been obtained |

### 4.4 Reading the manuscript

- **Yellow highlight `[MISSING: …]`**: information that was not in the chart. It is filled in once you answer.
- **`[VERIFY]`**: a reference or fact Claude could not confirm. The authors must check it.
- **`[AUTHOR: …]`**: items only the authors can supply, such as names, affiliations, and the ethics statement.
- **Source tags `[F12]`**: point to the chart entry behind a sentence. You can match them against the fact list in the verification summary.

### 4.5 Answering questions and revising

Answer the questions in the same conversation. You can answer by number:

> Required 2: passive flexion 110, abduction 90, external rotation 25. Required 5: needle depth 20–30 mm, de qi obtained.

If something was never recorded, say "not recorded." Claude will not invent it and will list it under Limitations instead. You can also ask in the same conversation to change the target journal or to rework a passage.

### 4.6 Checking an existing manuscript

You can also give Claude a manuscript you have already written and ask for a check against CARE. It reports missing items, overstated causal claims, leftover identifiers, and references that cannot be confirmed.

## 5. Cautions

### 5.1 Patient information

- **It is safest to remove names, ID numbers, contact details, and chart numbers before pasting.** The kit removes them after receiving the text, but it is better never to enter them.
- The automatic identifier scan catches common patterns only. Read the final manuscript yourself.
- A rare disease or an unusual injury can identify a patient even without a name. Age, occupation, and location may need to be made less specific.
- Check that clinical photographs and images show no face, name, date, or institution name.
- Whether entering patient information into an AI service is permitted under your institution's rules and applicable law is for you to confirm.

### 5.2 A draft is a draft

- **Check every clinical fact against the original chart.** The automatic check confirms only that a number appears in the chart. It may miss values that have been swapped, or descriptive wording added beyond what the chart says.
- Anything Claude calculated or inferred is listed separately in the verification summary. Review those items with particular care.
- Clinical judgments about diagnosis, pattern identification, and treatment belong to the authors. The kit does not make them for you.

### 5.3 References

- References are included only when a search confirmed they exist, but most were cited **from the abstract alone**. Read the full text and confirm that each citation says what the manuscript claims.
- Searching is done mainly in PubMed. Embase, CNKI, and Korean databases (OASIS, RISS, KoreaMed) may not be covered, so search for similar cases yourself as well.
- "First reported case" can be claimed only when an adequate search supports it.

### 5.4 Consent and ethics

- Most journals require **written informed consent** from the patient. Some require their own consent form.
- Confirm whether your institution requires **ethics committee (IRB) review or a waiver**.
- The consent templates and ethics guidance in the kit are general reference material and are not legal advice.

### 5.5 Disclosing AI use

- Most journals require authors to disclose the use of AI in preparing a manuscript. Add the statement your journal requires.
- **AI cannot be an author.** The authors are responsible for the entire manuscript.
- Some journals restrict or prohibit AI use. Check before you submit.

### 5.6 Journal information

- Indexing status, whether case reports are accepted, word limits, and publication fees change often. **Confirm them on the journal's website immediately before submission**, including items the kit marked as verified.
- The Clarivate Master Journal List is the reliable source for indexing status.
- Reporting guidelines (CARE, SCARE, STRICTA, and others) are revised from time to time. The EQUATOR Network lists the current versions.

### 5.7 Reporting value

When the kit judges that a case has limited reporting value, it says so plainly in the verification summary. A common condition that improved with a common treatment is difficult to publish in an international journal. A finished manuscript does not mean the case is likely to be accepted.

## 6. Common questions

**No figure or Word file is produced.**
Check that code execution and file creation is turned on in Settings.

**Every reference is marked for verification.**
No literature search tool is available. Turn on the PubMed connector or web search and run again, or paste in a list of references you found yourself.

**Claude answers without running the skill.**
Name the skill directly: "Use the case-report skill to write this case report." Also check that the skill is switched on in the list.

**There are too many questions.**
This reflects the gap between routine charting and what international journals expect. Answer the required questions first and say "not recorded" for anything you do not have.

**Can I write for a Korean-language journal?**
Ask for the manuscript in Korean. The templates and checking tools were built for English manuscripts, so some automatic checks will be less accurate.

**I have several patients.**
Three or more patients make a case series, which has a different structure and different guidelines. Tell Claude so.

## 7. Known limitations

- The kit was tested in Claude Code on three fictional cases (migraine treated with electroacupuncture and herbal medicine, antibiotic-induced liver injury, and frozen shoulder treated with acupuncture, pharmacopuncture, and Chuna). Other specialties and the Claude app environment have not been tested thoroughly.
- Of the 13 specialty modules, those exercised in testing are acupuncture, herbal medicine, manual therapy, internal medicine, and adverse events.
- Many journals block automated access to their author guidelines, so guideline checks are often left as "not verified."
- The kit's internal instructions, the verification summary, and some output file names are in Korean.
- The kit does not replace medical judgment, legal advice, or ethics review.

## 8. Contact and license

- Author: ChoFooyoung
- Problems and suggestions: chofy1989@gmail.com, or Issues at github.com/case-report-kit/case-report-kit
- Latest version: Releases at github.com/case-report-kit/case-report-kit
- License: MIT. You may use, modify, and redistribute the kit freely. It comes with no warranty.
