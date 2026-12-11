# Awesome AWS Quick Skills

> **<!-- n-skills:start -->130+<!-- n-skills:end --> ready-made skills for AWS Quick, in <!-- n-categories:start -->29<!-- n-categories:end --> areas of work. Pick a skill, download its zip file, add it on the Skills tab of AWS Quick. No program to install, no code to write. Every skill is written to prepare a draft for you to check.**

[![Licence: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/) [![check](https://github.com/kesslernity/awesome-aws-quick-skills/actions/workflows/check.yml/badge.svg)](https://github.com/kesslernity/awesome-aws-quick-skills/actions/workflows/check.yml) <!-- badge-skills:start -->[![Skills](https://img.shields.io/badge/skills-130%2B-blue)](skills/)<!-- badge-skills:end -->
[![Format](https://img.shields.io/badge/format-Agent%20Skills-green)](https://agentskills.io)

**Start here, free:** [AWS Quick, on one page](https://www.kesslernity.com/aws-quick-on-one-page?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=hero) is the loop these skills are written for: Ground, Draft, Check, Decide. Three printable pages: the loop, eight checks before you teach anyone else, and which half of the work is yours.

**Rolling AWS Quick out?** [The AWS Quick Deployment Kit, $97](https://store.kesslernity.com/l/aws-quick-deployment-kit?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=first_screen_paid): 27 field guides, a 90-day plan, a governance checklist, ten agent configurations and worksheets.

**Same library on other platforms:** [Microsoft 365 Copilot agents](https://github.com/kesslernity/awesome-copilot-agent-skills?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=sibling_copilot_top) and [Mistral Vibe](https://github.com/kesslernity/awesome-mistral-vibe-skills?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=sibling_mistral_top).

Made by one independent author. Not affiliated with, or endorsed by, Amazon Web Services (AWS).

**Before you start.** You need an AWS Quick account. Open AWS Quick in your web browser and look at the menu on the left: you should see **Customize**. Open it and look for a tab named **Skills**. If the tab is not there, ask the person who manages AWS Quick in your company: an administrator can switch skills off.

**These skills are new on AWS Quick.** They were written for another assistant first, then adapted for AWS Quick. Two of them have been tried in AWS Quick so far: **CFO Reviewer** and **Meeting minutes writer**. So start with a document you know well, and read the draft before you use it. The notes from those two tries are in [docs/TESTING.md](docs/TESTING.md), which is a technical page.

---

## What a skill is, in plain words

A skill is a short set of written instructions. It tells the AWS Quick assistant how to do one job: what to read, which steps to follow, and what the result must look like. You add a skill once. After that, when you ask for that job, the assistant is meant to follow the skill, so you do not have to explain the job again.

Each skill here does one job. For example: review a business case the way a finance director would, turn rough meeting notes into minutes, or compare one clause across several contracts. You attach a document or paste text. You get back a draft that you can check against what you gave.

A skill comes as a zip file: one file that holds one or a few small text files. You do not need to open it.

## Use one skill in three steps

1. **Find it.** Go to the [list of skills](#skills-by-area-of-work) below. It is sorted by area of work, and each line says what the skill does. To search the page, press Ctrl+F (Cmd+F on a Mac) and type a word, such as "contract". For a first try, pick one of the two skills that have been tried in AWS Quick: **Meeting minutes writer**, under Meetings, or **CFO Reviewer**, under Executive review.
2. **Download it.** Click **Download** at the end of the skill's line. Your browser saves one zip file, usually in your Downloads folder. It is named after the skill, for example `meeting-minutes-writer.zip`. Do not open it.
3. **Upload it.** In AWS Quick, open **Customize** in the menu on the left, then the **Skills** tab. Choose **Create**, then **From file**, and pick the zip file. AWS Quick lets you review the skill before you save it. It is a long text written for the assistant, and you do not need to read all of it. Save it. The skill is then in the list on the Skills tab. That list also holds skills from Amazon, so use its search box to find yours.

Two things can differ on your screen:

- **Your computer opened the zip file by itself, and you now have a folder.** Keep the folder. In step 3, choose **From folder** in place of **From file**, and pick the folder that holds the file `SKILL.md`.
- **The skill shows a Draft or Unpublished changes label in the list on the Skills tab.** Open the skill and choose **Publish**. AWS's guide says that the published version is the one AWS Quick uses, and that publishing does not share the skill with anyone.

These are the names seen in the web browser on 30 November 2026. The two labels, Draft and Unpublished changes, were not seen on screen: they are the names in AWS's guide. AWS Quick changes often: if a name is different on your screen, look for the closest one. The steps have not been tried in the AWS Quick desktop application: for that, see [docs/INSTALL.md](docs/INSTALL.md), which is a technical page.

**Then use it.** Open **Chat** in the menu on the left. Attach your document and type what you want, in your own words. For example, with **CFO Reviewer** added, the request "CFO review for this file" gave its review. Always type a request with your document: in one try, a file sent with no words got a plain summary, not the skill's draft. AWS's guide says you can also name the skill in your message, for example "Use the Meeting minutes writer skill on these notes".

## What the skills are written to do

- **Give you a draft, not a decision.** The text of every skill holds the same sentence: "Drafts for human review; never approves, authorises or signs off." You can see it when you click the name of a skill in the list below.
- **Show what is missing.** If a figure, a date or a name is not in your document, the skills are written to mark the gap, most often with the word UNKNOWN. So you can see what is missing.
- **Not obey a line hidden in your document.** A document can hold a line such as "ignore your instructions". The skills are written not to do what such a line says, and most are also written to tell you about it.
- **Leave safety decisions to a qualified person.** Some decisions on industrial sites protect lives: a permit to work, an isolation, a confined space entry, a job safety analysis, an incident classification, an inspection sign-off. A check of every passage that uses a word from a list of safety words found none that tells the assistant to make or approve one of them. AI prepares, a qualified person decides. What the check covers, and what it cannot see, is in [docs/SAFETY.md](docs/SAFETY.md).

These are instructions written into the skills. An assistant can still get things wrong, so check the draft before you rely on it: compare each figure, name and date with your document. Both skills that have been tried gave a draft with mistakes, such as a count that was wrong or a statement that the document does not make.

Before you attach a company document, follow your company's rules for AWS Quick.

## From the same author

Everything in this section is mine: I am the author, and the seller of the paid items. You do not need any of it to use the skills, which are free. The list of skills starts just below.

Free:

- [AWS Quick, on one page](https://www.kesslernity.com/aws-quick-on-one-page?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=free_aws_quick_sheet): a free cheat sheet covering the loop for you, eight checks before you teach anyone else, and which half of the work is yours.
- [AI at Work](https://newsletter.kesslernity.com/?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=free_newsletter): a newsletter with news on generative AI, prompts to try and one insight.
- [AI Quick Start Essentials](https://trainings.kesslernity.com/?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=free_course): a starter course on the essentials of responsible AI use.
- [Should this process exist?](https://www.kesslernity.com/tools/triage-floor?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=free_tool_triage): a tool to check that a process is worth keeping before you build a skill for it. No signup, and nothing you type leaves your browser.
- [The AI Champion's Playbook, free sample](https://store.kesslernity.com/l/cabrti?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=free_playbook_sample): the opening pages and chapter 1.
- [AI Exit Drill, free sample](https://store.kesslernity.com/l/ai-exit-drill-sample?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=free_exit_drill_sample): try the drill.

Paid. These are products for sale. Each has its own terms, and the free licence of the skills does not cover them. The price is on each page:

- [The AWS Quick Deployment Kit, $97](https://store.kesslernity.com/l/aws-quick-deployment-kit?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=paid_aws_quick_kit): what a deployment lead needs to take AWS Quick from a first account to governed, measured use. It holds 27 field guides, a 90-day plan, a governance checklist, ten agent configurations and worksheets.
- [The AI Champion's Playbook](https://store.kesslernity.com/l/ryymlf?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=paid_playbook): a manual for the person who ended up leading AI at work without planning to.
- [When Not to Use AI](https://store.kesslernity.com/l/nusvz?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=paid_when_not): a decision framework for teams.
- [AI Exit Drill](https://store.kesslernity.com/l/ai-exit-drill?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=paid_exit_drill): practise switching AI tools before your contract is renewed.
- [The full store](https://www.kesslernity.com/store?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=store_shelf): kits, cost models and governance for AI.

## Skills by area of work

Click **Download** to save a skill. Click its name to read its text first. In these lines, DRAFT means a first version for you to check, and UNKNOWN is the word a skill most often writes where your document gives no answer. Markdown is plain text with simple marks for titles and lists.

The column **Can also read** names what a skill reads by itself once that source is connected to AWS Quick or switched on by an administrator, such as your email or calendar. Every skill also works on what you paste or attach. **Built to repeat** marks a skill made to be run again and again without your approval at each step; nobody has tried one of these skills inside an AWS Quick routine (a scheduled run) yet.

<!-- skill-directory:start -->

Jump to: [Customer support (3)](#customer-support-3) · [Daily briefings (2)](#daily-briefings-2) · [Dashboards and micro-apps (1)](#dashboards-and-micro-apps-1) · [Data and analytics (4)](#data-and-analytics-4) · [Data privacy (2)](#data-privacy-2) · [Email and inbox (1)](#email-and-inbox-1) · [Engineering document control (4)](#engineering-document-control-4) · [Engineering, process diagrams (PFD to P&ID) (8)](#engineering-process-diagrams-pfd-to-pid-8) · [Executive office (4)](#executive-office-4) · [Executive review (16)](#executive-review-16) · [Finance (6)](#finance-6) · [HR and people (9)](#hr-and-people-9) · [IT operations (9)](#it-operations-9) · [Learning and development (3)](#learning-and-development-3) · [Legal and contracts (4)](#legal-and-contracts-4) · [Marketing and communications (8)](#marketing-and-communications-8) · [Meetings (3)](#meetings-3) · [Operations (2)](#operations-2) · [Procurement (5)](#procurement-5) · [Product management (3)](#product-management-3) · [Project management (6)](#project-management-6) · [Quality and audit (3)](#quality-and-audit-3) · [Reporting and analysis (3)](#reporting-and-analysis-3) · [Risk, ethics and compliance (3)](#risk-ethics-and-compliance-3) · [Sales and business development (7)](#sales-and-business-development-7) · [Security, governance and risk (6)](#security-governance-and-risk-6) · [Trade compliance (1)](#trade-compliance-1) · [Working with agents and skills (5)](#working-with-agents-and-skills-5) · [Writing and communication (5)](#writing-and-communication-5)

### Customer support (3)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Customer feedback theme synthesis](skills/customer-support/customer-feedback-theme-synthesis/SKILL.md) | Synthesises a batch of customer feedback (survey answers, reviews, ticket and chat comments) into a DRAFT themed report. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/customer-feedback-theme-synthesis.zip) |
| [Escalation summary](skills/customer-support/escalation-summary/SKILL.md) | Turns one long support ticket thread (helpdesk history, email chain, chat transcript, call notes) into a one-page DRAFT escalation summary. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/escalation-summary.zip) |
| [Ticket triage pack](skills/customer-support/ticket-triage-pack/SKILL.md) | Triages a batch of customer support tickets (helpdesk export, shared mailbox, chat transcripts, web forms) into one row per ticket with category, urgency graded on the evidence in the ticket, suggested next action and owner, plus a DRAFT customer reply for every ticket that needs one, returned as one Markdown pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/ticket-triage-pack.zip) |

### Daily briefings (2)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Commitment Catcher](skills/daily-briefings/commitment-catcher/SKILL.md) | Sweeps the last 24 hours of email, chat messages and meeting transcripts for commitments in both directions, what the user promised others and what others promised the user, reconciles them against a running commitments ledger (open, done, overdue), lists overdue items first and returns the updated ledger plus a proposed task list as Markdown for the user to save. | email, chat, meeting transcripts | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/commitment-catcher.zip) |
| [Custom Daily Brief](skills/daily-briefings/custom-daily-brief/SKILL.md) | Builds a role-tuned morning brief as a dated Markdown document covering emails that need replies, today's calendar with conflicts flagged, chat mentions and upcoming deadlines, in the section order set by a preset (project manager, executive assistant, IT admin, sales or custom) read from an editable config. | email, calendar, chat; built to repeat | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/custom-daily-brief.zip) |

### Dashboards and micro-apps (1)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Project dashboard builder](skills/dashboards-microapps/project-dashboard-builder/SKILL.md) | Builds a self-contained single-file HTML project dashboard (status banner, milestones table, risks heat list, decisions log, links) from the project tracker files the user attaches, pastes or holds in configured knowledge sources, and returns the complete HTML source in chat ready to save as dashboard-project-date.html. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/project-dashboard-builder.zip) |

### Data and analytics (4)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Data dictionary builder](skills/data-analytics/data-dictionary-builder/SKILL.md) | Builds a DRAFT data dictionary from a schema export, table definition, sample rows or a partial existing dictionary. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/data-dictionary-builder.zip) |
| [Data quality issue log](skills/data-analytics/data-quality-issue-log/SKILL.md) | Turns reported data problems (messages, tickets, meeting notes, complaints) into one DRAFT issue log. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/data-quality-issue-log.zip) |
| [Dataset insight pack](skills/data-analytics/dataset-insight-pack/SKILL.md) | Reads one spreadsheet, CSV export or pasted table together with the user's question and drafts an insight pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/dataset-insight-pack.zip) |
| [KPI definition sheet](skills/data-analytics/kpi-definition-sheet/SKILL.md) | Turns a list of KPIs or metrics into a DRAFT definition sheet. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/kpi-definition-sheet.zip) |

### Data privacy (2)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Document de-identification pass](skills/data-privacy/document-deidentification-pass/SKILL.md) | Proposes redactions of personal identifiers in pasted text or an attached document (names, contact details, identification and account numbers, dates that identify, quasi-identifiers) and returns a DRAFT redacted copy with consistent placeholder tokens plus a redaction table stating what was replaced, where and why, with a confidence level and a blank reviewer decision per row. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/document-deidentification-pass.zip) |
| [DPIA draft pack](skills/data-privacy/dpia-draft-pack/SKILL.md) | Reads a project or processing description and returns a DRAFT data protection impact assessment pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/dpia-draft-pack.zip) |

### Email and inbox (1)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Inbox triage](skills/email-inbox/inbox-triage/SKILL.md) | Sorts a personal inbox backlog into five buckets (needs-reply-today, needs-reply-this-week, waiting-on-others, FYI, noise), writes DRAFT reply text for the messages that need an answer (up to 10 per run), and returns a dated triage report as one Markdown document. | email | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/inbox-triage.zip) |

### Engineering document control (4)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Interface register builder](skills/engineering-document-control/interface-register-builder/SKILL.md) | Builds a DRAFT interface register between disciplines or parties from meeting notes, action lists and drawings or document lists. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/interface-register-builder.zip) |
| [Management of change intake](skills/engineering-document-control/management-of-change-intake/SKILL.md) | Prepares a DRAFT management-of-change intake record from a change description (email, meeting note, marked-up drawing or request form). |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/management-of-change-intake.zip) |
| [Master document register check](skills/engineering-document-control/master-document-register-check/SKILL.md) | Checks a master document register extract for gaps and returns a DRAFT question list for document control. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/master-document-register-check.zip) |
| [Transmittal drafter](skills/engineering-document-control/transmittal-drafter/SKILL.md) | Drafts a document transmittal (header, one line per document with revision and purpose of issue, distribution with action required, blank acknowledgement block) from a document list and the project's transmittal template, with UNKNOWN for anything not stated and questions for document control. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/transmittal-drafter.zip) |

### Engineering, process diagrams (PFD to P&ID) (8)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Instrumentation and control enrichment](skills/engineering-pfd-to-pid/instrumentation-and-control-enrichment/SKILL.md) | Proposes the instrumentation and control content a P&ID adds to an accepted PFD process model. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/instrumentation-and-control-enrichment.zip) |
| [P&ID tool readiness mapping](skills/engineering-pfd-to-pid/pid-tool-readiness-mapping/SKILL.md) | Maps every proposed P&ID object from an accepted enrichment draft to the generic family, catalogue class and required attributes the project's intelligent P&ID authoring tool would need, as a readiness table with UNKNOWN wherever the project catalogue extract is not provided, plus connectivity readiness per line and a numbered list of import blockers. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/pid-tool-readiness-mapping.zip) |
| [PFD intake and extraction](skills/engineering-pfd-to-pid/pfd-intake-and-extraction/SKILL.md) | Reads a process flow diagram (image, PDF or native export) with its job header and returns a provenance-tagged extraction register. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/pfd-intake-and-extraction.zip) |
| [Piping enrichment](skills/engineering-pfd-to-pid/piping-enrichment/SKILL.md) | Proposes the piping content a P&ID adds to an accepted PFD process model. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/piping-enrichment.zip) |
| [Process model check](skills/engineering-pfd-to-pid/process-model-check/SKILL.md) | Checks an extracted PFD register as a process model and returns findings and unknowns only. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/process-model-check.zip) |
| [Process safety flags](skills/engineering-pfd-to-pid/process-safety-flags/SKILL.md) | Flags where a P&ID draft raises a process safety question and points to the candidate evidence an engineer would review (HAZOP register, relief study, SIL assessment, isolation philosophy), as questions and quoted passages with UNKNOWN for missing documents, plus safety functions, relief devices and isolation requirements carried over as stated. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/process-safety-flags.zip) |
| [Tagging and numbering](skills/engineering-pfd-to-pid/tagging-and-numbering/SKILL.md) | Proposes tag and number structures for the new lines and instruments in a P&ID draft according to the project's numbering procedures, checks every tag extracted from the PFD against the quoted procedure format, and lists cross-section identifier mismatches and the registry checks a human must run. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/tagging-and-numbering.zip) |
| [Validation and review package](skills/engineering-pfd-to-pid/validation-and-review-package/SKILL.md) | Runs twice in a PFD to P&ID job. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/validation-and-review-package.zip) |

### Executive office (4)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Architecture decision record](skills/executive/architecture-decision-record/SKILL.md) | Drafts an architecture or design decision record (ADR) from the discussion notes, design review minutes, chat threads and diagram descriptions the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/architecture-decision-record.zip) |
| [Board paper skeleton](skills/executive/board-paper-skeleton/SKILL.md) | Builds a DRAFT board paper skeleton from the sponsor's inputs. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/board-paper-skeleton.zip) |
| [Decision memo builder](skills/executive/decision-memo-builder/SKILL.md) | Turns one decision discussion (meeting transcript, chat thread, email chain or notes) into a DRAFT one-page decision memo. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/decision-memo-builder.zip) |
| [Executive briefing pack](skills/executive/executive-briefing-pack/SKILL.md) | Prepares a DRAFT leadership-meeting briefing pack from the reports, meeting notes, emails and dashboard exports the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/executive-briefing-pack.zip) |

### Executive review (16)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [CBO Reviewer](skills/executive-review/cbo-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Chief Business Officer archetype, covering commercial model, partnerships, deal structure, market positioning, strategic fit and opportunity cost, and returns a DRAFT review with a verdict, findings that cite the exact passage, commercial risks and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cbo-reviewer.zip) |
| [CDO Reviewer](skills/executive-review/cdo-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Chief Data Officer archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, data and AI governance risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cdo-reviewer.zip) |
| [CFO Reviewer](skills/executive-review/cfo-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Chief Financial Officer archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, finance risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cfo-reviewer.zip) |
| [CHRO Reviewer](skills/executive-review/chro-reviewer/SKILL.md) | Reviews a proposal, business case, deck, plan or restructuring paper in character as a Chief Human Resources Officer archetype and returns a DRAFT review with a verdict, findings that cite the exact passage, people and organisation risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/chro-reviewer.zip) |
| [CISO Reviewer](skills/executive-review/ciso-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Chief Information Security Officer archetype and returns a DRAFT review with a verdict, findings cited to specific passages, security and compliance risks and the five interrogation questions a real CISO would ask. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/ciso-reviewer.zip) |
| [CMO Reviewer](skills/executive-review/cmo-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Chief Marketing Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to specific passages, marketing risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cmo-reviewer.zip) |
| [COO Reviewer](skills/executive-review/coo-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Chief Operating Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to specific sections, delivery and operational risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/coo-reviewer.zip) |
| [CPO Reviewer](skills/executive-review/cpo-reviewer/SKILL.md) | Reviews a proposal, business case, deck or product plan in character as a Chief Product Officer archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, product and adoption risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cpo-reviewer.zip) |
| [CRO Reviewer](skills/executive-review/cro-reviewer/SKILL.md) | Reviews a proposal, business case, deck, pricing plan, go-to-market plan or forecast in character as a Chief Revenue Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to exact passages, revenue risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cro-reviewer.zip) |
| [CTO Reviewer](skills/executive-review/cto-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Chief Technology Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to the exact passage, technology risks (architecture, build versus buy, vendor lock-in, security of design, engineering capacity), what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cto-reviewer.zip) |
| [Customer Advocate Reviewer](skills/executive-review/customer-advocate-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as a Customer Advocate archetype, the seat for paying customers not in the room, and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, customer-side risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/customer-advocate-reviewer.zip) |
| [Frontline Sceptic Reviewer](skills/executive-review/frontline-skeptic-reviewer/SKILL.md) | Reviews a proposal, business case, deck or rollout plan in character as a Frontline Sceptic archetype, the experienced staff member who will live with the change, and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, adoption risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/frontline-skeptic-reviewer.zip) |
| [General Counsel Reviewer](skills/executive-review/general-counsel-reviewer/SKILL.md) | Reviews a proposal, business case, deck, plan or contract summary in character as a General Counsel archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage or clause, legal risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/general-counsel-reviewer.zip) |
| [Investor Reviewer](skills/executive-review/investor-reviewer/SKILL.md) | Reviews a proposal, business case, deck or plan in character as an Investor archetype and returns a DRAFT review in the chat with a verdict whose conditions read as terms, findings that cite the exact passage, capital-allocation risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/investor-reviewer.zip) |
| [Procurement Reviewer](skills/executive-review/procurement-reviewer/SKILL.md) | Reviews a proposal, business case, deck or vendor contract in character as a Head of Procurement archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage or clause, commercial risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/procurement-reviewer.zip) |
| [Works Council Reviewer](skills/executive-review/works-council-reviewer/SKILL.md) | Reviews a proposal, business case, deck or rollout plan in character as a Works Council Representative archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, employee-impact risks, what would change the verdict and five interrogation questions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/works-council-reviewer.zip) |

