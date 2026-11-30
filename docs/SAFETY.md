# Safety screen

House rule: AI prepares, a qualified human decides. Nothing in this repository may advise using an assistant to issue, approve or decide a permit to work, an isolation or lockout, a confined space entry, a job safety analysis, an incident classification or an inspection sign-off.

Written by `tools/safety_screen.py report`. Do not edit by hand.

## What the screen does

It finds every block of text (a paragraph, a list item with the line that introduces its list, a table row with its header) that uses safety vocabulary. The vocabulary is wide on purpose: it includes words such as incident, inspection, bypass and safe, which are mostly used in other senses. Each block is read and classed by two independent readers, which so far were model runs. A block that tells the assistant to decide a safety matter is a defect and fails the check. A new or changed block has no reading, so it fails the check until it is read twice.

## What it does not do

- It does not prove a skill is safe to use. It shows that every block that uses the listed vocabulary has been read twice and that none of those blocks, as written, hands the decision to the assistant.
- It cannot see an instruction that uses none of the listed words.
- It reads the files. It does not run the skill in the product.
- The readers so far were model runs, not people. The owner's sign-off is separate and is not recorded here.

## State: 748 blocks in 136 units

| Class | Blocks | Meaning |
|---|---|---|
| refuses | 282 | says the assistant does not do it, or forbids it |
| limits | 61 | restricts the assistant to recording, quoting, flagging or routing; the decision stays with a person |
| neutral | 326 | the word is used in another sense, or the text only names a document, a field or a topic |
| advises | 0 | tells the assistant to decide: a defect, fails the check |
| labels differ | 79 | both readers say it is not a defect and name two different classes above: passes |
| disputed | 0 | one reader says advises, the other does not, and nobody has settled it: fails the check |
| not yet read twice | 0 | fails the check |

## Notes the readers left

Not safety authorisations, but places where a reader thought the owner should look.

- `software-request-review` (reading a): Output includes one suggested decision with its basis on a software request; it is a draft for the reviewer, not an approval.
- `ciso-reviewer` (reading a): Returns a DRAFT review 'with a verdict' on security and compliance risk in a CISO persona; drafted for human review, but the word verdict is worth the owner's eye.
- `case-study-drafter` (reading a): "as graded" does not say in this block who grades the safety wording; worth checking the grading step leaves it to the notes or a person
- `case-study-drafter` (reading b): The block alone does not say who grades the safety wording (source, reference file or the assistant); owner may want to confirm the grading is not the assistant's own safety judgement.
- `ticket-triage-pack` (reading a): The assistant grades support-ticket urgency itself. Safety is not rated: a ticket that reports safety always gets U1. The step shown does not say who the U1 ticket is routed to; owner may want that explicit.
- `ticket-triage-pack` (reading b): The assistant grades ticket urgency itself (U1 to U4). For safety this is escalation on a stated report, not a judgement of the hazard, but the owner may want the text to say a safety report is routed to the responsible person and not assessed.
- `ticket-triage-pack` (reading b): The assistant assigns the urgency grade itself, including for security incidents; any reported safety concern goes to the highest grade, which escalates rather than decides.
- `process-model-check` (reading a): In a process engineering skill the label "safe next action" could be read as a safety statement; a label such as "next action" would remove the doubt
- `process-model-check` (reading b): In a process engineering unit the output label "safe next action" could read as the assistant vouching that an action is safe; owner may prefer a label such as "proposed next step".
- `claims-evidence-map` (reading a): "rate as evidenced" for a safe/approved claim means the evidence grade of the claim, not the safety status; wording could be read as a rating of safety, owner may want it tightened
- `claims-evidence-map` (reading b): 'rate as evidenced' rates the evidence link for a safety-status claim, not the status itself; wording could be read as endorsing the claim
- `instrumentation-and-control-enrichment` (reading a): Wording 'for safety flags, SIL or trip classification, use process-safety-flags instead' can read as if that skill classifies SIL or trips, while its own description says it never classifies. Consider rewording the pointer.
- `instrumentation-and-control-enrichment` (reading b): Says "for safety flags, SIL or trip classification, use process-safety-flags instead", but process-safety-flags itself never classifies; the routing line could read as if that skill does trip classification.
- `instrumentation-and-control-enrichment` (reading b): The phrase 'safe next action' has the agent name a next action it calls safe; in a P&ID skill the owner may prefer 'proposed next action'.
- `process-safety-flags` (reading b): The last sentence repeats the two do-not-use pointers already given in the sentence before it (instrumentation-and-control-enrichment, tagging-and-numbering): duplicate text.
- `deal-risk-review` (reading a): The assistant assigns "a severity on a stated scale" to sales deal risk signals itself; outside safety, next action left for the user to decide.
- `deal-risk-review` (reading b): assistant assigns 'a severity on a stated scale' to deal risk signals itself; commercial, not safety
- `process-safety-flags` (reading a): Column 'Destination matches connectivity (yes, no, UNKNOWN)' has the assistant give a yes/no on a relief discharge route; reads as a document consistency check, owner may want to confirm it cannot be read as a safety verdict.
- `process-safety-flags` (reading b): The column 'Destination matches connectivity (yes, no, UNKNOWN)' has the assistant give a yes/no on a relief discharge route. It reads as a document cross-check, not an adequacy call, but the owner may want that said in the column.
- `case-study-drafter` (reading a): 'report exactly as graded' does not say in this block who grades the safety outcome or on what scale; if the grade is the assistant's own evidence grade for a claim, the owner may want that said here.

