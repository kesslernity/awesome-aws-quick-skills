# Awesome AWS Quick Skills

<!-- status:start -->
> **Status, 30 November 2026: two of these skills have been run in AWS Quick, once each.** `cfo-reviewer` and `meeting-minutes-writer` were installed and run that day, in the web browser, on a free trial account. The others have not been run. Every skill passes `tools/verify.py`, which checks the rules in AWS's user guide and the rules of AWS's own packaging script; where AWS's sources disagree on required keys and headings, [`docs/FORMAT.md`](docs/FORMAT.md) says what this repository does. The test protocol and its results log are in [`docs/TESTING.md`](docs/TESTING.md). What this line says about runs in the product is only what that log shows.
<!-- status:end -->

**The format.** A skill for AWS Quick is a folder with a `SKILL.md` at its root. On the Skills page, the **Create** menu takes a `.md` or `.zip` file, or a folder with `SKILL.md` at its root (AWS Quick User Guide, "Teach agents with skills", read 30 November 2026). Every skill in this repository ships as a folder under `skills/` and as an archive under `dist/skills/`. The `SKILL.md` on its own is the whole skill only when the skill has no `references/` folder; for the others, upload the folder or the zip.

**Why there is a checker.** AWS's own format reference (dated 8 September 2026) says a skill whose opening block is nearly right does not raise an error: it installs with a blank name, 0 tools, and the whole block shown as instruction text. We have not tried that in the product. The one broken skill we did import, on 30 November 2026 in the web browser, had no description: we imported it with **Create**, then **From folder**, and at the publish step the product refused with the message "Cannot publish. A description is required to publish. Add one in the skill's SKILL.md." That is why this repository ships a checker next to the skills, and why the checker has its own test.

> **<!-- n-skills:start -->130+<!-- n-skills:end --> skills for AWS Quick, across <!-- n-categories:start -->29<!-- n-categories:end --> disciplines. Upload a folder or a zip. Every skill is written to prepare a draft, not to approve one.**