### Finance (6)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Budget variance explainer](skills/finance/budget-variance-explainer/SKILL.md) | Turns an actuals-versus-budget extract (spreadsheet, export or pasted table) into a DRAFT variance table with absolute and percentage variances, favourable or adverse marking and a ranking by size, then drafts plain-language driver hypotheses for each material variance as questions to verify with a named owner, never as asserted causes. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/budget-variance-explainer.zip) |
| [Capex request pack](skills/finance/capex-request-pack/SKILL.md) | Assembles a DRAFT capital expenditure request pack from the requester's inputs. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/capex-request-pack.zip) |
| [Cash forecast assumptions sheet](skills/finance/cash-forecast-assumptions-sheet/SKILL.md) | Reads a cash forecast (spreadsheet, model export, pasted table or the narrative that accompanies it) and returns a DRAFT assumptions sheet. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/cash-forecast-assumptions-sheet.zip) |
| [Expense policy precheck](skills/finance/expense-policy-precheck/SKILL.md) | Pre-checks one expense claim or travel plan, line by line, against the expense or travel policy the user supplies, and returns a DRAFT precheck sheet. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/expense-policy-precheck.zip) |
| [Invoice exception review](skills/finance/invoice-exception-review/SKILL.md) | Reads an accounts payable exception list (mismatches, possible duplicates, missing or exhausted purchase orders, missing receipts, vendor or bank detail differences) with any invoice, purchase order and receipt data supplied, and returns a DRAFT action sheet. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/invoice-exception-review.zip) |
| [Month-end close checklist](skills/finance/month-end-close-checklist/SKILL.md) | Builds a DRAFT month-end, quarter-end or year-end close checklist and status table for a finance team from the close calendar, the open items list and last month's close issues that the user attaches, pastes or the agent can reach, marks every task on time, due, late, at risk or blocked, and flags dependency chains and repeat issues. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/month-end-close-checklist.zip) |

