# The AWS Quick skill format, and where each rule comes from

This page gives the source of the format rules `tools/verify.py` enforces and of everything [INSTALL.md](INSTALL.md) states about the format. Each rule names its source and the day it was read. No rule here comes from a run, and the rows that are our own choice say so. The full list of what the checker reports is the script itself. The first runs, made in the web browser on 30 November 2026, are in [TESTING.md](TESTING.md). Where one of them bears on a rule, a note below the rule's table or list says so.

Sources, short names used in the tables:

| Short name | What it is | Read |
|---|---|---|
| **Guide: skills** | AWS Quick User Guide, "Teach agents with skills" (`working-with-skills`) | live, 30 Nov 2026 |
| **Guide: limits** | AWS Quick User Guide, "Usage limits" (`usage-limits`) | live, 30 Nov 2026 |
| **Guide: agents** | AWS Quick User Guide, "Create and configure agents" (`custom-agents`) | live, 30 Nov 2026 |
| **Catalog: checker** | `skills/aws-quick/agent-to-quick-skill/scripts/package_skill.py` in AWS's official catalog | commit `2d31578` (dated 25 Nov 2026), read 30 Nov 2026 |
| **Catalog: format** | `skills/aws-quick/agent-to-quick-skill/references/quick-skill-format.md`, same catalog. Its own header is dated 8 Sep 2026 | commit `2d31578` (dated 25 Nov 2026), read 30 Nov 2026 |
| **Catalog: census** | A count over all 171 `SKILL.md` files in that catalog | commit `2d31578` (dated 25 Nov 2026), read 30 Nov 2026 |
| **AWS blog** | "How skills and agents work in AWS Quick", AWS Artificial Intelligence blog, 10 Nov 2026 | live, 30 Nov 2026 |
| **AWS blog, Nov update** | "New in AWS Quick: More capable flows, an updated web experience, and agents that work together", same blog. The page's HTML dates it `2026-11-20T17:06:42-08:00`, which is 01:06 on 21 Nov 2026 in UTC. So the page shows 20 Nov 2026 and the AWS feed lists the post under 21 Nov 2026. It is one post, not two | live, 30 Nov 2026 |
| **Skill Architect** | `skills/aws-quick/skill-architect/SKILL.md` in AWS's official catalog | commit `2d31578` (dated 25 Nov 2026), read 30 Nov 2026 |
| **Pricing page** | AWS Quick pricing page. Three parts of it are cited: the plan cards (the six plan names), the questions under "Understanding agent hours" (what an agent hour is, the response modes, and one sentence on where a user sees usage), and the questions under "Tracking & managing usage" (the Mission Control and Activity page sentence) | live, 30 Nov 2026 |
| **Spec** | The Agent Skills specification, agentskills.io | live, 30 Nov 2026 |

## What a skill is

| Rule | Source |
|---|---|
| A skill is a folder with a `SKILL.md` file at its root | Guide: skills |
| `SKILL.md` holds a description, which Quick uses to recognise when the skill applies, and instructions | Guide: skills |
| A skill can reference tools and bundle reference files (scripts, templates, examples) | Guide: skills |
| Tools are defined separately, as connectors or built-in capabilities. A skill points to them and does not contain them | Guide: skills |
| Quick skills follow the Agent Skills specification | AWS blog |
| Agents search skills by name and description, then read the full instructions only when a request matches or the user names the skill | Guide: skills |

## Front matter

| Rule | Source | Checked by `verify.py` |
|---|---|---|
| Line 1 is exactly `---`, with nothing above it | Catalog: format, Catalog: checker | fail |
| A line that is exactly `---` closes the block | Catalog: format, Catalog: checker | fail |
| One key per line, starting in the first column | Catalog: format, Catalog: checker | fail |
| No `#` in front of a key | Catalog: format, Catalog: checker | fail |
| `name`, `display_name` and `description` are required | Catalog: checker | fail |
| `name` is lowercase letters, digits and single hyphens | Catalog: checker | fail |
| `name` must match the folder name | Catalog: format, Catalog: checker | fail |
| `name` is at most 64 characters, `description` at most 1,024 | Skill Architect: "max 64 chars" and "Max 1024 chars". Spec gives the same two limits: "Max 64 characters" and "Max 1024 characters". The longest description value in the catalog is 983 characters (Catalog: census) | fail |
| `trigger` and `icon` are recommended, not required | Catalog: checker | not checked. This repository sets neither |
| A key that appears in no official skill is not proven to be read | Catalog: census | warn |

What this repository writes, and why:

```yaml
---
name: cfo-reviewer
display_name: "CFO Reviewer"
description: >-
  Reviews a proposal, business case, deck or plan in character as a Chief Financial Officer
  archetype ...
---
```

- Three keys and no others. `tools` is left out on purpose: AWS's format reference says to omit it rather than guess a tool name, and no skill here is written to need a connector.
- The description is a folded block scalar. Two of the 171 official skills use that form, one of them AWS's own `aws-quick/admin-onboarding-buddy`. The other 169 put the description on one line. The folded form keeps the upstream text byte for byte, including its double quotes. Whether AWS Quick parses both forms the same way is step 2 of [TESTING.md](TESTING.md). So far: two skills with a folded description were imported in the web browser on 30 November 2026 and both ran. One loaded on the request "CFO review for this file", which is not one of the quoted phrases of its description and does not give its exact name (the display name is "CFO Reviewer"). What the detail panel shows for the description has not been recorded.

## Limits

| Limit | Value | Source |
|---|---|---|
| Maximum size of a skill | 6 MB | Guide: limits |
| Maximum number of skills per user | 1,000 | Guide: limits |
| Maximum length of a custom agent's instructions | 50,000 characters | Guide: limits, Guide: agents |
| Maximum number of custom agents, installed and draft | 100 | Guide: limits |

## What the checker enforces that AWS does not state

Every row here is our choice, not an AWS rule. No AWS source read for this page states any of them. Each is written down so that a failure or a warning from `tools/verify.py` is not mistaken for something AWS Quick would refuse.

| What `verify.py` does | Result | Why we chose it |
|---|---|---|
| A `SKILL.md` with carriage returns (Windows CRLF line endings) | warn, not fail | Catalog: format asks for a line that is exactly `---`. How the product treats `---` followed by a carriage return is untested, so the checker says so and does not claim the file is refused |
| The 1,024 character cap is measured on the description as YAML parses it | fail above the cap | A folded or quoted description has a different length on disk than after parsing. When the parsed length and the length with white space collapsed differ, the message reports both |
| A symbolic link anywhere in a skill folder, to a file or to a folder | fail, and the link is not followed | An archive packs whatever the link points at, which can be a file outside the skill folder. What the link points at is not read, so nothing behind it is checked |
| A hidden folder (name starting with a dot) inside a skill folder | warn. Its files are not checked and are left out of the archive comparison | Editors and sync tools create such folders. They are not part of the skill |
| A hidden file other than `.DS_Store` | warn. The file is not packed and is not counted: it is left out of the archive, the reference file count and the size | A file whose name starts with a dot may be a reference file named that way by mistake, so the checker says it is there. `.DS_Store` is the file macOS Finder writes, and it is passed over without a message |
| A path under `references/`, `scripts/` or `assets/` that the instructions name in backticks or as the target of a Markdown link | fail unless it is a packed file, or a folder, of the skill with exactly the same letter case | A hidden file, and a file inside a hidden folder, is not packed, so naming one fails. A path written between angle brackets in running text, outside a link, is not checked. The volume this repository is built on ignores letter case. GitHub and a system that unpacks the archive do not, so `references/Guide.md` would not find `guide.md` there |
| A path in running text, outside backticks and outside a link, with one slash and no file extension, such as assets/liabilities | not checked, unless the skill has a folder of that first name. Then warn when the path is not a packed file | A slash in running text can be plain prose. It is worth a message only when the skill really has a folder called that, and even then the checker cannot tell a wrong path from two words joined by a slash |

## Import, publish, share

| Rule | Source |
|---|---|
| Create a skill from chat, from a file (`.md` or `.zip`) or from a folder with `SKILL.md` at its root | Guide: skills |
| After any of the three, Quick shows the skill for review and edit before it is saved | Guide: skills |
| A skill you own has a draft and a published version. Edits go to the draft and do not change how the skill runs until you publish | Guide: skills |
| Publishing does not share. Sharing is a separate action: specific people or groups, or the entire account | Guide: skills |
| A skill added from Official or Shared with me is a reference to the owner's published version and updates when the owner republishes. Duplicate it to get a copy you can change | Guide: skills |
| An owner can export a skill as a file | Guide: skills |
| Administrators can restrict skills, sharing with individuals, sharing with all, and can require approval before a skill is shared, through custom permissions | Guide: skills |
| By default an agent can use all your skills. Add specific skills to an agent and it is limited to those | Guide: agents |

## Where AWS's own sources disagree

Recorded so nobody resolves these by picking the more convenient one.