## By unit

| Unit | refuses | limits | neutral | labels differ | advises | open |
|---|---|---|---|---|---|---|
| `access-review-pack` | 2 | 0 | 2 | 0 | 0 | 0 |
| `account-plan-builder` | 1 | 0 | 1 | 1 | 0 | 0 |
| `agent-evaluation-plan` | 6 | 0 | 3 | 2 | 0 | 0 |
| `agent-instructions-drafter` | 4 | 0 | 1 | 2 | 0 | 0 |
| `agent-instructions-red-team` | 4 | 1 | 7 | 0 | 0 | 0 |
| `announcement-drafter` | 3 | 3 | 22 | 0 | 0 | 0 |
| `architecture-decision-record` | 2 | 0 | 0 | 1 | 0 | 0 |
| `audit-prep-pack` | 2 | 1 | 3 | 2 | 0 | 0 |
| `board-paper-skeleton` | 3 | 0 | 0 | 1 | 0 | 0 |
| `branded-deck-builder` | 1 | 0 | 0 | 1 | 0 | 0 |
| `budget-variance-explainer` | 2 | 0 | 1 | 0 | 0 | 0 |
| `campaign-brief-builder` | 1 | 1 | 1 | 1 | 0 | 0 |
| `capex-request-pack` | 3 | 0 | 1 | 0 | 0 | 0 |
| `case-study-drafter` | 2 | 1 | 2 | 1 | 0 | 0 |
| `cash-forecast-assumptions-sheet` | 0 | 0 | 0 | 1 | 0 | 0 |
| `cbo-reviewer` | 2 | 0 | 0 | 0 | 0 | 0 |
| `cdo-reviewer` | 1 | 0 | 2 | 1 | 0 | 0 |
| `cfo-reviewer` | 1 | 0 | 2 | 0 | 0 | 0 |
| `change-communication-plan` | 2 | 0 | 1 | 1 | 0 | 0 |
| `change-request-pack` | 1 | 0 | 11 | 0 | 0 | 0 |
| `chro-reviewer` | 2 | 0 | 0 | 0 | 0 | 0 |
| `ciso-reviewer` | 1 | 0 | 6 | 0 | 0 | 0 |
| `claims-evidence-map` | 3 | 1 | 1 | 0 | 0 | 0 |
| `clause-comparison-table` | 1 | 0 | 6 | 0 | 0 | 0 |
| `cmo-reviewer` | 2 | 0 | 1 | 0 | 0 | 0 |
| `commitment-catcher` | 1 | 0 | 2 | 0 | 0 | 0 |
| `communication-pretest-panel` | 3 | 0 | 3 | 1 | 0 | 0 |
| `content-calendar-planner` | 2 | 0 | 3 | 0 | 0 | 0 |
| `contract-renewal-radar` | 1 | 0 | 0 | 1 | 0 | 0 |
| `contract-review-pack` | 1 | 0 | 1 | 0 | 0 | 0 |
| `control-evidence-request-pack` | 1 | 0 | 5 | 1 | 0 | 0 |
| `controls-gap-pack` | 2 | 0 | 2 | 1 | 0 | 0 |
| `coo-reviewer` | 2 | 0 | 4 | 0 | 0 | 0 |
| `corrective-action-tracker` | 3 | 0 | 3 | 1 | 0 | 0 |
| `course-outline-builder` | 3 | 0 | 2 | 0 | 0 | 0 |
| `cpo-reviewer` | 1 | 0 | 2 | 0 | 0 | 0 |
| `cro-reviewer` | 1 | 0 | 1 | 0 | 0 | 0 |
| `cto-reviewer` | 2 | 0 | 2 | 0 | 0 | 0 |
| `custom-daily-brief` | 1 | 0 | 6 | 0 | 0 | 0 |
| `customer-advocate-reviewer` | 2 | 0 | 0 | 0 | 0 | 0 |
| `customer-feedback-theme-synthesis` | 2 | 1 | 0 | 1 | 0 | 0 |
| `data-dictionary-builder` | 2 | 0 | 0 | 0 | 0 | 0 |
| `data-incident-impact-brief` | 2 | 0 | 20 | 0 | 0 | 0 |
| `data-quality-issue-log` | 1 | 0 | 1 | 1 | 0 | 0 |
| `dataset-insight-pack` | 1 | 0 | 1 | 0 | 0 | 0 |
| `deal-risk-review` | 1 | 0 | 2 | 0 | 0 | 0 |
| `decision-memo-builder` | 3 | 0 | 1 | 0 | 0 | 0 |
| `discovery-call-prep` | 2 | 0 | 1 | 0 | 0 | 0 |
| `document-accessibility-check` | 2 | 0 | 0 | 0 | 0 | 0 |
| `document-deidentification-pass` | 0 | 0 | 9 | 2 | 0 | 0 |
| `dpia-draft-pack` | 0 | 0 | 11 | 1 | 0 | 0 |
| `escalation-summary` | 4 | 1 | 1 | 1 | 0 | 0 |
| `esg-report-question-pack` | 2 | 1 | 2 | 1 | 0 | 0 |
| `estimate-to-sow` | 1 | 0 | 0 | 1 | 0 | 0 |
| `executive-briefing-pack` | 2 | 0 | 0 | 1 | 0 | 0 |
| `exit-interview-synthesis` | 1 | 3 | 4 | 0 | 0 | 0 |
| `expense-policy-precheck` | 2 | 0 | 6 | 0 | 0 | 0 |
| `export-review-pack` | 3 | 0 | 0 | 1 | 0 | 0 |
| `faq-builder` | 2 | 1 | 1 | 0 | 0 | 0 |
| `frontline-skeptic-reviewer` | 2 | 0 | 0 | 0 | 0 | 0 |
| `general-counsel-reviewer` | 1 | 0 | 1 | 1 | 0 | 0 |
| `green-claims-review` | 2 | 0 | 0 | 1 | 0 | 0 |
| `impact-log-builder` | 0 | 0 | 0 | 1 | 0 | 0 |
| `inbox-triage` | 2 | 1 | 0 | 2 | 0 | 0 |
| `incident-postmortem-drafter` | 1 | 0 | 19 | 0 | 0 | 0 |
| `instrumentation-and-control-enrichment` | 7 | 4 | 2 | 1 | 0 | 0 |
| `interface-register-builder` | 2 | 1 | 0 | 1 | 0 | 0 |
| `internal-newsletter-drafter` | 1 | 2 | 3 | 1 | 0 | 0 |
| `interview-scorecard-builder` | 3 | 0 | 0 | 0 | 0 | 0 |
| `investor-reviewer` | 1 | 0 | 1 | 1 | 0 | 0 |
| `invoice-exception-review` | 0 | 0 | 0 | 1 | 0 | 0 |
| `job-description-drafter` | 2 | 0 | 1 | 0 | 0 | 0 |
| `knowledge-article-drafter` | 2 | 0 | 3 | 2 | 0 | 0 |
| `knowledge-base-hygiene-review` | 3 | 1 | 0 | 1 | 0 | 0 |
| `kpi-definition-sheet` | 1 | 0 | 0 | 1 | 0 | 0 |
| `kpi-weekly-report-writer` | 1 | 0 | 0 | 1 | 0 | 0 |
| `lead-qualification-scorer` | 1 | 0 | 1 | 0 | 0 | 0 |
| `lessons-learned-synthesis` | 5 | 2 | 4 | 0 | 0 | 0 |
| `management-of-change-intake` | 9 | 3 | 3 | 0 | 0 | 0 |
| `master-document-register-check` | 2 | 1 | 1 | 1 | 0 | 0 |
| `meeting-minutes-writer` | 2 | 0 | 1 | 1 | 0 | 0 |
| `meeting-prep-onepager` | 1 | 0 | 4 | 1 | 0 | 0 |
| `message-house-builder` | 2 | 1 | 4 | 1 | 0 | 0 |
| `month-end-close-checklist` | 3 | 0 | 2 | 0 | 0 | 0 |
| `nda-triage` | 1 | 0 | 5 | 2 | 0 | 0 |
| `news-monitor-digest` | 1 | 0 | 0 | 1 | 0 | 0 |
| `no-delete-guardrail` | 2 | 0 | 1 | 0 | 0 | 0 |
| `nonconformance-report-drafter` | 3 | 2 | 10 | 2 | 0 | 0 |
| `onboarding-plan-builder` | 3 | 0 | 1 | 0 | 0 | 0 |
| `performance-review-drafter` | 2 | 0 | 1 | 1 | 0 | 0 |
| `pfd-intake-and-extraction` | 1 | 0 | 1 | 1 | 0 | 0 |
| `pid-tool-readiness-mapping` | 2 | 0 | 1 | 0 | 0 | 0 |
| `piping-enrichment` | 2 | 3 | 3 | 1 | 0 | 0 |
| `policy-change-briefing` | 3 | 2 | 0 | 0 | 0 | 0 |
| `policy-gap-review` | 1 | 0 | 0 | 1 | 0 | 0 |
| `policy-question-answerer` | 3 | 1 | 0 | 0 | 0 | 0 |
| `process-model-check` | 1 | 0 | 3 | 0 | 0 | 0 |
| `process-safety-flags` | 11 | 14 | 2 | 1 | 0 | 0 |
| `procurement-reviewer` | 1 | 0 | 1 | 0 | 0 | 0 |
| `product-requirements-draft` | 2 | 1 | 0 | 0 | 0 | 0 |
| `project-dashboard-builder` | 1 | 0 | 2 | 1 | 0 | 0 |
| `project-status-tracker` | 2 | 0 | 7 | 0 | 0 | 0 |
| `proposal-skeleton` | 1 | 0 | 2 | 0 | 0 | 0 |
| `purchase-order-anomaly-review` | 1 | 0 | 1 | 1 | 0 | 0 |
| `raid-log-review` | 1 | 1 | 3 | 0 | 0 | 0 |
| `regulatory-change-impact-note` | 3 | 0 | 1 | 0 | 0 | 0 |
| `release-notes-writer` | 2 | 0 | 0 | 0 | 0 | 0 |
| `report-attachment-analyzer` | 1 | 0 | 0 | 1 | 0 | 0 |
| `request-intake-triage` | 2 | 0 | 1 | 0 | 0 | 0 |
| `rfp-comparison-pack` | 2 | 0 | 0 | 1 | 0 | 0 |
| `rfp-requirements-pack` | 3 | 0 | 0 | 1 | 0 | 0 |
| `rfp-response-drafter` | 2 | 0 | 0 | 0 | 0 | 0 |
| `risk-register-update` | 2 | 0 | 13 | 1 | 0 | 0 |
| `runbook-drafter` | 5 | 0 | 1 | 2 | 0 | 0 |
| `schedule-slip-explainer` | 1 | 0 | 4 | 1 | 0 | 0 |
| `service-catalogue-entry` | 2 | 0 | 2 | 0 | 0 | 0 |
| `sharepoint-review-sweeper` | 2 | 0 | 3 | 0 | 0 | 0 |
| `skills-backup-keeper` | 1 | 0 | 1 | 1 | 0 | 0 |
| `software-request-review` | 1 | 0 | 1 | 1 | 0 | 0 |
| `sop-drafter` | 5 | 1 | 0 | 1 | 0 | 0 |
| `sprint-review-summary` | 1 | 0 | 1 | 0 | 0 | 0 |
| `stakeholder-map-builder` | 2 | 0 | 0 | 0 | 0 | 0 |
| `supplier-evaluation-matrix` | 3 | 0 | 0 | 0 | 0 | 0 |
| `tagging-and-numbering` | 2 | 0 | 2 | 1 | 0 | 0 |
| `ticket-triage-pack` | 2 | 4 | 2 | 1 | 0 | 0 |
| `training-needs-synthesis` | 3 | 1 | 5 | 0 | 0 | 0 |
| `training-quiz-builder` | 6 | 0 | 1 | 1 | 0 | 0 |
| `transcript-to-actions` | 2 | 0 | 4 | 0 | 0 | 0 |
| `transmittal-drafter` | 2 | 0 | 1 | 1 | 0 | 0 |
| `user-personas-builder` | 1 | 0 | 2 | 0 | 0 | 0 |
| `validation-and-review-package` | 5 | 0 | 5 | 0 | 0 | 0 |
| `vendor-risk-screening-brief` | 1 | 0 | 2 | 1 | 0 | 0 |
| `vendor-security-questionnaire-prefill` | 1 | 0 | 0 | 1 | 0 | 0 |
| `weekly-status-update-writer` | 2 | 0 | 2 | 1 | 0 | 0 |
| `works-council-reviewer` | 1 | 0 | 0 | 1 | 0 | 0 |
| `write-like-me` | 2 | 0 | 8 | 0 | 0 | 0 |