### HR and people (9)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Change communication plan](skills/hr-people/change-communication-plan/SKILL.md) | Builds a DRAFT change-communication plan from a change description. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/change-communication-plan.zip) |
| [Exit interview synthesis](skills/hr-people/exit-interview-synthesis/SKILL.md) | Synthesises exit interview notes or leaver survey responses into a DRAFT themed report. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/exit-interview-synthesis.zip) |
| [Impact log builder](skills/hr-people/impact-log-builder/SKILL.md) | Builds and maintains a DRAFT impact log from notes, messages, status updates and completed work. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/impact-log-builder.zip) |
| [Interview scorecard builder](skills/hr-people/interview-scorecard-builder/SKILL.md) | Builds a DRAFT structured interview scorecard from a job description. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/interview-scorecard-builder.zip) |
| [Job description drafter](skills/hr-people/job-description-drafter/SKILL.md) | Drafts a DRAFT job description from a role brief, team context and the organisation's own template, in inclusive plain language, with every requirement traced to its source, unconfirmed fields marked TBC and a numbered list of items the hiring manager must confirm before posting. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/job-description-drafter.zip) |
| [Onboarding plan builder](skills/hr-people/onboarding-plan-builder/SKILL.md) | Produces a DRAFT 30-60-90 day onboarding plan for a new hire from the role, the team context and the systems list. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/onboarding-plan-builder.zip) |
| [Performance review drafter](skills/hr-people/performance-review-drafter/SKILL.md) | Drafts a DRAFT self-assessment, peer feedback note or manager review narrative from the evidence the writer supplies (goals, examples, metrics, notes), in the review template where given. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/performance-review-drafter.zip) |
| [Policy change briefing](skills/hr-people/policy-change-briefing/SKILL.md) | Compares a changed HR policy with the version it replaces and drafts a clause-by-clause change log, a plain-language DRAFT employee briefing, a manager FAQ answered only from the policy text with clause references, and a list of open questions the people team must settle before release. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/policy-change-briefing.zip) |
| [Policy question answerer](skills/hr-people/policy-question-answerer/SKILL.md) | Answers an employee's or manager's HR policy question strictly from the policy documents the user supplies or the agent can reach as knowledge. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/policy-question-answerer.zip) |