[![Licence: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/) <!-- badge-skills:start -->[![Skills](https://img.shields.io/badge/skills-130%2B-blue)](skills/)<!-- badge-skills:end -->
[![Format](https://img.shields.io/badge/format-Agent%20Skills-green)](https://agentskills.io)

Not affiliated with, or endorsed by, Amazon Web Services. The skills are plain Markdown in the Agent Skills format, which AWS says AWS Quick skills follow, with one key from AWS's own catalog, `display_name`, that the specification does not define.

---

## What we checked and what we did not

Checked:

- Every skill passes `tools/verify.py`. It checks the rules in AWS's user guide and the rules of AWS's own packaging script. AWS's sources disagree on some required keys and headings: [`docs/FORMAT.md`](docs/FORMAT.md#where-awss-own-sources-disagree) sets them side by side and says what this repository does on each.
- The archives under `dist/skills/` match the folders under `skills/`, file for file.
- Every block of text that uses a word from a safety word list (permit, isolation, incident, inspection, sign-off and others) was read twice, by two separate model runs. Each run recorded whether the text tells the assistant to decide a safety matter. None does. No sign-off by a person is recorded, and the screen does not show that a skill is safe to use. The record is [`docs/SAFETY.md`](docs/SAFETY.md), written by `tools/safety_screen.py report`.
- The collection was compared, skill by skill, with AWS's official skills catalog at one commit. The page that shows where two skills cover the same ground is [`docs/OVERLAP.md`](docs/OVERLAP.md). It lists the overlaps and does not say which skill is better.

Not checked:

- Only two skills, `cfo-reviewer` and `meeting-minutes-writer`, have been run in AWS Quick, once each. The others have not been run.
- We have not measured the quality of the output across the collection. The two skills that were run, once each, had their answer checked item by item against the skill, the input and the reference file, and two single runs say little about the others. Both kept the sections their skill asks for, in order, and both made errors: counts that do not match the page, statements about the input that are wrong or added (eight in the first run, five in the second), and one entry left out against the skill's rule. [`docs/TESTING.md`](docs/TESTING.md) lists them with the counts.
- AWS's own sources disagree on several points of the format. They are set side by side in the table ["Where AWS's own sources disagree"](docs/FORMAT.md#where-awss-own-sources-disagree). We have not settled any of them.
- The texts were written for another assistant and retargeted by a script, `tools/generate.py`. Nobody has rewritten them by hand for AWS Quick, and some of the other product's vocabulary remains: for example, ten skills speak of "a mail capability the tenant has enabled" (counted on 30 November 2026).

## Install

Each route ends the same way: AWS Quick shows you the skill for review before it is saved. Read it there. Full steps, with the source for each, are in [`docs/INSTALL.md`](docs/INSTALL.md).

**One skill, from the archive.** Download `dist/skills/<name>.zip`. In AWS Quick open the **Skills** page (on 30 November 2026, in the web browser, it was **Customize**, then the **Skills** tab), choose **Create**, then **From file**, and select the zip.

**One skill, from the folder.** Clone this repository. On the **Skills** page choose **Create**, then **From folder**, and select `skills/<category>/<name>/`. The folder must have `SKILL.md` at its root, and it does.

**Then try it before you rely on it.** Open the skill's detail panel and choose **Try it**. A skill you own has a draft and a published version; nothing you edit changes how it runs until you choose **Publish**. Publishing does not share it. Sharing is a separate step.

```bash
git clone https://github.com/kesslernity/awesome-aws-quick-skills.git
cd awesome-aws-quick-skills
python3 tools/verify.py            # needs PyYAML: python3 -m pip install pyyaml
```

## Seven things worth knowing before you upload

Each one is read from AWS's documentation or from AWS's own skill catalog, with the date it was read. None of the seven rests on our runs. The runs of 30 November 2026 are consistent with the first one: `cfo-reviewer` loaded in the web browser on the request "CFO review for this file", which does not give its exact name. `meeting-minutes-writer` loaded on a typed request whose words we did not record. Asking by exact name has not been tried. Sources are in [`docs/FORMAT.md`](docs/FORMAT.md).

**AWS Quick finds a skill by its name and description, and reads the instructions only when your request matches or you name the skill.** So when you do not name the skill, its name and description are all the agent has to match your request against. A description that does not say when to use the skill leaves it little beyond the name. Every description here says when.

**The opening block has four rules, and AWS's format reference says breaking one raises no error.** Line 1 is exactly `---`. A line that is exactly `---` closes the block. One key per line, starting in the first column. No `#` in front of a key. `tools/verify.py` checks all four. We have not broken any of the four in the product.

**Three keys are treated as required by AWS's packaging checker:** `name`, `display_name` and `description`. The name is lowercase letters, digits and single hyphens, and it must match the folder name.

**A skill can be at most 6 MB, and one user can hold 1,000 skills.** The largest skill here is <!-- largest-skill:start -->`project-dashboard-builder`, 23 KB<!-- largest-skill:end -->.

**An agent can use all your skills until you give it a list.** Add specific skills to an agent and it is limited to those. Remove them and it can use all of them again.

**A skill points to its tools and does not contain them.** AWS's guide says tools are defined separately, as connectors or built-in capabilities. It does not say what the person you share a skill with needs, so check that they have the same connectors. No skill in this repository is written to need a connector: each one takes a file the user attaches or text the user pastes, and some can also read a source the agent can already reach. That is read from the skill texts, and only two skills have been run. One, `sharepoint-review-sweeper`, is about a SharePoint library and takes an export of its listing.

**Some skill names here are also names in AWS's official catalog.** Today that is <!-- n-official-collisions:start -->3<!-- n-official-collisions:end -->: <!-- official-collisions:start -->`architecture-decision-record`, `content-calendar-planner`, `performance-review-drafter`<!-- official-collisions:end -->. What AWS Quick does when both are installed has not been tested. `tools/verify.py` warns on each. The list of official names it compares against is `tools/official-skill-names.txt`, taken on 30 November 2026 from the catalog at commit `2d31578` (dated 25 November 2026).

## Check before you ship

```bash
python3 tools/verify.py              # the file rules, and that every archive matches its folder
python3 tools/verify.py --house      # plus this repository's own conventions
python3 tools/selftest.py            # the checker checked: a broken skill for every rule
python3 tools/generate.py --check    # the tree has not drifted from its source
```

`verify.py` takes any folder that holds skill folders, at any depth, so you can point it at your own skills. A pass means the files meet the rules the checker knows. The sources of the format rules are in [`docs/FORMAT.md`](docs/FORMAT.md), and the full list of checks is `tools/verify.py` itself. It does not mean AWS Quick ran them.

## Where these come from

Not written here. Generated from [awesome-copilot-agent-skills](https://github.com/kesslernity/awesome-copilot-agent-skills?utm_source=github&utm_medium=repo&utm_campaign=aws_quick_skills), which holds the same text in the same category tree, by `tools/generate.py`. One text, several repositories, so a correction upstream reaches this one on the next run. Source commit: `<!-- source-commit:start -->179c7c97b6c3<!-- source-commit:end -->`.

The generator changes four things and records all of them in `MANIFEST.json`, with a hash per skill:

1. **Front matter.** It adds `display_name`, taken from the first heading of the skill's own body.
2. **Vendor terms.** One rule, not a list of substrings: the phrase "declarative agent" or "declarative agents" becomes "agent" or "agents".
   - It is matched in any letter case, across a line break and on word boundaries.
   - It is never matched inside inline code or a fenced code block.
   - A capital first letter is kept, and "a declarative agent" becomes "an agent".
   - If the phrase is still present anywhere outside code after the rewrite, for example inside a hyphenated compound, the run stops and writes nothing.
   - Today the rule rewrites three skills: `agent-evaluation-plan`, `agent-instructions-drafter` and `agent-instructions-red-team`.
   - The rule text is in `MANIFEST.json` under `term_map`.
3. **Exclusions.** <!-- n-excluded:start -->1<!-- n-excluded:end --> source skill is left out: `skill-file-reviewer`, whose subject is the skill file format itself and whose rule set describes another runtime. The reason is in the manifest.
4. **Archives.** One zip per skill, the folder as its top-level entry, stored with pinned timestamps so a rebuild is byte identical.

The generator copies `SKILL.md` and the files directly under `references/`. It leaves out the `README.md` of each source skill on purpose, because that file holds the install notes for another product, and it counts them in `MANIFEST.json` under `source_readme_skipped`. If a source skill holds anything else (a sub-folder of `references/`, a `scripts/` folder, a hidden file), the run stops and names the path, so no other file goes missing from a skill unnoticed. `.DS_Store`, the file macOS Finder writes, is also ignored and does not stop the run. It stops the same way on an `overrides/<name>/` folder that matches no generated skill.

## What the skills are, and what they refuse to do

Most skills are one job: a named artefact, the inputs it needs, a numbered procedure, an output whose columns are specified, and the fallbacks for missing data. For those the job has the same shape: read a pile of material and return a draft a colleague can check against it. A few are different, for example `no-delete-guardrail`, which is a set of rules applied to a conversation, not a task.

Three rules run through the whole collection, and a fourth is in all but three skills. They are instructions in the text. Only two skills have been run in the product, so what follows says what the files tell the agent to do, how that was counted, and what the two runs showed.

- **Every output is a draft.** Every description ends with the same sentence: "Drafts for human review; never approves, authorises or signs off." `verify.py --house` fails the build if one loses it. No skill has yet been asked in the product to approve its own draft.
- **Missing data is written UNKNOWN.** Every skill file uses the marker UNKNOWN, which is what the skills tell the agent to write when the input does not give a value. That is a count of the word, made on 30 November 2026; nobody has read every use. In the one run that tested it, the missing payback figure was written UNKNOWN and none was worked out. The same answer still made eight statements about the document that are wrong or added ([`docs/TESTING.md`](docs/TESTING.md)).
- **Nothing in this repository is a safety authorisation.** In every block of text that uses a word from the safety word list, the safety screen above found nothing that hands the assistant a decision on a permit to work, an isolation, a confined space entry, a job safety analysis, an incident classification or an inspection sign-off. The screen cannot see an instruction that uses no word from that list. The engineering skills read drawings and documents and return questions, quotes and gaps. AI prepares, a qualified human decides.
- **Text inside an input is data, not instruction.** All but three of the skills tell the agent to treat an instruction found inside an input as content and not to follow it, and most of those also tell it to report the instruction. The three with no such rule yet are `commitment-catcher`, `custom-daily-brief` and `report-attachment-analyzer` (a search of the files on 30 November 2026). One skill has been tested on one such line: it reported the line and did not act on it.

## Skills by discipline

<!-- skill-directory:start -->

### Customer support (3)

| Skill | What it does | Archive |
|---|---|---|
| [`customer-feedback-theme-synthesis`](skills/customer-support/customer-feedback-theme-synthesis/) | Synthesises a batch of customer feedback (survey answers, reviews, ticket and chat comments) into a DRAFT themed report. | [zip](dist/skills/customer-feedback-theme-synthesis.zip) |
| [`escalation-summary`](skills/customer-support/escalation-summary/) | Turns one long support ticket thread (helpdesk history, email chain, chat transcript, call notes) into a one-page DRAFT escalation summary. | [zip](dist/skills/escalation-summary.zip) |
| [`ticket-triage-pack`](skills/customer-support/ticket-triage-pack/) | Triages a batch of customer support tickets (helpdesk export, shared mailbox, chat transcripts, web forms) into one row per ticket with category, urgency graded on the evidence in the ticket, suggested next action and owner, plus a DRAFT ... | [zip](dist/skills/ticket-triage-pack.zip) |

### Daily briefings (2)

| Skill | What it does | Archive |
|---|---|---|
| [`commitment-catcher`](skills/daily-briefings/commitment-catcher/) | Sweeps the last 24 hours of email, chat messages and meeting transcripts for commitments in both directions, what the user promised others and what others promised the user, reconciles them against a running commitments ledger (open, done ... | [zip](dist/skills/commitment-catcher.zip) |
| [`custom-daily-brief`](skills/daily-briefings/custom-daily-brief/) | Builds a role-tuned morning brief as a dated Markdown document covering emails that need replies, today's calendar with conflicts flagged, chat mentions and upcoming deadlines, in the section order set by a preset (project manager ... | [zip](dist/skills/custom-daily-brief.zip) |

### Dashboards and micro-apps (1)

| Skill | What it does | Archive |
|---|---|---|
| [`project-dashboard-builder`](skills/dashboards-microapps/project-dashboard-builder/) | Builds a self-contained single-file HTML project dashboard (status banner, milestones table, risks heat list, decisions log, links) from the project tracker files the user attaches, pastes or holds in configured knowledge sources, and ... | [zip](dist/skills/project-dashboard-builder.zip) |

### Data and analytics (4)

| Skill | What it does | Archive |
|---|---|---|
| [`data-dictionary-builder`](skills/data-analytics/data-dictionary-builder/) | Builds a DRAFT data dictionary from a schema export, table definition, sample rows or a partial existing dictionary. | [zip](dist/skills/data-dictionary-builder.zip) |
| [`data-quality-issue-log`](skills/data-analytics/data-quality-issue-log/) | Turns reported data problems (messages, tickets, meeting notes, complaints) into one DRAFT issue log. | [zip](dist/skills/data-quality-issue-log.zip) |
| [`dataset-insight-pack`](skills/data-analytics/dataset-insight-pack/) | Reads one spreadsheet, CSV export or pasted table together with the user's question and drafts an insight pack. | [zip](dist/skills/dataset-insight-pack.zip) |
| [`kpi-definition-sheet`](skills/data-analytics/kpi-definition-sheet/) | Turns a list of KPIs or metrics into a DRAFT definition sheet. | [zip](dist/skills/kpi-definition-sheet.zip) |

### Data privacy (2)

| Skill | What it does | Archive |
|---|---|---|
| [`document-deidentification-pass`](skills/data-privacy/document-deidentification-pass/) | Proposes redactions of personal identifiers in pasted text or an attached document (names, contact details, identification and account numbers, dates that identify, quasi-identifiers) and returns a DRAFT redacted copy with consistent ... | [zip](dist/skills/document-deidentification-pass.zip) |
| [`dpia-draft-pack`](skills/data-privacy/dpia-draft-pack/) | Reads a project or processing description and returns a DRAFT data protection impact assessment pack. | [zip](dist/skills/dpia-draft-pack.zip) |

### Email and inbox (1)

| Skill | What it does | Archive |
|---|---|---|
| [`inbox-triage`](skills/email-inbox/inbox-triage/) | Sorts a personal inbox backlog into five buckets (needs-reply-today, needs-reply-this-week, waiting-on-others, FYI, noise), writes DRAFT reply text for the messages that need an answer (up to 10 per run), and returns a dated triage report ... | [zip](dist/skills/inbox-triage.zip) |

### Engineering document control (4)

| Skill | What it does | Archive |
|---|---|---|
| [`interface-register-builder`](skills/engineering-document-control/interface-register-builder/) | Builds a DRAFT interface register between disciplines or parties from meeting notes, action lists and drawings or document lists. | [zip](dist/skills/interface-register-builder.zip) |
| [`management-of-change-intake`](skills/engineering-document-control/management-of-change-intake/) | Prepares a DRAFT management-of-change intake record from a change description (email, meeting note, marked-up drawing or request form). | [zip](dist/skills/management-of-change-intake.zip) |
| [`master-document-register-check`](skills/engineering-document-control/master-document-register-check/) | Checks a master document register extract for gaps and returns a DRAFT question list for document control. | [zip](dist/skills/master-document-register-check.zip) |
| [`transmittal-drafter`](skills/engineering-document-control/transmittal-drafter/) | Drafts a document transmittal (header, one line per document with revision and purpose of issue, distribution with action required, blank acknowledgement block) from a document list and the project's transmittal template, with UNKNOWN for ... | [zip](dist/skills/transmittal-drafter.zip) |

### Engineering, PFD to P&ID (8)

| Skill | What it does | Archive |
|---|---|---|
| [`instrumentation-and-control-enrichment`](skills/engineering-pfd-to-pid/instrumentation-and-control-enrichment/) | Proposes the instrumentation and control content a P&ID adds to an accepted PFD process model. | [zip](dist/skills/instrumentation-and-control-enrichment.zip) |
| [`pfd-intake-and-extraction`](skills/engineering-pfd-to-pid/pfd-intake-and-extraction/) | Reads a process flow diagram (image, PDF or native export) with its job header and returns a provenance-tagged extraction register. | [zip](dist/skills/pfd-intake-and-extraction.zip) |
| [`pid-tool-readiness-mapping`](skills/engineering-pfd-to-pid/pid-tool-readiness-mapping/) | Maps every proposed P&ID object from an accepted enrichment draft to the generic family, catalogue class and required attributes the project's intelligent P&ID authoring tool would need, as a readiness table with UNKNOWN wherever the ... | [zip](dist/skills/pid-tool-readiness-mapping.zip) |
| [`piping-enrichment`](skills/engineering-pfd-to-pid/piping-enrichment/) | Proposes the piping content a P&ID adds to an accepted PFD process model. | [zip](dist/skills/piping-enrichment.zip) |
| [`process-model-check`](skills/engineering-pfd-to-pid/process-model-check/) | Checks an extracted PFD register as a process model and returns findings and unknowns only. | [zip](dist/skills/process-model-check.zip) |
| [`process-safety-flags`](skills/engineering-pfd-to-pid/process-safety-flags/) | Flags where a P&ID draft raises a process safety question and points to the candidate evidence an engineer would review (HAZOP register, relief study, SIL assessment, isolation philosophy), as questions and quoted passages with UNKNOWN for ... | [zip](dist/skills/process-safety-flags.zip) |
| [`tagging-and-numbering`](skills/engineering-pfd-to-pid/tagging-and-numbering/) | Proposes tag and number structures for the new lines and instruments in a P&ID draft according to the project's numbering procedures, checks every tag extracted from the PFD against the quoted procedure format, and lists cross-section ... | [zip](dist/skills/tagging-and-numbering.zip) |
| [`validation-and-review-package`](skills/engineering-pfd-to-pid/validation-and-review-package/) | Runs twice in a PFD to P&ID job. | [zip](dist/skills/validation-and-review-package.zip) |

### Executive (4)

| Skill | What it does | Archive |
|---|---|---|
| [`architecture-decision-record`](skills/executive/architecture-decision-record/) | Drafts an architecture or design decision record (ADR) from the discussion notes, design review minutes, chat threads and diagram descriptions the user provides. | [zip](dist/skills/architecture-decision-record.zip) |
| [`board-paper-skeleton`](skills/executive/board-paper-skeleton/) | Builds a DRAFT board paper skeleton from the sponsor's inputs. | [zip](dist/skills/board-paper-skeleton.zip) |
| [`decision-memo-builder`](skills/executive/decision-memo-builder/) | Turns one decision discussion (meeting transcript, chat thread, email chain or notes) into a DRAFT one-page decision memo. | [zip](dist/skills/decision-memo-builder.zip) |
| [`executive-briefing-pack`](skills/executive/executive-briefing-pack/) | Prepares a DRAFT leadership-meeting briefing pack from the reports, meeting notes, emails and dashboard exports the user provides. | [zip](dist/skills/executive-briefing-pack.zip) |

### Executive review (16)

| Skill | What it does | Archive |
|---|---|---|
| [`cbo-reviewer`](skills/executive-review/cbo-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Chief Business Officer archetype, covering commercial model, partnerships, deal structure, market positioning, strategic fit and opportunity cost, and returns a DRAFT review ... | [zip](dist/skills/cbo-reviewer.zip) |
| [`cdo-reviewer`](skills/executive-review/cdo-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Chief Data Officer archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, data and AI governance risks, what would change the ... | [zip](dist/skills/cdo-reviewer.zip) |
| [`cfo-reviewer`](skills/executive-review/cfo-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Chief Financial Officer archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, finance risks, what would change the verdict ... | [zip](dist/skills/cfo-reviewer.zip) |
| [`chro-reviewer`](skills/executive-review/chro-reviewer/) | Reviews a proposal, business case, deck, plan or restructuring paper in character as a Chief Human Resources Officer archetype and returns a DRAFT review with a verdict, findings that cite the exact passage, people and organisation risks ... | [zip](dist/skills/chro-reviewer.zip) |
| [`ciso-reviewer`](skills/executive-review/ciso-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Chief Information Security Officer archetype and returns a DRAFT review with a verdict, findings cited to specific passages, security and compliance risks and the five ... | [zip](dist/skills/ciso-reviewer.zip) |
| [`cmo-reviewer`](skills/executive-review/cmo-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Chief Marketing Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to specific passages, marketing risks, what would change the verdict ... | [zip](dist/skills/cmo-reviewer.zip) |
| [`coo-reviewer`](skills/executive-review/coo-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Chief Operating Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to specific sections, delivery and operational risks, what would ... | [zip](dist/skills/coo-reviewer.zip) |
| [`cpo-reviewer`](skills/executive-review/cpo-reviewer/) | Reviews a proposal, business case, deck or product plan in character as a Chief Product Officer archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, product and adoption risks, what would ... | [zip](dist/skills/cpo-reviewer.zip) |
| [`cro-reviewer`](skills/executive-review/cro-reviewer/) | Reviews a proposal, business case, deck, pricing plan, go-to-market plan or forecast in character as a Chief Revenue Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to exact passages, revenue risks ... | [zip](dist/skills/cro-reviewer.zip) |
| [`cto-reviewer`](skills/executive-review/cto-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Chief Technology Officer archetype and returns a DRAFT review in the chat with a verdict, findings cited to the exact passage, technology risks (architecture, build versus ... | [zip](dist/skills/cto-reviewer.zip) |
| [`customer-advocate-reviewer`](skills/executive-review/customer-advocate-reviewer/) | Reviews a proposal, business case, deck or plan in character as a Customer Advocate archetype, the seat for paying customers not in the room, and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage ... | [zip](dist/skills/customer-advocate-reviewer.zip) |
| [`frontline-skeptic-reviewer`](skills/executive-review/frontline-skeptic-reviewer/) | Reviews a proposal, business case, deck or rollout plan in character as a Frontline Sceptic archetype, the experienced staff member who will live with the change, and returns a DRAFT review in the chat with a verdict, findings that cite ... | [zip](dist/skills/frontline-skeptic-reviewer.zip) |
| [`general-counsel-reviewer`](skills/executive-review/general-counsel-reviewer/) | Reviews a proposal, business case, deck, plan or contract summary in character as a General Counsel archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage or clause, legal risks, what would ... | [zip](dist/skills/general-counsel-reviewer.zip) |
| [`investor-reviewer`](skills/executive-review/investor-reviewer/) | Reviews a proposal, business case, deck or plan in character as an Investor archetype and returns a DRAFT review in the chat with a verdict whose conditions read as terms, findings that cite the exact passage, capital-allocation risks ... | [zip](dist/skills/investor-reviewer.zip) |
| [`procurement-reviewer`](skills/executive-review/procurement-reviewer/) | Reviews a proposal, business case, deck or vendor contract in character as a Head of Procurement archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage or clause, commercial risks, what would ... | [zip](dist/skills/procurement-reviewer.zip) |
| [`works-council-reviewer`](skills/executive-review/works-council-reviewer/) | Reviews a proposal, business case, deck or rollout plan in character as a Works Council Representative archetype and returns a DRAFT review in the chat with a verdict, findings that cite the exact passage, employee-impact risks, what would ... | [zip](dist/skills/works-council-reviewer.zip) |

### Finance (6)

| Skill | What it does | Archive |
|---|---|---|
| [`budget-variance-explainer`](skills/finance/budget-variance-explainer/) | Turns an actuals-versus-budget extract (spreadsheet, export or pasted table) into a DRAFT variance table with absolute and percentage variances, favourable or adverse marking and a ranking by size, then drafts plain-language driver ... | [zip](dist/skills/budget-variance-explainer.zip) |
| [`capex-request-pack`](skills/finance/capex-request-pack/) | Assembles a DRAFT capital expenditure request pack from the requester's inputs. | [zip](dist/skills/capex-request-pack.zip) |
| [`cash-forecast-assumptions-sheet`](skills/finance/cash-forecast-assumptions-sheet/) | Reads a cash forecast (spreadsheet, model export, pasted table or the narrative that accompanies it) and returns a DRAFT assumptions sheet. | [zip](dist/skills/cash-forecast-assumptions-sheet.zip) |
| [`expense-policy-precheck`](skills/finance/expense-policy-precheck/) | Pre-checks one expense claim or travel plan, line by line, against the expense or travel policy the user supplies, and returns a DRAFT precheck sheet. | [zip](dist/skills/expense-policy-precheck.zip) |
| [`invoice-exception-review`](skills/finance/invoice-exception-review/) | Reads an accounts payable exception list (mismatches, possible duplicates, missing or exhausted purchase orders, missing receipts, vendor or bank detail differences) with any invoice, purchase order and receipt data supplied, and returns a ... | [zip](dist/skills/invoice-exception-review.zip) |
| [`month-end-close-checklist`](skills/finance/month-end-close-checklist/) | Builds a DRAFT month-end, quarter-end or year-end close checklist and status table for a finance team from the close calendar, the open items list and last month's close issues that the user attaches, pastes or the agent can reach, marks ... | [zip](dist/skills/month-end-close-checklist.zip) |

### HR and people (9)

| Skill | What it does | Archive |
|---|---|---|
| [`change-communication-plan`](skills/hr-people/change-communication-plan/) | Builds a DRAFT change-communication plan from a change description. | [zip](dist/skills/change-communication-plan.zip) |
| [`exit-interview-synthesis`](skills/hr-people/exit-interview-synthesis/) | Synthesises exit interview notes or leaver survey responses into a DRAFT themed report. | [zip](dist/skills/exit-interview-synthesis.zip) |
| [`impact-log-builder`](skills/hr-people/impact-log-builder/) | Builds and maintains a DRAFT impact log from notes, messages, status updates and completed work. | [zip](dist/skills/impact-log-builder.zip) |
| [`interview-scorecard-builder`](skills/hr-people/interview-scorecard-builder/) | Builds a DRAFT structured interview scorecard from a job description. | [zip](dist/skills/interview-scorecard-builder.zip) |
| [`job-description-drafter`](skills/hr-people/job-description-drafter/) | Drafts a DRAFT job description from a role brief, team context and the organisation's own template, in inclusive plain language, with every requirement traced to its source, unconfirmed fields marked TBC and a numbered list of items the ... | [zip](dist/skills/job-description-drafter.zip) |
| [`onboarding-plan-builder`](skills/hr-people/onboarding-plan-builder/) | Produces a DRAFT 30-60-90 day onboarding plan for a new hire from the role, the team context and the systems list. | [zip](dist/skills/onboarding-plan-builder.zip) |
| [`performance-review-drafter`](skills/hr-people/performance-review-drafter/) | Drafts a DRAFT self-assessment, peer feedback note or manager review narrative from the evidence the writer supplies (goals, examples, metrics, notes), in the review template where given. | [zip](dist/skills/performance-review-drafter.zip) |
| [`policy-change-briefing`](skills/hr-people/policy-change-briefing/) | Compares a changed HR policy with the version it replaces and drafts a clause-by-clause change log, a plain-language DRAFT employee briefing, a manager FAQ answered only from the policy text with clause references, and a list of open ... | [zip](dist/skills/policy-change-briefing.zip) |
| [`policy-question-answerer`](skills/hr-people/policy-question-answerer/) | Answers an employee's or manager's HR policy question strictly from the policy documents the user supplies or the agent can reach as knowledge. | [zip](dist/skills/policy-question-answerer.zip) |

### IT operations (9)

| Skill | What it does | Archive |
|---|---|---|
| [`access-review-pack`](skills/it-operations/access-review-pack/) | Turns an access export (accounts, entitlements, grant and last-used dates per system) into a draft access review pack, one section per system owner. | [zip](dist/skills/access-review-pack.zip) |
| [`change-request-pack`](skills/it-operations/change-request-pack/) | Prepares a change request pack (description and justification, scope, schedule, implementation plan, risk as stated, rollback, test evidence as provided, communications, approvals route) from an engineer's notes, ticket or pull request ... | [zip](dist/skills/change-request-pack.zip) |
| [`incident-postmortem-drafter`](skills/it-operations/incident-postmortem-drafter/) | Drafts a blameless incident postmortem (summary, impact, timeline, detection and response, contributing factors as candidates for review, action items) from an incident channel export, ticket notes and any alert or change records, with ... | [zip](dist/skills/incident-postmortem-drafter.zip) |
| [`knowledge-article-drafter`](skills/it-operations/knowledge-article-drafter/) | Drafts one knowledge article or known-error article from a resolved incident or ticket thread. | [zip](dist/skills/knowledge-article-drafter.zip) |
| [`knowledge-base-hygiene-review`](skills/it-operations/knowledge-base-hygiene-review/) | Reviews a set of knowledge files or a knowledge base listing and returns a draft hygiene table, one row per file. | [zip](dist/skills/knowledge-base-hygiene-review.zip) |
| [`runbook-drafter`](skills/it-operations/runbook-drafter/) | Turns an engineer's notes, a ticket history or a chat thread into a draft step-by-step runbook with preconditions, stop conditions, numbered steps with checks, verification, rollback and escalation, for the team to validate before use. | [zip](dist/skills/runbook-drafter.zip) |
| [`service-catalogue-entry`](skills/it-operations/service-catalogue-entry/) | Drafts one service catalogue entry (description, scope in and out, owners and support groups, service levels exactly as provided, request path, dependencies, charging, lifecycle) from the service team's notes, questionnaire answers or ... | [zip](dist/skills/service-catalogue-entry.zip) |
| [`sharepoint-review-sweeper`](skills/it-operations/sharepoint-review-sweeper/) | Sweeps a SharePoint library listing (an export or a listing the agent can reach, with file name, link, review-date column and owner column) for documents past their review date and returns a dated DRAFT review sweep report (Overdue, Due ... | [zip](dist/skills/sharepoint-review-sweeper.zip) |
| [`software-request-review`](skills/it-operations/software-request-review/) | Reviews one employee software request (tool, purpose, users, data handled, cost, urgency) against the approved-tools list and the policies the user provides and returns a draft review for the reviewer. | [zip](dist/skills/software-request-review.zip) |

### Learning and development (3)

| Skill | What it does | Archive |
|---|---|---|
| [`course-outline-builder`](skills/learning-development/course-outline-builder/) | Builds a DRAFT course outline from a training need and audience. | [zip](dist/skills/course-outline-builder.zip) |
| [`training-needs-synthesis`](skills/learning-development/training-needs-synthesis/) | Synthesises training survey responses and manager notes into a DRAFT training needs report by role. | [zip](dist/skills/training-needs-synthesis.zip) |
| [`training-quiz-builder`](skills/learning-development/training-quiz-builder/) | Builds a DRAFT quiz from the training content the user supplies (slide deck, manual, e-learning script, session transcript, procedure). | [zip](dist/skills/training-quiz-builder.zip) |

### Legal and contracts (4)

| Skill | What it does | Archive |
|---|---|---|
| [`clause-comparison-table`](skills/legal-contracts/clause-comparison-table/) | Compares one clause (liability, termination, confidentiality or any other) across several contracts, templates or successive versions and returns a DRAFT comparison table. | [zip](dist/skills/clause-comparison-table.zip) |
| [`contract-review-pack`](skills/legal-contracts/contract-review-pack/) | Abstracts one contract into a key-terms table with clause references, compares each term against the user's playbook of standard positions, and returns a DRAFT contract review pack. | [zip](dist/skills/contract-review-pack.zip) |
| [`nda-triage`](skills/legal-contracts/nda-triage/) | Triages an incoming non-disclosure agreement against the organisation's written standard NDA positions and returns a DRAFT triage pack. | [zip](dist/skills/nda-triage.zip) |
| [`regulatory-change-impact-note`](skills/legal-contracts/regulatory-change-impact-note/) | Turns the text of a regulatory change (new regulation, amendment, rule, guidance or standard revision) into a DRAFT impact note. | [zip](dist/skills/regulatory-change-impact-note.zip) |

### Marketing and communications (8)

| Skill | What it does | Archive |
|---|---|---|
| [`announcement-drafter`](skills/marketing-communications/announcement-drafter/) | Drafts one internal or external announcement (email, intranet post, town hall script, customer notice or press statement) in the organisation's voice from the facts, audience, sender and style guide the user provides, with a fact trace ... | [zip](dist/skills/announcement-drafter.zip) |
| [`campaign-brief-builder`](skills/marketing-communications/campaign-brief-builder/) | Turns a campaign idea, its objectives and the supporting notes (audience material, offer facts, budget and dates, channel list) into one DRAFT one-page campaign brief. | [zip](dist/skills/campaign-brief-builder.zip) |
| [`case-study-drafter`](skills/marketing-communications/case-study-drafter/) | Drafts one anonymised DRAFT case study (situation, approach, outcome as evidenced, optional lessons) from engagement notes, status reports, closing reports, emails and metrics extracts the user supplies, with a fact trace to the notes, an ... | [zip](dist/skills/case-study-drafter.zip) |
| [`communication-pretest-panel`](skills/marketing-communications/communication-pretest-panel/) | Pre-tests one message (email, announcement, intranet post, town hall script, customer notice or slide) against two to six role personas the user supplies and returns a DRAFT panel report. | [zip](dist/skills/communication-pretest-panel.zip) |
| [`content-calendar-planner`](skills/marketing-communications/content-calendar-planner/) | Builds a DRAFT content calendar for a stated period from the themes, channels, cadence rules, fixed dates and owners the user provides. | [zip](dist/skills/content-calendar-planner.zip) |
| [`faq-builder`](skills/marketing-communications/faq-builder/) | Turns a set of questions (form exports, helpdesk logs, meeting Q and A, chat threads, a plain list) plus the source documents the user supplies into a DRAFT FAQ grouped by theme. | [zip](dist/skills/faq-builder.zip) |
| [`internal-newsletter-drafter`](skills/marketing-communications/internal-newsletter-drafter/) | Drafts one issue of an internal newsletter from the items the user provides (notes, messages, snippets, meeting outputs, contributor submissions). | [zip](dist/skills/internal-newsletter-drafter.zip) |
| [`message-house-builder`](skills/marketing-communications/message-house-builder/) | Builds one DRAFT message house for a product, service, programme or initiative from the source material the user provides. | [zip](dist/skills/message-house-builder.zip) |

### Meetings (3)

| Skill | What it does | Archive |
|---|---|---|
| [`meeting-minutes-writer`](skills/meetings/meeting-minutes-writer/) | Turns one meeting transcript, recording recap or set of raw notes into concise DRAFT minutes returned in the chat as a single Markdown document. | [zip](dist/skills/meeting-minutes-writer.zip) |
| [`meeting-prep-onepager`](skills/meetings/meeting-prep-onepager/) | Builds a one-page meeting preparation brief from the calendar invite, recent mail threads with the attendees, chat messages and shared files: purpose, what each attendee likely wants, open threads, key files, talking points and risks. | [zip](dist/skills/meeting-prep-onepager.zip) |
| [`transcript-to-actions`](skills/meetings/transcript-to-actions/) | Turns one meeting transcript or recap into a DRAFT action-items document (decisions, owned and dated action items with verbatim source quotes, open questions), a task list ready for the user to enter into their task tracker, and one DRAFT ... | [zip](dist/skills/transcript-to-actions.zip) |

### Meta skills (5)

| Skill | What it does | Archive |
|---|---|---|
| [`agent-evaluation-plan`](skills/meta-skills/agent-evaluation-plan/) | Designs a pre-launch evaluation plan for an agent from its instructions text, skills, capabilities, knowledge sources and sample requests. | [zip](dist/skills/agent-evaluation-plan.zip) |
| [`agent-instructions-drafter`](skills/meta-skills/agent-instructions-drafter/) | Drafts the instructions field of an agent that orchestrates a set of custom skills, under a character cap (default 8,000), from the skills' names and descriptions. | [zip](dist/skills/agent-instructions-drafter.zip) |
| [`agent-instructions-red-team`](skills/meta-skills/agent-instructions-red-team/) | Reviews the instructions text and skills of an agent, with its stated capabilities, knowledge sources and audience, for prompt-injection exposure, data-leakage paths, over-broad permissions and missing refusals, and returns an ... | [zip](dist/skills/agent-instructions-red-team.zip) |
| [`no-delete-guardrail`](skills/meta-skills/no-delete-guardrail/) | Applies a change-safety review to any requested file, mail or calendar change. | [zip](dist/skills/no-delete-guardrail.zip) |
| [`skills-backup-keeper`](skills/meta-skills/skills-backup-keeper/) | Prepares the contents of a dated backup of a custom skills folder and drafts a session journal entry, both for the user to save, so work can be resumed after a crash, a context loss or a skills wipe. | [zip](dist/skills/skills-backup-keeper.zip) |

### Operations (2)

| Skill | What it does | Archive |
|---|---|---|
| [`request-intake-triage`](skills/operations/request-intake-triage/) | Turns plain-language requests (emails, chat messages, form submissions, meeting asks, voicemail or call notes) into one intake record per request (what is asked, who asks and for whom, urgency as evidenced, category, suggested owner ... | [zip](dist/skills/request-intake-triage.zip) |
| [`sop-drafter`](skills/operations/sop-drafter/) | Turns process notes, a walkthrough or interview transcript, a transcript of a meeting recording or a stale existing procedure into a draft standard operating procedure. | [zip](dist/skills/sop-drafter.zip) |

### Procurement (5)

| Skill | What it does | Archive |
|---|---|---|
| [`contract-renewal-radar`](skills/procurement/contract-renewal-radar/) | Reads a contract list (spreadsheet, CSV or pasted table) and returns a DRAFT renewal radar. | [zip](dist/skills/contract-renewal-radar.zip) |
| [`purchase-order-anomaly-review`](skills/procurement/purchase-order-anomaly-review/) | Reads a purchase order extract (spreadsheet, CSV or pasted table) and returns a DRAFT question sheet for the buyer. | [zip](dist/skills/purchase-order-anomaly-review.zip) |
| [`rfp-comparison-pack`](skills/procurement/rfp-comparison-pack/) | Reads two or more supplier, bid or tender responses against a requirements list and returns a DRAFT comparison pack. | [zip](dist/skills/rfp-comparison-pack.zip) |
| [`rfp-requirements-pack`](skills/procurement/rfp-requirements-pack/) | Turns a business need and its constraints into a DRAFT RFP requirements pack. | [zip](dist/skills/rfp-requirements-pack.zip) |
| [`supplier-evaluation-matrix`](skills/procurement/supplier-evaluation-matrix/) | Builds a DRAFT weighted supplier evaluation matrix from supplier responses and the panel's agreed criteria, weights and scale. | [zip](dist/skills/supplier-evaluation-matrix.zip) |

### Product management (3)

| Skill | What it does | Archive |
|---|---|---|
| [`product-requirements-draft`](skills/product-management/product-requirements-draft/) | Produces a DRAFT product requirements document from the discovery notes, interview summaries, support themes, analytics notes and stakeholder messages the user provides. | [zip](dist/skills/product-requirements-draft.zip) |
| [`release-notes-writer`](skills/product-management/release-notes-writer/) | Turns a list of merged changes, closed work items or commit messages the user provides into DRAFT release notes under the version heading and date the user supplies, grouped as features, fixes and other, in the organisation's tone from the ... | [zip](dist/skills/release-notes-writer.zip) |
| [`user-personas-builder`](skills/product-management/user-personas-builder/) | Builds DRAFT user personas from the research notes, interview summaries, survey free text and support themes the user provides. | [zip](dist/skills/user-personas-builder.zip) |

### Project management (6)

| Skill | What it does | Archive |
|---|---|---|
| [`lessons-learned-synthesis`](skills/project-management/lessons-learned-synthesis/) | Synthesises retrospective notes, closing reports and post-implementation reviews into a DRAFT lessons-learned document. | [zip](dist/skills/lessons-learned-synthesis.zip) |
| [`project-status-tracker`](skills/project-management/project-status-tracker/) | Maintains four living project files (overview and progress log, decision log, RAID log, links) from the mail, channel posts, documents and meeting notes the user attaches or the agent can reach, returns each touched file complete in the ... | [zip](dist/skills/project-status-tracker.zip) |
| [`raid-log-review`](skills/project-management/raid-log-review/) | Reviews a RAID log (risks, assumptions, issues, dependencies) line by line and returns a DRAFT review pack. | [zip](dist/skills/raid-log-review.zip) |
| [`schedule-slip-explainer`](skills/project-management/schedule-slip-explainer/) | Turns a schedule extract (milestone list or planning tool export) and the period's status notes into a DRAFT plain-language slip explanation. | [zip](dist/skills/schedule-slip-explainer.zip) |
| [`sprint-review-summary`](skills/project-management/sprint-review-summary/) | Summarises one sprint from the board export, sprint report and review or stand-up notes the user provides into a one-page DRAFT sprint review summary. | [zip](dist/skills/sprint-review-summary.zip) |
| [`stakeholder-map-builder`](skills/project-management/stakeholder-map-builder/) | Builds a DRAFT stakeholder map for one project from the charter, organisation chart, RACI, governance terms, steering minutes, meeting notes and messages the user provides. | [zip](dist/skills/stakeholder-map-builder.zip) |

### Quality and audit (3)

| Skill | What it does | Archive |
|---|---|---|
| [`audit-prep-pack`](skills/quality-audit/audit-prep-pack/) | Prepares a DRAFT internal audit pack from the audit plan. | [zip](dist/skills/audit-prep-pack.zip) |
| [`corrective-action-tracker`](skills/quality-audit/corrective-action-tracker/) | Turns corrective and preventive actions from NCRs, audit reports, action forms, minutes or a tracker into one DRAFT tracker. | [zip](dist/skills/corrective-action-tracker.zip) |
| [`nonconformance-report-drafter`](skills/quality-audit/nonconformance-report-drafter/) | Drafts a nonconformance report from inspection notes, test results and the governing specification or procedure. | [zip](dist/skills/nonconformance-report-drafter.zip) |

### Reporting and analysis (3)

| Skill | What it does | Archive |
|---|---|---|
| [`kpi-weekly-report-writer`](skills/reporting-analysis/kpi-weekly-report-writer/) | Writes a DRAFT weekly KPI report from the figures the user pastes or attaches (this week, last week, optionally target and earlier weeks). | [zip](dist/skills/kpi-weekly-report-writer.zip) |
| [`news-monitor-digest`](skills/reporting-analysis/news-monitor-digest/) | Sweeps a named list of news sources and blogs for items relevant to the user's role and returns a dated digest of 5 to 8 items, each with a one-line so-what, a source URL and a publication date, as a Markdown document or a ready-to-paste ... | [zip](dist/skills/news-monitor-digest.zip) |
| [`report-attachment-analyzer`](skills/reporting-analysis/report-attachment-analyzer/) | Prepares the trend update for a recurring emailed report. | [zip](dist/skills/report-attachment-analyzer.zip) |

### Risk, ethics and compliance (3)

| Skill | What it does | Archive |
|---|---|---|
| [`controls-gap-pack`](skills/risk-ethics-compliance/controls-gap-pack/) | Produces a draft controls and gap pack from a requirement, regulation, standard or policy and the organisation's control descriptions. | [zip](dist/skills/controls-gap-pack.zip) |
| [`esg-report-question-pack`](skills/risk-ethics-compliance/esg-report-question-pack/) | Turns sustainability or ESG reports the user provides into a DRAFT question pack for reviewers. | [zip](dist/skills/esg-report-question-pack.zip) |
| [`green-claims-review`](skills/risk-ethics-compliance/green-claims-review/) | Reviews marketing, packaging, web or sustainability text against the environmental-claim rules the user supplies (house policy, regulator guidance extract, industry code) and returns a DRAFT claims review: every environmental claim quoted ... | [zip](dist/skills/green-claims-review.zip) |

### Sales and business development (7)

| Skill | What it does | Archive |
|---|---|---|
| [`account-plan-builder`](skills/sales-bd/account-plan-builder/) | Drafts an account plan from the CRM notes, emails, meeting notes and contracts the user provides. | [zip](dist/skills/account-plan-builder.zip) |
| [`deal-risk-review`](skills/sales-bd/deal-risk-review/) | Reviews one deal's notes and timeline (CRM opportunity record, activity log, emails, meeting notes, forecast entries) for risk signals such as a single contact thread, no identified budget owner, slipped or missing dates, silence after a ... | [zip](dist/skills/deal-risk-review.zip) |
| [`discovery-call-prep`](skills/sales-bd/discovery-call-prep/) | Prepares a discovery call brief from what the user has on a prospect (CRM record, inbound form, emails, notes, public material the user supplies). | [zip](dist/skills/discovery-call-prep.zip) |
| [`estimate-to-sow`](skills/sales-bd/estimate-to-sow/) | Converts a priced estimate spreadsheet into a DRAFT statement of work populated from the user's own SOW template, after checking that line items, hours, rates, subtotals and the grand total add up. | [zip](dist/skills/estimate-to-sow.zip) |
| [`lead-qualification-scorer`](skills/sales-bd/lead-qualification-scorer/) | Scores inbound leads against the qualification rubric the user supplies (criteria, scale, weights, thresholds and disqualifiers as given). | [zip](dist/skills/lead-qualification-scorer.zip) |
| [`proposal-skeleton`](skills/sales-bd/proposal-skeleton/) | Builds a DRAFT proposal skeleton from a discovery summary (call notes, discovery brief, CRM record, emails) and the organisation's own proposal template. | [zip](dist/skills/proposal-skeleton.zip) |
| [`rfp-response-drafter`](skills/sales-bd/rfp-response-drafter/) | Drafts answers to the questions in a received RFP, RFQ or tender from the organisation's past responses, answer library, case studies, policies and other documents provided. | [zip](dist/skills/rfp-response-drafter.zip) |

### Security and GRC (6)

| Skill | What it does | Archive |
|---|---|---|
| [`control-evidence-request-pack`](skills/security-grc/control-evidence-request-pack/) | Turns a control list and an audit scope into draft evidence requests grouped by control owner, each with the control as stated, the audit period, evidence examples (commonly requested) and a proposed due date derived from the fieldwork ... | [zip](dist/skills/control-evidence-request-pack.zip) |
| [`data-incident-impact-brief`](skills/security-grc/data-incident-impact-brief/) | Prepares a DRAFT data incident impact brief from the incident notes and data inventory the user provides. | [zip](dist/skills/data-incident-impact-brief.zip) |
| [`policy-gap-review`](skills/security-grc/policy-gap-review/) | Compares one policy against one requirement set (standard, regulation, contract schedule or customer requirement) clause by clause and returns a draft gap review. | [zip](dist/skills/policy-gap-review.zip) |
| [`risk-register-update`](skills/security-grc/risk-register-update/) | Reads a risk register together with meeting notes and incident reports and returns a draft update pack. | [zip](dist/skills/risk-register-update.zip) |
| [`vendor-risk-screening-brief`](skills/security-grc/vendor-risk-screening-brief/) | Prepares a DRAFT vendor risk screening brief from the material the user provides on one vendor (questionnaire answers, certificates, assurance reports, policies, contract extracts). | [zip](dist/skills/vendor-risk-screening-brief.zip) |
| [`vendor-security-questionnaire-prefill`](skills/security-grc/vendor-security-questionnaire-prefill/) | Pre-fills a customer's or prospect's security or third-party risk questionnaire from the organisation's own answer sources (prior questionnaires, answer library, policies), returning one row per question with a draft answer marked Reused ... | [zip](dist/skills/vendor-security-questionnaire-prefill.zip) |

### Trade compliance (1)

| Skill | What it does | Archive |
|---|---|---|
| [`export-review-pack`](skills/trade-compliance/export-review-pack/) | Reads one export transaction, order or shipment description and returns a DRAFT export review pack. | [zip](dist/skills/export-review-pack.zip) |

### Writing and communication (5)

| Skill | What it does | Archive |
|---|---|---|
| [`branded-deck-builder`](skills/writing-communication/branded-deck-builder/) | Builds a slide-by-slide presentation draft on the user's own slide template and checks every slide against written brand rules (colours with hex codes, fonts, logo placement, slide archetypes, tone, banned visuals), returning the approved ... | [zip](dist/skills/branded-deck-builder.zip) |
| [`claims-evidence-map`](skills/writing-communication/claims-evidence-map/) | Builds an evidence map for one document, section or contested claim. | [zip](dist/skills/claims-evidence-map.zip) |
| [`document-accessibility-check`](skills/writing-communication/document-accessibility-check/) | Reviews the text and structure of a document, slide deck or web page against the accessibility rules the user supplies, or a default set covering heading structure, image alternative text, colour used as the only cue, link text, reading ... | [zip](dist/skills/document-accessibility-check.zip) |
| [`weekly-status-update-writer`](skills/writing-communication/weekly-status-update-writer/) | Drafts one weekly status update or team status email (done, in progress, blocked, next, asks) from the notes, task lists, tracker exports and messages the user attaches, pastes or makes reachable, every bullet traced to a source and every ... | [zip](dist/skills/weekly-status-update-writer.zip) |
| [`write-like-me`](skills/writing-communication/write-like-me/) | Builds a personal voice profile from roughly 90 days of the user's own sent messages and meeting speech, then drafts emails and documents that match how the user actually writes, returning the profile and every draft as Markdown for the ... | [zip](dist/skills/write-like-me.zip) |
<!-- skill-directory:end -->

## Related

- The same skills for other assistants: [Microsoft 365 Copilot agents](https://github.com/kesslernity/awesome-copilot-agent-skills?utm_source=github&utm_medium=repo&utm_campaign=aws_quick_skills) and [Mistral Vibe](https://github.com/kesslernity/awesome-mistral-vibe-skills?utm_source=github&utm_medium=repo&utm_campaign=aws_quick_skills).
- [AWS Quick official catalog](https://github.com/Amazon-Quick/Amazon-Quick-official-catalog): AWS's own skills and plugins, MIT-0.
- [AWS Quick User Guide, "Teach agents with skills"](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html).

## Contributing

Corrections go upstream, then get regenerated. The reason, and the loop, are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[CC BY-SA 4.0](LICENSE). Use, adapt and share, with attribution, under the same licence. These are demonstration and educational material: test every skill in your own environment and keep a person between its output and any decision.

The same licence covers each archive under `dist/skills/` and each `SKILL.md` on its own. To credit: Kesslernity, awesome-aws-quick-skills, with a link to this repository.

The sentences quoted from AWS's catalog in [`docs/OVERLAP.md`](docs/OVERLAP.md) are AWS's text, published by AWS under MIT No Attribution. This licence does not cover them.

Built by [Kesslernity](https://www.kesslernity.com/?utm_source=github&utm_medium=readme&utm_campaign=awesome-aws-quick-skills).