| Question | One source says | Another says |
|---|---|---|
| Whether an uploaded skill works straight away | Catalog: format (dated 8 Sep 2026, written for the desktop application): after an upload, "restart Quick desktop. The skill will not activate until you do. Upload processing can take up to five minutes; if Quick does not recognise the skill, restart again." Catalog: checker prints the same instruction after it packages a skill | Guide: skills, read on 30 Nov 2026, has no restart step and no waiting time. Its steps end at "Review and edit the skill, and then save it" |
| Where the upload is, and what the button that starts a skill is called | Catalog: format: Settings, then Capabilities, then Skills, then Upload, or Settings, then Agents & skills, then Skills, then Create, then Import from file. It says the panel label differs across builds. The button is **Run** | Guide: skills: the Skills page, then **Create**, then **From file** or **From folder**. The button is **Try it** |
| Which surfaces have skills | Catalog: format (dated 8 Sep 2026): skills are desktop only, not on the web, mobile or the browser extension | AWS blog, Nov update: you can now browse, install, create and manage skills in the web app, as on desktop. The user guide page read on 30 Nov 2026 does not restrict skills to desktop |
| The `icon` value | Catalog: format: a single emoji | Catalog: census: all 171 official skills set `icon` to a path such as `assets/briefcase.svg` |
| Whether a shared skill updates | Catalog: format: each person runs an installed copy, so an update means re-sharing | Guide: skills: a shared skill stays in sync with the owner's published version |
| Whether `display_name` is required | Catalog: checker lists it as required and refuses a skill without it | Skill Architect lists `display_name` as optional. This repository sets it, which satisfies both |
| Which other keys are required | Skill Architect's standard lists `created_date`, `last_updated` and `checksum` as required, and says its own save validator does not enforce the two dates | Catalog: checker asks for none of the three. This repository sets none of them |
| Which headings the body needs | Skill Architect says its save validator requires `## Overview` and `## Workflow` | Catalog: census: 122 of the 171 official skills have both headings. 48 have neither, and those 48 are exactly the 48 skills that carry an `author` key. One has `## Overview` and no `## Workflow`: `aws-quick/agent-to-quick-skill`, which has no `author` key and is the skill that holds Catalog: checker and Catalog: format. The skills here use `## Purpose`, `## When to use`, `## Inputs`, `## Procedure`, `## Output`, `## Rules` and `## Self-check` |

In the first five rows the newer AWS source is probably the current one. Two of those rows now have an observation, made in the web browser on a free trial account on 30 November 2026. Skills were imported there with **Create**, then **From file** and **From folder**, on the Skills tab under Customize, and they loaded in a browser chat. So on the web the catalog format reference is out of date about the surfaces and about the upload path. The restart row is not settled: there is nothing to restart in a browser, we did not record how long after each import the skill was first asked for, and the desktop application has not been tested. The button name (**Try it** or **Run**), the `icon` value and whether a shared skill updates have not been tested. [INSTALL.md](INSTALL.md) tells a user what to try if a skill does not appear.

The last three rows are about what a checker demands. On the web, on 30 November 2026, the product's own import took two skills of this repository, which have three keys and none of the headings Skill Architect names, and both ran. Skill Architect's save validator is a different route and has not been tried. Steps 1 and 2 of [TESTING.md](TESTING.md) are still to be run in full.

Two optional keys worth knowing about, both from Skill Architect's standard. They are a record, not a setting. `preferred_model` is "the model tier the skill was tested on": `fast`, `balanced`, `smart` or `auto`. `preferred_thinking` is "the thinking effort the skill was tested with": `off`, `low`, `medium` or `high`. Skill Architect calls both advisory and says its Eval workflow runs its tests with them. This repository sets neither. Two skills, `cfo-reviewer` and `meeting-minutes-writer`, were run once each on 30 November 2026 in Smart, the mode a new account showed. One run is not a test of a tier, the thinking effort was not recorded, and no other skill has been run.

Separately, and not about these two keys: the Pricing page says of the response modes a user picks that "Fast is the lightest option and consumes agent hours at the lowest rate, Balanced sits in the middle, and Smart applies the most reasoning and consumes at the fastest rate." That is why [TESTING.md](TESTING.md) records the mode used for each run.

## What nobody has told us

- Whether AWS Quick rejects, ignores or warns on a front matter key it does not know.
- What happens when a user installs two skills with the same name, for example ours and the official catalog's.
- Whether a skill uploaded from a zip keeps its `references/` folder on every surface. On the web, `cfo-reviewer`, which was imported from a zip, said it had read its reference file and cited five items by the number and name they have only in that file. What the detail panel shows was not recorded, and neither was the import route of `meeting-minutes-writer`.
- The file an owner gets from **Export**, and whether it can be imported again unchanged.