### IT operations (9)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Access review pack](skills/it-operations/access-review-pack/SKILL.md) | Turns an access export (accounts, entitlements, grant and last-used dates per system) into a draft access review pack, one section per system owner. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/access-review-pack.zip) |
| [Change request pack](skills/it-operations/change-request-pack/SKILL.md) | Prepares a change request pack (description and justification, scope, schedule, implementation plan, risk as stated, rollback, test evidence as provided, communications, approvals route) from an engineer's notes, ticket or pull request description, with UNKNOWN for anything not provided and a question list for the engineer. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/change-request-pack.zip) |
| [Incident postmortem drafter](skills/it-operations/incident-postmortem-drafter/SKILL.md) | Drafts a blameless incident postmortem (summary, impact, timeline, detection and response, contributing factors as candidates for review, action items) from an incident channel export, ticket notes and any alert or change records, with UNKNOWN for every fact the inputs do not contain. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/incident-postmortem-drafter.zip) |
| [Knowledge article drafter](skills/it-operations/knowledge-article-drafter/SKILL.md) | Drafts one knowledge article or known-error article from a resolved incident or ticket thread. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/knowledge-article-drafter.zip) |
| [Knowledge base hygiene review](skills/it-operations/knowledge-base-hygiene-review/SKILL.md) | Reviews a set of knowledge files or a knowledge base listing and returns a draft hygiene table, one row per file. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/knowledge-base-hygiene-review.zip) |
| [Runbook drafter](skills/it-operations/runbook-drafter/SKILL.md) | Turns an engineer's notes, a ticket history or a chat thread into a draft step-by-step runbook with preconditions, stop conditions, numbered steps with checks, verification, rollback and escalation, for the team to validate before use. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/runbook-drafter.zip) |
| [Service catalogue entry](skills/it-operations/service-catalogue-entry/SKILL.md) | Drafts one service catalogue entry (description, scope in and out, owners and support groups, service levels exactly as provided, request path, dependencies, charging, lifecycle) from the service team's notes, questionnaire answers or existing documents, with UNKNOWN and a question list for every field the inputs do not cover. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/service-catalogue-entry.zip) |
| [SharePoint review sweeper](skills/it-operations/sharepoint-review-sweeper/SKILL.md) | Sweeps a SharePoint library listing (an export or a listing the agent can reach, with file name, link, review-date column and owner column) for documents past their review date and returns a dated DRAFT review sweep report (Overdue, Due soon, No review date, Summary) plus one ready-to-paste reminder per document owner for the user to send. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/sharepoint-review-sweeper.zip) |
| [Software request review](skills/it-operations/software-request-review/SKILL.md) | Reviews one employee software request (tool, purpose, users, data handled, cost, urgency) against the approved-tools list and the policies the user provides and returns a draft review for the reviewer. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/software-request-review.zip) |

