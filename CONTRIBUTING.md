# Contributing

Short version: **do not edit `skills/` or `dist/`.** Everything in them is generated and the next run overwrites it.

## Where the text lives

The skills are written once and published several times. The source is [awesome-copilot-agent-skills](https://github.com/kesslernity/awesome-copilot-agent-skills?utm_source=github&utm_medium=repo&utm_campaign=aws_quick_skills), which holds the same files in the same category tree; `tools/generate.py` turns that tree into this one. A correction made upstream reaches every repository built from it. A correction made here reaches none, and disappears on the next generate.

So:

| Change | Where |
|---|---|
| A skill's wording, procedure, output columns or description | Upstream, in `skills/<category>/<name>/SKILL.md` |
| A reference file | Upstream, in the same folder |
| Something that must differ **because the runtime is AWS Quick** | Here, in `overrides/<name>/` |
| The front matter, the vendor term rule, the exclusions, the archives, the README table | Here, in `tools/generate.py` |
| A rule the checker should enforce | Here, in `tools/verify.py`, with a case in `tools/selftest.py` |

`overrides/` is empty today. Read [`overrides/README.md`](overrides/README.md) before adding to it.

Three checks stop `tools/generate.py` before it writes anything. Each one tells you when a change would otherwise be lost:

- **The vendor phrase survives.** The generator rewrites "declarative agent(s)" to "agent(s)" by rule: any letter case, across a line break, on word boundaries, outside code, with the capital and the article kept right. It then looks again. If the phrase is still present outside code, for example in a compound such as "non-declarative agents", the run stops. Fix the wording upstream or with `overrides/<name>/patch.json`.
- **A file the generator does not carry.** It carries `SKILL.md` and the files directly under `references/`, and it leaves out the `README.md` of each source skill on purpose (the count is in `MANIFEST.json`). A sub-folder of `references/`, a `scripts/` folder or a hidden file in a source skill stops the run and is named in the message. `.DS_Store`, the file macOS Finder writes, is also ignored and does not stop the run. Move the file, or teach the generator to carry it.
- **An override that matches nothing.** An `overrides/<name>/` folder whose name is not a generated skill, or a file in it that the generator does not read, stops the run. A `.DS_Store` file is ignored here too. A typo in a folder name would otherwise be a correction that never ships.

## What the generator changes

The generator changes four things and records all of them in `MANIFEST.json`, with a hash per skill:

1. **Front matter.** It adds `display_name`, taken from the first heading of the skill's own body.
2. **Vendor terms.** One rule, not a list of substrings: the phrase "declarative agent" or "declarative agents" becomes "agent" or "agents".
   - It is matched in any letter case, across a line break and on word boundaries.
   - It is never matched inside inline code or a fenced code block.
   - A capital first letter is kept, and "a declarative agent" becomes "an agent".
   - If the phrase is still present anywhere outside code after the rewrite, for example inside a hyphenated compound, the run stops and writes nothing.
   - The skills the rule rewrites are listed in `MANIFEST.json`, and the rule text is there under `term_map`.
3. **Exclusions.** A source skill can be left out, with the reason in the manifest. `skill-file-reviewer` is: its subject is the skill file format itself and its rule set describes another runtime. The README gives the count. A clause that sends the reader to a skill that is left out (", use skill-file-reviewer instead") is dropped from every text taken from the source, and the manifest counts the clauses dropped for each skill. If the name is still present in any text that would ship, the run stops and writes nothing.
4. **Archives.** One zip per skill, the folder as its top-level entry, stored with pinned timestamps so a rebuild is byte identical.

It also fills the figures of the README (the number of skills shown, the list of skills by area of work, the source commit, the largest skill, the names shared with AWS's catalog) between comment markers, so that no figure there is typed by hand.

## Who the README is for

The README is read by people who use AWS Quick at work and are not in IT. It says what the skills do, how to add one and where they stop, and nothing about how they are made. Keep it that way: how the collection is built, the checks, the safety record and the test protocol belong here and in `docs/`, and the README reaches them through the closed "For administrators and contributors" section at its end. The figures the generator fills sit in that section and in the first lines, between comment markers, as before.

Two parts of the README are written by hand and can go stale:

- **"30 skills you won't find in AWS's own list".** It is the "No counterpart found" list of [`docs/OVERLAP.md`](docs/OVERLAP.md), with a plain sentence per skill. When `tools/overlap-data.json` changes, update that list, its count and its date with it.
- **"Tried so far".** It says only what [`docs/TESTING.md`](docs/TESTING.md) shows. Change it when a new run is recorded there, not before.

The three links at the top (free course, newsletter, AI Seat Index) and the free cheat sheet and paid lines under "More from the same author" carry `utm_campaign=awsq_skills`. Paid products stay below the list of skills.

## The list of skills

The list of skills is written for the person who will use one. A row shows the title of the skill (its `display_name`), linked to the text of the skill, then the first sentence of its description, stopped at a colon when it has one and never cut in the middle of a phrase, then a link that downloads the zip in one click. An index of the areas of work stands above the first table.

## The loop

```bash
python3 tools/generate.py --source ../awesome-copilot-agent-skills
python3 tools/verify.py --house
python3 tools/selftest.py
```

Then commit `skills/`, `dist/`, `MANIFEST.json` and `README.md` together with whatever you changed. The generated tree and the archives are checked in on purpose: people install from this repository by uploading a folder or a zip, so both have to be in the repository already, not produced by a script the visitor must run.

`tools/generate.py` and `tools/verify.py` import PyYAML and stop with a message without it. `tools/generate_selftest.py` imports it too and stops with a Python error without it. `tools/selftest.py` does not import it, but it runs `tools/verify.py`, so it needs PyYAML installed too. The other scripts use the standard library only. PyYAML is not part of Python: install it with `python3 -m pip install pyyaml`.

## Before a release

Run all eight, in this order. A release goes out only when each one passes.

```bash
python3 tools/generate.py --check
python3 tools/generate_selftest.py
python3 tools/verify.py --house
python3 tools/selftest.py
python3 tools/safety_screen.py --check
python3 tools/safety_selftest.py
python3 tools/safety_screen.py report
python3 tools/overlap_doc.py --check
```

What each one is for:

| Command | What it tells you |
|---|---|
| `tools/generate.py --check` | Nothing the generator writes would change if it ran now. The check itself writes nothing |
| `tools/generate_selftest.py` | The generator still applies each of its rules. Every rule is made to fire in a small throwaway repository, and removing a rule from a copy of the script has to make a case fail. Nothing is written outside a temporary folder |
| `tools/verify.py --house` | Every skill meets the file rules and this repository's own conventions, and every archive matches its folder |
| `tools/selftest.py` | The checker still catches the broken skill kept for each of its rules |
| `tools/safety_screen.py --check` | Every block of text that uses a word from the safety word list has been read twice, so far by model runs, and none advises a safety decision. It does not show that a skill is safe to use |
| `tools/safety_selftest.py` | The safety screen still applies each of its rules. The cases run against copies of the script with one rule removed each time, and every removal has to make a case fail |
| `tools/safety_screen.py report` | Writes `docs/SAFETY.md`, the record the README links to. Commit it with the release |
| `tools/overlap_doc.py --check` | `docs/OVERLAP.md`, the comparison with AWS's official catalog that the README links to, is what the script would write now from `tools/overlap-data.json`. The check itself writes nothing. When it fails, run the script without `--check` and commit the page |

The safety check does not accept text by pattern. A new or changed block that uses safety vocabulary fails `tools/safety_screen.py --check` until two different readers have classed it. Each reader lists open blocks with `next` and records a class with `verdict`, one reader with `--pass a` and the other with `--pass b`. When one reader says the text advises a safety decision and the other does not, the block is disputed and fails until a third reading settles it with `resolve --by NAME`. The script's own header lists the classes and the input each command reads.

## A new rule needs its broken skill

`tools/verify.py` exists because AWS's format reference says a nearly-right skill installs broken without an error. The one broken skill we imported, with no description, was refused only at the publish step. A rule added to it without a case in `tools/selftest.py` is a rule nobody has seen fail. Add the broken skill first, watch the self-test report it as missing, then add the rule.

## Results from the product

If you install a skill in AWS Quick and it behaves differently from what this repository says, that is the most useful thing you can send. Open an issue with the skill name, the surface (web, desktop, mobile or an extension), the date, and what happened. [`docs/TESTING.md`](docs/TESTING.md) shows the shape.

## Commits

Commit messages are public text. Write them the way the README is written: what changed and why, no internal shorthand.