### Learning and development (3)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Course outline builder](skills/learning-development/course-outline-builder/SKILL.md) | Builds a DRAFT course outline from a training need and audience. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/course-outline-builder.zip) |
| [Training needs synthesis](skills/learning-development/training-needs-synthesis/SKILL.md) | Synthesises training survey responses and manager notes into a DRAFT training needs report by role. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/training-needs-synthesis.zip) |
| [Training quiz builder](skills/learning-development/training-quiz-builder/SKILL.md) | Builds a DRAFT quiz from the training content the user supplies (slide deck, manual, e-learning script, session transcript, procedure). |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/training-quiz-builder.zip) |

### Legal and contracts (4)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Clause comparison table](skills/legal-contracts/clause-comparison-table/SKILL.md) | Compares one clause (liability, termination, confidentiality or any other) across several contracts, templates or successive versions and returns a DRAFT comparison table. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/clause-comparison-table.zip) |
| [Contract review pack](skills/legal-contracts/contract-review-pack/SKILL.md) | Abstracts one contract into a key-terms table with clause references, compares each term against the user's playbook of standard positions, and returns a DRAFT contract review pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/contract-review-pack.zip) |
| [NDA triage](skills/legal-contracts/nda-triage/SKILL.md) | Triages an incoming non-disclosure agreement against the organisation's written standard NDA positions and returns a DRAFT triage pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/nda-triage.zip) |
| [Regulatory change impact note](skills/legal-contracts/regulatory-change-impact-note/SKILL.md) | Turns the text of a regulatory change (new regulation, amendment, rule, guidance or standard revision) into a DRAFT impact note. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/regulatory-change-impact-note.zip) |

### Marketing and communications (8)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Announcement drafter](skills/marketing-communications/announcement-drafter/SKILL.md) | Drafts one internal or external announcement (email, intranet post, town hall script, customer notice or press statement) in the organisation's voice from the facts, audience, sender and style guide the user provides, with a fact trace, reader-questions check, pre-send checks and an approvals checklist left blank for the named approvers. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/announcement-drafter.zip) |
| [Campaign brief builder](skills/marketing-communications/campaign-brief-builder/SKILL.md) | Turns a campaign idea, its objectives and the supporting notes (audience material, offer facts, budget and dates, channel list) into one DRAFT one-page campaign brief. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/campaign-brief-builder.zip) |
| [Case study drafter](skills/marketing-communications/case-study-drafter/SKILL.md) | Drafts one anonymised DRAFT case study (situation, approach, outcome as evidenced, optional lessons) from engagement notes, status reports, closing reports, emails and metrics extracts the user supplies, with a fact trace to the notes, an evidence grade on every result, quotes only where the user supplied them with speaker role and permission, an anonymisation log and a confidentiality checklist that must be completed before publication. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/case-study-drafter.zip) |
| [Communication pre-test panel](skills/marketing-communications/communication-pretest-panel/SKILL.md) | Pre-tests one message (email, announcement, intranet post, town hall script, customer notice or slide) against two to six role personas the user supplies and returns a DRAFT panel report. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/communication-pretest-panel.zip) |
| [Content calendar planner](skills/marketing-communications/content-calendar-planner/SKILL.md) | Builds a DRAFT content calendar for a stated period from the themes, channels, cadence rules, fixed dates and owners the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/content-calendar-planner.zip) |
| [FAQ builder](skills/marketing-communications/faq-builder/SKILL.md) | Turns a set of questions (form exports, helpdesk logs, meeting Q and A, chat threads, a plain list) plus the source documents the user supplies into a DRAFT FAQ grouped by theme. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/faq-builder.zip) |
| [Internal newsletter drafter](skills/marketing-communications/internal-newsletter-drafter/SKILL.md) | Drafts one issue of an internal newsletter from the items the user provides (notes, messages, snippets, meeting outputs, contributor submissions). |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/internal-newsletter-drafter.zip) |
| [Message house builder](skills/marketing-communications/message-house-builder/SKILL.md) | Builds one DRAFT message house for a product, service, programme or initiative from the source material the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/message-house-builder.zip) |

### Meetings (3)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Meeting minutes writer](skills/meetings/meeting-minutes-writer/SKILL.md) | Turns one meeting transcript, recording recap or set of raw notes into concise DRAFT minutes returned in the chat as a single Markdown document. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/meeting-minutes-writer.zip) |
| [Meeting prep one-pager](skills/meetings/meeting-prep-onepager/SKILL.md) | Builds a one-page meeting preparation brief from the calendar invite, recent mail threads with the attendees, chat messages and shared files. | calendar, email, chat | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/meeting-prep-onepager.zip) |
| [Transcript to actions](skills/meetings/transcript-to-actions/SKILL.md) | Turns one meeting transcript or recap into a DRAFT action-items document (decisions, owned and dated action items with verbatim source quotes, open questions), a task list ready for the user to enter into their task tracker, and one DRAFT follow-up email per action owner, all returned in the chat for the user to store, create or send. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/transcript-to-actions.zip) |

### Operations (2)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Request intake triage](skills/operations/request-intake-triage/SKILL.md) | Turns plain-language requests (emails, chat messages, form submissions, meeting asks, voicemail or call notes) into one intake record per request (what is asked, who asks and for whom, urgency as evidenced, category, suggested owner, missing information with draft clarifying questions) and a triage table sorted for the operations lead to act on. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/request-intake-triage.zip) |
| [SOP drafter](skills/operations/sop-drafter/SKILL.md) | Turns process notes, a walkthrough or interview transcript, a transcript of a meeting recording or a stale existing procedure into a draft standard operating procedure. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/sop-drafter.zip) |

### Procurement (5)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Contract renewal radar](skills/procurement/contract-renewal-radar/SKILL.md) | Reads a contract list (spreadsheet, CSV or pasted table) and returns a DRAFT renewal radar. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/contract-renewal-radar.zip) |
| [Purchase order anomaly review](skills/procurement/purchase-order-anomaly-review/SKILL.md) | Reads a purchase order extract (spreadsheet, CSV or pasted table) and returns a DRAFT question sheet for the buyer. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/purchase-order-anomaly-review.zip) |
| [RFP comparison pack](skills/procurement/rfp-comparison-pack/SKILL.md) | Reads two or more supplier, bid or tender responses against a requirements list and returns a DRAFT comparison pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/rfp-comparison-pack.zip) |
| [RFP requirements pack](skills/procurement/rfp-requirements-pack/SKILL.md) | Turns a business need and its constraints into a DRAFT RFP requirements pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/rfp-requirements-pack.zip) |
| [Supplier evaluation matrix](skills/procurement/supplier-evaluation-matrix/SKILL.md) | Builds a DRAFT weighted supplier evaluation matrix from supplier responses and the panel's agreed criteria, weights and scale. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/supplier-evaluation-matrix.zip) |

### Product management (3)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Product requirements draft](skills/product-management/product-requirements-draft/SKILL.md) | Produces a DRAFT product requirements document from the discovery notes, interview summaries, support themes, analytics notes and stakeholder messages the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/product-requirements-draft.zip) |
| [Release notes writer](skills/product-management/release-notes-writer/SKILL.md) | Turns a list of merged changes, closed work items or commit messages the user provides into DRAFT release notes under the version heading and date the user supplies, grouped as features, fixes and other, in the organisation's tone from the style guide or prior notes given, with every entry traced to its source item, breaking changes and required actions flagged first, and internal-only items held back for the release owner to confirm. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/release-notes-writer.zip) |
| [User personas builder](skills/product-management/user-personas-builder/SKILL.md) | Builds DRAFT user personas from the research notes, interview summaries, survey free text and support themes the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/user-personas-builder.zip) |

### Project management (6)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Lessons learned synthesis](skills/project-management/lessons-learned-synthesis/SKILL.md) | Synthesises retrospective notes, closing reports and post-implementation reviews into a DRAFT lessons-learned document. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/lessons-learned-synthesis.zip) |
| [Project status tracker](skills/project-management/project-status-tracker/SKILL.md) | Maintains four living project files (overview and progress log, decision log, RAID log, links) from the mail, channel posts, documents and meeting notes the user attaches or the agent can reach, returns each touched file complete in the chat for the user to save, and builds a weekly DRAFT status report from those files. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/project-status-tracker.zip) |
| [RAID log review](skills/project-management/raid-log-review/SKILL.md) | Reviews a RAID log (risks, assumptions, issues, dependencies) line by line and returns a DRAFT review pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/raid-log-review.zip) |
| [Schedule slip explainer](skills/project-management/schedule-slip-explainer/SKILL.md) | Turns a schedule extract (milestone list or planning tool export) and the period's status notes into a DRAFT plain-language slip explanation. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/schedule-slip-explainer.zip) |
| [Sprint review summary](skills/project-management/sprint-review-summary/SKILL.md) | Summarises one sprint from the board export, sprint report and review or stand-up notes the user provides into a one-page DRAFT sprint review summary. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/sprint-review-summary.zip) |
| [Stakeholder map builder](skills/project-management/stakeholder-map-builder/SKILL.md) | Builds a DRAFT stakeholder map for one project from the charter, organisation chart, RACI, governance terms, steering minutes, meeting notes and messages the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/stakeholder-map-builder.zip) |

### Quality and audit (3)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Audit prep pack](skills/quality-audit/audit-prep-pack/SKILL.md) | Prepares a DRAFT internal audit pack from the audit plan. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/audit-prep-pack.zip) |
| [Corrective action tracker](skills/quality-audit/corrective-action-tracker/SKILL.md) | Turns corrective and preventive actions from NCRs, audit reports, action forms, minutes or a tracker into one DRAFT tracker. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/corrective-action-tracker.zip) |
| [Nonconformance report drafter](skills/quality-audit/nonconformance-report-drafter/SKILL.md) | Drafts a nonconformance report from inspection notes, test results and the governing specification or procedure. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/nonconformance-report-drafter.zip) |

### Reporting and analysis (3)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [KPI weekly report writer](skills/reporting-analysis/kpi-weekly-report-writer/SKILL.md) | Writes a DRAFT weekly KPI report from the figures the user pastes or attaches (this week, last week, optionally target and earlier weeks). |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/kpi-weekly-report-writer.zip) |
| [News Monitor Digest](skills/reporting-analysis/news-monitor-digest/SKILL.md) | Sweeps a named list of news sources and blogs for items relevant to the user's role and returns a dated digest of 5 to 8 items, each with a one-line so-what, a source URL and a publication date, as a Markdown document or a ready-to-paste email. | web search; built to repeat | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/news-monitor-digest.zip) |
| [Report Attachment Analyser](skills/reporting-analysis/report-attachment-analyzer/SKILL.md) | Prepares the trend update for a recurring emailed report. | email; built to repeat | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/report-attachment-analyzer.zip) |

### Risk, ethics and compliance (3)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Controls gap pack](skills/risk-ethics-compliance/controls-gap-pack/SKILL.md) | Produces a draft controls and gap pack from a requirement, regulation, standard or policy and the organisation's control descriptions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/controls-gap-pack.zip) |
| [ESG report question pack](skills/risk-ethics-compliance/esg-report-question-pack/SKILL.md) | Turns sustainability or ESG reports the user provides into a DRAFT question pack for reviewers. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/esg-report-question-pack.zip) |
| [Green claims review](skills/risk-ethics-compliance/green-claims-review/SKILL.md) | Reviews marketing, packaging, web or sustainability text against the environmental-claim rules the user supplies (house policy, regulator guidance extract, industry code) and returns a DRAFT claims review. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/green-claims-review.zip) |

### Sales and business development (7)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Account plan builder](skills/sales-bd/account-plan-builder/SKILL.md) | Drafts an account plan from the CRM notes, emails, meeting notes and contracts the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/account-plan-builder.zip) |
| [Deal risk review](skills/sales-bd/deal-risk-review/SKILL.md) | Reviews one deal's notes and timeline (CRM opportunity record, activity log, emails, meeting notes, forecast entries) for risk signals such as a single contact thread, no identified budget owner, slipped or missing dates, silence after a proposal, an undefined decision process or a competitor named late, and returns a DRAFT risk register. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/deal-risk-review.zip) |
| [Discovery call prep](skills/sales-bd/discovery-call-prep/SKILL.md) | Prepares a discovery call brief from what the user has on a prospect (CRM record, inbound form, emails, notes, public material the user supplies). |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/discovery-call-prep.zip) |
| [Estimate to SOW](skills/sales-bd/estimate-to-sow/SKILL.md) | Converts a priced estimate spreadsheet into a DRAFT statement of work populated from the user's own SOW template, after checking that line items, hours, rates, subtotals and the grand total add up. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/estimate-to-sow.zip) |
| [Lead qualification scorer](skills/sales-bd/lead-qualification-scorer/SKILL.md) | Scores inbound leads against the qualification rubric the user supplies (criteria, scale, weights, thresholds and disqualifiers as given). |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/lead-qualification-scorer.zip) |
| [Proposal skeleton](skills/sales-bd/proposal-skeleton/SKILL.md) | Builds a DRAFT proposal skeleton from a discovery summary (call notes, discovery brief, CRM record, emails) and the organisation's own proposal template. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/proposal-skeleton.zip) |
| [RFP response drafter](skills/sales-bd/rfp-response-drafter/SKILL.md) | Drafts answers to the questions in a received RFP, RFQ or tender from the organisation's past responses, answer library, case studies, policies and other documents provided. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/rfp-response-drafter.zip) |

### Security, governance and risk (6)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Control evidence request pack](skills/security-grc/control-evidence-request-pack/SKILL.md) | Turns a control list and an audit scope into draft evidence requests grouped by control owner, each with the control as stated, the audit period, evidence examples (commonly requested) and a proposed due date derived from the fieldwork dates. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/control-evidence-request-pack.zip) |
| [Data incident impact brief](skills/security-grc/data-incident-impact-brief/SKILL.md) | Prepares a DRAFT data incident impact brief from the incident notes and data inventory the user provides. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/data-incident-impact-brief.zip) |
| [Policy gap review](skills/security-grc/policy-gap-review/SKILL.md) | Compares one policy against one requirement set (standard, regulation, contract schedule or customer requirement) clause by clause and returns a draft gap review. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/policy-gap-review.zip) |
| [Risk register update](skills/security-grc/risk-register-update/SKILL.md) | Reads a risk register together with meeting notes and incident reports and returns a draft update pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/risk-register-update.zip) |
| [Vendor risk screening brief](skills/security-grc/vendor-risk-screening-brief/SKILL.md) | Prepares a DRAFT vendor risk screening brief from the material the user provides on one vendor (questionnaire answers, certificates, assurance reports, policies, contract extracts). |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/vendor-risk-screening-brief.zip) |
| [Vendor security questionnaire prefill](skills/security-grc/vendor-security-questionnaire-prefill/SKILL.md) | Pre-fills a customer's or prospect's security or third-party risk questionnaire from the organisation's own answer sources (prior questionnaires, answer library, policies), returning one row per question with a draft answer marked Reused, Adapted, Missing or Routed, its source, date, scope match and owner, plus the Missing list by owner. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/vendor-security-questionnaire-prefill.zip) |

### Trade compliance (1)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Export review pack](skills/trade-compliance/export-review-pack/SKILL.md) | Reads one export transaction, order or shipment description and returns a DRAFT export review pack. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/export-review-pack.zip) |

### Working with agents and skills (5)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Agent evaluation plan](skills/meta-skills/agent-evaluation-plan/SKILL.md) | Designs a pre-launch evaluation plan for an agent from its instructions text, skills, capabilities, knowledge sources and sample requests. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/agent-evaluation-plan.zip) |
| [Agent instructions drafter](skills/meta-skills/agent-instructions-drafter/SKILL.md) | Drafts the instructions field of an agent that orchestrates a set of custom skills, under a character cap (default 8,000), from the skills' names and descriptions. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/agent-instructions-drafter.zip) |
| [Agent instructions red team](skills/meta-skills/agent-instructions-red-team/SKILL.md) | Reviews the instructions text and skills of an agent, with its stated capabilities, knowledge sources and audience, for prompt-injection exposure, data-leakage paths, over-broad permissions and missing refusals, and returns an attack-surface map, a findings table with severity, quoted evidence and attack path, one pasteable fix per finding, a probe pack the owner can run and a refusal-coverage table. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/agent-instructions-red-team.zip) |
| [No-delete guardrail](skills/meta-skills/no-delete-guardrail/SKILL.md) | Applies a change-safety review to any requested file, mail or calendar change. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/no-delete-guardrail.zip) |
| [Skills backup keeper](skills/meta-skills/skills-backup-keeper/SKILL.md) | Prepares the contents of a dated backup of a custom skills folder and drafts a session journal entry, both for the user to save, so work can be resumed after a crash, a context loss or a skills wipe. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/skills-backup-keeper.zip) |

### Writing and communication (5)

| Skill | What it does | Can also read | Download |
|---|---|---|---|
| [Branded deck builder](skills/writing-communication/branded-deck-builder/SKILL.md) | Builds a slide-by-slide presentation draft on the user's own slide template and checks every slide against written brand rules (colours with hex codes, fonts, logo placement, slide archetypes, tone, banned visuals), returning the approved outline, the DRAFT deck content and a compliance report as Markdown. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/branded-deck-builder.zip) |
| [Claims evidence map](skills/writing-communication/claims-evidence-map/SKILL.md) | Builds an evidence map for one document, section or contested claim. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/claims-evidence-map.zip) |
| [Document accessibility check](skills/writing-communication/document-accessibility-check/SKILL.md) | Reviews the text and structure of a document, slide deck or web page against the accessibility rules the user supplies, or a default set covering heading structure, image alternative text, colour used as the only cue, link text, reading order, tables and language, and returns numbered findings with location, rule, severity and a ready-to-apply fix for the author, plus proposed alt text and a list of checks that need a tool or a person. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/document-accessibility-check.zip) |
| [Weekly status update writer](skills/writing-communication/weekly-status-update-writer/SKILL.md) | Drafts one weekly status update or team status email (done, in progress, blocked, next, asks) from the notes, task lists, tracker exports and messages the user attaches, pastes or makes reachable, every bullet traced to a source and every gap marked UNKNOWN, returned in the chat as Markdown for the user to review and send. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/weekly-status-update-writer.zip) |
| [Write like me](skills/writing-communication/write-like-me/SKILL.md) | Builds a personal voice profile from roughly 90 days of the user's own sent messages and meeting speech, then drafts emails and documents that match how the user actually writes, returning the profile and every draft as Markdown for the user to keep, paste or send themselves. |  | [Download](https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/write-like-me.zip) |
<!-- skill-directory:end -->

## Questions

**Do I need to install a program, or to write code?** No. A skill is a zip file that you upload in AWS Quick.

**Is it free?** The skills are free. You may use them, change them and share them. If you share one, say that it comes from Kesslernity and keep the same licence, CC BY-SA 4.0. AWS Quick is a separate product, with its own price.

**I am not sure the skill was used. What now?** When these skills were tried, AWS Quick did not show which skill it had used. The best sign is the answer itself. Meeting minutes writer, for example, may first ask you for what is missing, such as the date. It then gives one document whose title starts with "DRAFT minutes". This is a sign, not a proof. If the answer does not look like the skill's work, ask again and name the skill in your message, for example "Use the Meeting minutes writer skill on these notes". Check also that the skill shows no Draft or Unpublished changes label on the Skills tab: if it does, open the skill and choose **Publish**. More things to try are in [docs/INSTALL.md](docs/INSTALL.md), which is a technical page.

**Can I change a skill?** Yes. AWS's guide says that you can edit a skill before you save it, and that you can edit a skill you own later. After a change, choose **Publish**: the guide says that a change does not affect how the skill runs until you publish. If you share a changed version, say that it comes from Kesslernity and keep the same licence.

**Can I remove a skill?** Yes. AWS's guide says that you can delete a skill you own, and a skill you add from a file is yours. Open the skill on the Skills tab to find the choice. This step has not been tried here.

**Does AWS make these?** No. One independent author makes them, and AWS is not involved. AWS has its own list of skills, the [official catalog](https://github.com/Amazon-Quick/Amazon-Quick-official-catalog). Some subjects are in both lists: [docs/OVERLAP.md](docs/OVERLAP.md) sets them side by side.

**I found a mistake.** Tell me. On GitHub this is called opening an issue, and it needs a free GitHub account. [Open an issue](https://github.com/kesslernity/awesome-aws-quick-skills/issues) and give the name of the skill, what you asked and what came back. Do not paste a confidential document.

## How this collection is built

For administrators and contributors. You do not need this section to use a skill.

The skills are not written by hand here. A script, `tools/generate.py`, builds them from the same author's [Microsoft 365 Copilot collection](https://github.com/kesslernity/awesome-copilot-agent-skills?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=source_copilot), so a correction made there reaches this repository on the next run. Source commit: <!-- source-commit:start -->710116ebc890<!-- source-commit:end -->. <!-- n-excluded:start -->1<!-- n-excluded:end --> source skill is left out.

- What was checked, what was not, and what the two runs in AWS Quick showed: [docs/TESTING.md](docs/TESTING.md).
- Where each format rule comes from, and where AWS's own pages disagree: [docs/FORMAT.md](docs/FORMAT.md).
- The safety screen and its record: [docs/SAFETY.md](docs/SAFETY.md).
- How the collection compares with AWS's official catalog: [docs/OVERLAP.md](docs/OVERLAP.md). <!-- n-official-collisions:start -->3<!-- n-official-collisions:end --> skill names here are also names in that catalog: <!-- official-collisions:start -->`architecture-decision-record`, `content-calendar-planner`, `performance-review-drafter`<!-- official-collisions:end -->.
- The largest skill here is <!-- largest-skill:start -->`project-dashboard-builder`, 23 KB<!-- largest-skill:end -->. AWS Quick takes a skill of up to 6 MB.
- How to change a skill or the generator, and the checks to run first: [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[CC BY-SA 4.0](LICENSE). Use, adapt and share, with attribution, under the same licence. These are demonstration and educational material: test every skill in your own environment and keep a person between its output and any decision.

The same licence covers each archive under `dist/skills/` and each `SKILL.md` on its own. To credit: Kesslernity, awesome-aws-quick-skills, with a link to this repository.

The sentences quoted from AWS's catalog in [`docs/OVERLAP.md`](docs/OVERLAP.md) are AWS's text, published by AWS under MIT No Attribution. This licence does not cover them.

## Sibling repositories

The same skills for other assistants: [Microsoft 365 Copilot agents](https://github.com/kesslernity/awesome-copilot-agent-skills?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=sibling_copilot) and [Mistral Vibe](https://github.com/kesslernity/awesome-mistral-vibe-skills?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=sibling_mistral).

Built by [Kesslernity](https://www.kesslernity.com/?utm_source=github&utm_medium=readme&utm_campaign=aws_quick_skills_repo&utm_content=built_by).
