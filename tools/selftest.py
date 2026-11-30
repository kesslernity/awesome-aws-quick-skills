#!/usr/bin/env python3
"""Check the checker.

tools/verify.py exists because a nearly-right skill installs broken without an
error. A verifier that also fails silently would be worse than none, so this
file does three things.

1. Cases. Every FAIL and WARN rule in verify.py gets a deliberately broken
   skill and has to reject it with its own message. Correct skills have to
   pass with no failure and no warning, in text mode and in --json mode, with
   and without --house, so a verifier that rejected everything would not
   survive either.

2. A registry. REGISTRY below is the written list of case names. Each case
   records its name and what it asserted at the moment it asserts. The run
   fails unless the names that asserted something are exactly the names in
   REGISTRY. A deleted case, a case shadowed by another of the same name and
   a case that returns before asserting all break that equality.

3. Mutations. MUTATIONS below is a list of exact text replacements, each of
   which switches off one rule of verify.py. Each is applied to a copy of
   verify.py in a temporary folder, and the cases named beside it are run
   against that copy. Every named case has to notice. A mutation that goes
   unnoticed is a failure, and so is a replacement whose text is no longer
   in verify.py, because then the list is out of date.

Nothing here reads a file of this repository except verify.py. The official
names file is written by the test and passed with --official.

    python3 tools/selftest.py              # cases, registry, mutations
    python3 tools/selftest.py --mutations  # also list every mutation

Exit 1 if anything does not behave as stated.
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, warnings, zipfile

VERIFY = pathlib.Path(__file__).resolve().parent / "verify.py"
CLOSER = "Drafts for human review; never approves, authorises or signs off."
OFFICIAL_NAME = "selftest-official-name"     # the one name in the names file this test writes
ROOT_USER = hasattr(os, "geteuid") and os.geteuid() == 0   # root can read a file of mode 000
MB6 = 6 * 1024 * 1024

GOOD = f"""---
name: good-skill
display_name: "Good skill"
description: >-
  Produces a control case from nothing at all, so a verifier that rejects every input fails this
  test. Use when the user asks to "run the self test". {CLOSER}
---

# Good skill

## Purpose
A file that must pass. It carries enough body text to clear the short-body warning, because a
control case that trips a warning would hide a real one. The procedure below is filler and says so.

## Procedure
1. Do nothing.
2. Report that nothing was done.
"""

# A correct skill that names files under references/, scripts/ and assets/, all present.
GOOD_REFS = GOOD.replace("good-skill", "good-refs") + """
## Files
Read `references/guide.md` and references/notes.txt first, then run `scripts/run.py --fast`.
The logo is assets/logo.png.
"""
GOOD_REFS_FILES = {"SKILL.md": GOOD_REFS, "references/guide.md": "A guide, in plain words.\n",
                   "references/notes.txt": "Notes.\n", "scripts/run.py": "print('ok')\n",
                   "assets/logo.png": b"\x89PNG\r\n\x1a\n\x00\x00"}

# A correct skill that carries every key the official catalog uses (SEEN_KEYS in verify.py).
GOOD_KEYS = f"""---
name: good-official-keys
display_name: "Good official keys"
icon: wrench
description: >-
  Carries every front matter key the official catalog uses, so a checker that warns on one of
  them fails this test. Use when the user asks to "run the self test". {CLOSER}
created_date: 2026-11-01
last_updated: 2026-11-25
license: MIT
tools: [search, read]
inputs:
  - name: file
    description: the file to read
checksum: abc123
id: good-official-keys
origin: community
readme: README.md
preferred_model: default
scripts: []
preferred_thinking: low
author: Someone
metadata:
  version: "1.0"
depends-on: []
trigger: when asked
---
""" + GOOD.split("---\n", 2)[2]

CONTROL = [("good-skill", {"SKILL.md": GOOD}), ("good-refs", GOOD_REFS_FILES),
           ("good-official-keys", {"SKILL.md": GOOD_KEYS})]
CONTROL_REFERENCE_FILES = len(GOOD_REFS_FILES) - 1


def fm(block, body="# T\n\n" + "Body text. " * 30):
    return f"---\n{block}\n---\n\n{body}\n"


LONG = "# T\n\n" + "Body text. " * 30
PLAIN = "name: {0}\ndisplay_name: \"X\"\ndescription: a description"


def body(name, extra):
    return fm(PLAIN.format(name), body=LONG + "\n" + extra)


def good(name):
    return GOOD.replace("good-skill", name)


def described(name, text):
    return fm(f"name: {name}\ndisplay_name: \"X\"\ndescription: {text}")


N64, N65 = "a" * 64, "a" * 65

# In a files mapping a str is text, bytes are written as they are, None makes a
# directory, ("link", target) makes a symbolic link and ("unreadable", text)
# makes a file of mode 000.
#
# A needle is looked for in "<where>\n<message>\n" of each FAIL or WARN line, so
# a needle can pin the end of a message ("HOUSE: en dash\n") or the file it is
# reported against ("persona.md:1\nHOUSE: em dash").

# (name, files, needle that must be in a FAIL line, [checked, failing, passing] or None)
FAILS = [
    # the delimiter and line rules, judged before the YAML parse
    ("no-frontmatter", "# Just a heading\n\nNo front matter at all.\n", "line 1 must be exactly", None),
    ("text-before", "intro\n" + good("text-before"), "line 1 must be exactly", None),
    ("unclosed", "---\nname: unclosed\ndisplay_name: \"U\"\ndescription: x\n\n# T\n",
     "closes the front matter", None),
    ("indented-keys", fm("  name: indented-keys\n  display_name: \"I\"\n  description: a description"),
     "line 2 breaks that (and 2 more lines): it is indented and follows no key", None),
    ("flow-mapping", fm("{name: flow-mapping, display_name: F, description: d}"),
     "a mapping written in braces is not one key per line", None),
    ("no-colon-line", fm(PLAIN.format("no-colon-line") + "\njust some words"),
     "line 5 breaks that: it does not start with a key and a colon", None),
    ("commented-key", fm("## name: commented-key\ndisplay_name: \"C\"\ndescription: a description"),
     "a key is commented out with '#'", None),
    ("commented-many-keys", fm("## name: commented-many-keys display_name: X description: y"),
     "the line also holds description, display_name, and keys must be one per line", None),
    ("one-line-keys", fm("name: one-line-keys display_name: X description: y"),
     "the line for 'name' also holds description, display_name; keys must be one per line", None),
    ("keys-after-quote", fm("name: \"keys-after-quote\" display_name: X description: y"),
     "the line for 'name' also holds description, display_name; keys must be one per line", None),
    ("duplicate-key", fm("name: other\n" + PLAIN.format("duplicate-key")),
     "key 'name' is written twice, on lines 2 and 3", None),
    # files the checker cannot read as a skill
    ("unreadable-skill-md", {"SKILL.md": ("link", "SKILL.md")}, "SKILL.md\ncannot be read: ", [1, 1, 0]),
    ("not-utf8", {"SKILL.md": good("not-utf8").encode("utf-8") + b"\xe9"},
     "SKILL.md is not valid UTF-8", [1, 1, 0]),
    ("skill-md-is-a-folder", {"SKILL.md": None}, "is a directory, not a file", None),
    ("lower-case-file-name", {"skill.md": good("lower-case-file-name")},
     "skill.md\nAWS: the file must be named SKILL.md", [1, 1, 0]),
    ("skill-md-conflict-copy", {"SKILL 2.md": good("skill-md-conflict-copy")},
     "SKILL 2.md\nSKILL.md itself is a sync conflict copy", [1, 1, 0]),
    ("broken-yaml", fm("name: broken-yaml\ndisplay_name: \"B\"\ndescription: a: b: c"),
     "invalid YAML front matter", None),
    ("not-a-mapping", "---\n- one\n- two\n---\n\n# T\n" + "Body. " * 50,
     "front matter must be a mapping of keys to values", None),
    # a key YAML does not read as text: reported as YAML read it, never a crash
    ("key-is-number", fm(PLAIN.format("key-is-number") + "\n1: x\nzzz: k"),
     "front matter key 1 is not text; YAML read it as a value of type int", None),
    ("key-is-boolean", fm(PLAIN.format("key-is-boolean") + "\ntrue: y"),
     "front matter key True is not text; YAML read it as a value of type bool", None),
    ("key-is-null", fm(PLAIN.format("key-is-null") + "\nnull: q\n2: r"),
     "front matter key None is not text; YAML read it as a value of type NoneType", None),
    ("key-is-list", fm(PLAIN.format("key-is-list") + "\n? [a, b]\n: z"),
     "found unhashable key on line 5, '? [a, b]'", None),
    # required keys
    ("no-name", fm("display_name: \"N\"\ndescription: a description"),
     "required key 'name' is missing or empty", None),
    ("no-display-name", fm("name: no-display-name\ndescription: a description"),
     "required key 'display_name' is missing or empty", None),
    ("no-description", fm("name: no-description\ndisplay_name: \"N\""),
     "required key 'description' is missing or empty", None),
    ("empty-display-name", fm("name: empty-display-name\ndisplay_name: \"\"\ndescription: a description"),
     "required key 'display_name' is missing or empty", None),
    ("blank-display-name", fm("name: blank-display-name\ndisplay_name: \"   \"\ndescription: a description"),
     "required key 'display_name' is missing or empty", None),
    ("non-string-description", fm("name: non-string-description\ndisplay_name: \"N\"\ndescription: 42"),
     "required key 'description' is missing or empty", None),
    # the name
    ("Bad_Name", fm("name: Bad_Name\ndisplay_name: \"B\"\ndescription: a description"),
     "name 'Bad_Name' is not kebab-case", None),
    (N65, fm(PLAIN.format(N65)), "SPEC: name is 65 characters, the maximum is 64", None),
    ("name-mismatch", fm("name: other-name\ndisplay_name: \"O\"\ndescription: a description"),
     "name 'other-name' must match the folder name 'name-mismatch'", None),
    # the description cap counts the string YAML hands over
    ("over-cap", fm("name: over-cap\ndisplay_name: \"O\"\ndescription: >-\n  " + "x" * 1025),
     "SPEC: description is 1025 characters, the maximum is 1024", None),
    ("over-cap-parsed", fm("name: over-cap-parsed\ndisplay_name: \"O\"\n"
                           "description: \"a" + " " * 3000 + "b\""),
     "3002 characters as YAML parses it (3 with whitespace collapsed)", None),
    # files named in the body
    ("missing-reference", good("missing-reference") + "\nReference files in this skill: references/nope.md.\n",
     "names references/nope.md but that path is not in the folder", None),
    ("ref-subfolder", body("ref-subfolder", "Read references/sub/deep.md first."),
     "names references/sub/deep.md but", None),
    # outside backticks a path is a failure only with a file extension or a second slash
    ("ref-bare-two-slashes", body("ref-bare-two-slashes", "Read references/sub/deep first."),
     "names references/sub/deep but", None),
    ("ref-long-extension", body("ref-long-extension", "Read references/data.xlsx first."),
     "names references/data.xlsx but", None),
    # a fence ends at its closing line, so a path after it is checked again
    ("fence-closed-then-path", body("fence-closed-then-path",
                                    "```\ncat references/sample.md\n```\n\nThen read references/after.md."),
     "names references/after.md but", None),
    # a line that starts with a one-line code span is ordinary text, not an open fence,
    # so a missing path lower down is still found
    ("fence-one-line-span", {"SKILL.md": body("fence-one-line-span",
                             "```references/x.md``` is the file.\n\nThen read references/missing.md."),
                             "references/x.md": "x\n"},
     "names references/missing.md but that path is not in the folder", None),
    # inside backticks one slash and no extension is still a path
    ("ref-backtick-no-extension", body("ref-backtick-no-extension", "Then run `scripts/run` with the file."),
     "names scripts/run but", None),
    ("ref-space", body("ref-space", "Read `references/my file.md` first."),
     "names references/my file.md but", None),
    ("ref-assets", body("ref-assets", "The logo is assets/logo.png."), "names assets/logo.png but", None),
    ("ref-link-target", body("ref-link-target", "See [the guide](<references/my guide.md>)."),
     "names references/my guide.md but", None),
    # a plain link target is a marked path: one slash and no extension is still a failure
    ("ref-link-no-extension", body("ref-link-no-extension",
                                   "Read [the guide](references/guide) and [run](scripts/run) first."),
     "names references/guide but that path is not in the folder", None),
    ("ref-letter-case", {"SKILL.md": body("ref-letter-case", "Read references/Guide.md first."),
                         "references/guide.md": "real\n"},
     "spelled with different letter case", None),
    ("ref-leaves-folder", body("ref-leaves-folder", "Read references/../../other/SKILL.md first."),
     "that path leaves the skill folder", None),
    ("ref-parent-is-file", {"SKILL.md": body("ref-parent-is-file", "Read references/a.md first."),
                            "references": "a file where a folder should be\n"},
     "names references/a.md but references is not a folder", None),
    # a hidden file, or a file in a hidden folder, is on disk but is never packed
    ("ref-hidden-file", {"SKILL.md": body("ref-hidden-file", "Read `references/.draft.md` first."),
                         "references/.draft.md": "a draft\n"},
     "names references/.draft.md but that file is hidden and is not packed", None),
    ("ref-in-hidden-folder", {"SKILL.md": body("ref-in-hidden-folder", "Read `references/.old/a.md` first."),
                              "references/.old/a.md": "old\n"},
     "names references/.old/a.md but that file is inside the hidden folder .old and is not packed", None),
    # files in the folder
    ("symlink", {"SKILL.md": body("symlink", "Read references/a.md first."),
                 "references/a.md": ("link", "../SKILL.md")},
     "references/a.md\nis a symbolic link and was not followed", None),
    ("sync-conflict", {"SKILL.md": good("sync-conflict"), "references/persona.md": "real\n",
                       "references/persona 2.md": "the copy the sync daemon made\n"},
     "persona 2.md\nlooks like a sync conflict copy of persona.md", None),
    ("too-big", {"SKILL.md": good("too-big"), "references/bulk.md": "x" * (MB6 + 1)},
     "maximum size of a skill is 6 MB", None),
]

# (name, files, extra arguments, needles; each needle must be in a WARN line and the
# run must hold exactly that many warnings, no failure, exit 0, and 1 skill passing)
WARNS = [
    ("crlf", {"SKILL.md": good("crlf").replace("\n", "\r\n").encode("utf-8")}, [], ["carriage returns"]),
    ("hidden-folder", {"SKILL.md": good("hidden-folder"), ".cache/secret.md": "not part of the skill\n"},
     [], [".cache\nhidden folder inside a skill folder"]),
    # one slash, no extension, outside backticks, and the skill has a scripts/ folder: a warning
    ("ref-no-extension", {"SKILL.md": body("ref-no-extension", "Then run scripts/run with the file."),
                          "scripts/other.py": "print('ok')\n"},
     [], ["mentions scripts/run outside backticks, and the skill has the folder scripts/, but"]),
    ("unknown-key", good("unknown-key").replace("display_name:", "alowed-tools: bash\ndisplay_name:"),
     [], ["key 'alowed-tools' does not appear in any official skill"]),
    ("user-path", good("user-path") + "\nRead the notes in /Users/someone/notes first.\n",
     [], ["an absolute user path appears"]),
    ("windows-user-path", good("windows-user-path") + "\nRead the notes in C:\\Users\\someone\\notes first.\n",
     [], ["an absolute user path appears"]),
    ("short-body", fm("name: short-body\ndisplay_name: \"S\"\ndescription: a description",
                      body="# T\n\nToo short."),
     [], ["the body is under 200 characters"]),
    ("placeholder", described("placeholder", "Reviews a <topic> the user names"),
     [], ["the description contains '<'"]),
    (OFFICIAL_NAME, good(OFFICIAL_NAME), [],
     [OFFICIAL_NAME + " is also the name of a skill in the official AWS catalog"]),
    ("headroom-warning", described("headroom-warning", "x" * 975), [],
     ["description is 975 characters, 49 short of the 1024 cap"]),
    ("headroom-flag-raised", described("headroom-flag-raised", "x" * 900), ["--headroom", "200"],
     ["description is 900 characters, 124 short of the 1024 cap"]),
    # exactly at the cap: allowed, and the only remark is the headroom warning
    ("desc-at-cap", described("desc-at-cap", "x" * 1024), [],
     ["description is 1024 characters, 0 short of the 1024 cap"]),
]

# (name, files, extra arguments): correct shapes. No failure and no warning allowed.
PASSES = [
    ("quoted-key-text", fm("name: quoted-key-text\ndisplay_name: \"Q\"\n"
                           "description: \"Use when the name: field or tools: list is wrong.\""), []),
    ("single-quoted-key-text", fm("name: single-quoted-key-text\n"
                                  "display_name: 'It''s name: here'\ndescription: a description"), []),
    ("comment-after-value", fm("name: comment-after-value\n"
                               "display_name: \"C\"\ndescription: Handles C# code # name: x"), []),
    ("folded-key-text", fm("name: folded-key-text\ndisplay_name: \"F\"\n"
                           "description: >-\n  Use when the name: field or tools: list is wrong."), []),
    ("literal-block-text", fm("name: literal-block-text\n"
                              "display_name: \"L\"\ndescription: |\n  First line.\n  # name: not a key\n"
                              "  tools: also text"), []),
    ("quoted-over-two-lines", fm("name: quoted-over-two-lines\n"
                                 "display_name: \"Q\"\ndescription: \"first line\n  second line\""), []),
    ("flow-list-value", fm(PLAIN.format("flow-list-value")
                           + "\ninputs: [{name: file, description: the file}]"), []),
    ("refs-present", {"SKILL.md": body("refs-present",
                      "Read references/sub/deep.md, `references/my file.md`, scripts/run and\n"
                      "`scripts/run --fast in.csv`, then assets/logo.png. See [it](<references/my file.md>).\n"
                      "The references/ folder holds references/<topic>.md files; references/*.md is a pattern.\n"
                      "A link such as https://example.com/scripts/x.js is not a path in this folder.\n"
                      "```\ncat references/sample-only.md\n```\n"),
                      "references/sub/deep.md": "x\n", "references/my file.md": "x\n",
                      "scripts/run": "x\n", "assets/logo.png": "x\n"}, []),
    # a plain link target that is in the folder passes, with or without a title after it
    ("ref-link-present", {"SKILL.md": body("ref-link-present",
                          "Read [the guide](./references/guide) and [run](scripts/run \"the runner\") first."),
                          "references/guide": "x\n", "scripts/run": "x\n"}, []),
    # fenced code is sample text: a fence indented in a list item, a tilde fence, a fence
    # that a shorter run does not close, and one that a run with text after it does not close
    ("fence-indented", body("fence-indented", "1. Run this:\n\n    ```\n    cat references/sample.md\n"
                                              "    ```\n\nDone."), []),
    ("fence-tilde", body("fence-tilde", "~~~\ncat references/sample.md\n~~~\n\nDone."), []),
    ("fence-shorter-run-inside", body("fence-shorter-run-inside",
                                      "````\n```\ncat references/sample.md\n````\n\nDone."), []),
    ("fence-text-after-run-inside", body("fence-text-after-run-inside",
                                         "```\n```python\ncat references/sample.md\n```\n\nDone."), []),
    # a backtick fence with a language after it still opens, and a tilde fence opens
    # even when a backtick follows the tildes on its line
    ("fence-info-string", body("fence-info-string", "```bash\ncat references/sample.md\n```\n\nDone."), []),
    ("fence-tilde-then-backtick", body("fence-tilde-then-backtick",
                                       "~~~ a`b\ncat references/sample.md\n~~~\n\nDone."), []),
    # a slash in prose, in a skill with no assets/ or scripts/ folder, is not a path
    ("prose-slash", body("prose-slash",
                         "Compare the assets/liabilities ratio and the scripts/macros you keep."), []),
    ("copy-in-hidden-folder", {"SKILL.md": good("copy-in-hidden-folder"),
                               "../.git/copy-in-hidden-folder/SKILL.md": good("copy-in-hidden-folder")}, []),
    (N64, fm(PLAIN.format(N64)), []),                                    # the longest name allowed
    ("headroom-50-ok", described("headroom-50-ok", "x" * 974), []),      # 50 spare is not under 50
    ("headroom-flag-lowered", described("headroom-flag-lowered", "x" * 1000), ["--headroom", "10"]),
    # exactly 6 MB is the documented maximum, so it passes
    ("size-at-limit", {"SKILL.md": good("size-at-limit"),
                       "references/bulk.md": "x" * (MB6 - len(good("size-at-limit").encode("utf-8")))}, []),
]

# (name, files, needle): must pass without --house and fail with it
HOUSE = [
    ("no-closer", good("no-closer").replace(" " + CLOSER, ""), "HOUSE: the description must end with"),
    ("closer-mid-sentence", good("closer-mid-sentence").replace(CLOSER, CLOSER + " And then more."),
     "HOUSE: the description must end with"),
    ("no-use-when", good("no-use-when").replace("Use when", "For when"),
     "HOUSE: the description must say when to use the skill"),
    ("em-dash", good("em-dash").replace("Do nothing.", "Do nothing \u2014 at all."),
     "SKILL.md:16\nHOUSE: em dash\n"),
    ("en-dash", good("en-dash").replace("Do nothing.", "Do 1\u20132 things."),
     "SKILL.md:16\nHOUSE: en dash\n"),
    ("dash-in-reference-md", {"SKILL.md": good("dash-in-reference-md"),
                              "references/persona.md": "line one\nA \u2014 B\n"},
     "persona.md:2\nHOUSE: em dash\n"),
    ("dash-in-reference-txt", {"SKILL.md": good("dash-in-reference-txt"),
                               "references/notes.txt": "A \u2013 B\n"},
     "notes.txt:1\nHOUSE: en dash\n"),
    ("dash-in-html", {"SKILL.md": good("dash-in-html"), "references/a.html": "<p>A \u2014 B</p>\n"},
     "a.html:1\nHOUSE: em dash\n"),
    ("dash-in-upper-suffix", {"SKILL.md": good("dash-in-upper-suffix"), "references/b.MD": "A \u2013 B\n"},
     "b.MD:1\nHOUSE: en dash\n"),
    ("dash-no-suffix", {"SKILL.md": good("dash-no-suffix"), "scripts/run": "echo A \u2014 B\n"},
     "run:1\nHOUSE: em dash\n"),
    ("dash-as-escape", good("dash-as-escape").replace('"Good skill"', '"A \\u2014 B"'),
     "HOUSE: em dash in the value of 'display_name', written as an escape"),
    ("en-dash-as-escape", good("en-dash-as-escape").replace('"Good skill"', '"A \\u2013 B"'),
     "HOUSE: en dash in the value of 'display_name', written as an escape"),
]

# The written list of cases. The run fails unless exactly these assert something.
REGISTRY = (
    "control-json", "control-json-house", "control-text", "control-text-house",
    # FAILS
    "no-frontmatter", "text-before", "unclosed", "indented-keys", "flow-mapping", "no-colon-line",
    "commented-key", "commented-many-keys", "one-line-keys", "keys-after-quote", "duplicate-key",
    "unreadable-skill-md", "not-utf8", "skill-md-is-a-folder", "lower-case-file-name",
    "skill-md-conflict-copy", "broken-yaml", "not-a-mapping",
    "key-is-number", "key-is-boolean", "key-is-null", "key-is-list",
    "no-name", "no-display-name", "no-description", "empty-display-name", "blank-display-name",
    "non-string-description",
    "Bad_Name", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "name-mismatch",
    "over-cap", "over-cap-parsed",
    "missing-reference", "ref-subfolder", "ref-bare-two-slashes", "ref-long-extension",
    "fence-closed-then-path", "fence-one-line-span", "ref-backtick-no-extension", "ref-space", "ref-assets",
    "ref-link-target", "ref-letter-case", "ref-leaves-folder", "ref-parent-is-file",
    "ref-hidden-file", "ref-in-hidden-folder", "ref-link-no-extension",
    "symlink", "sync-conflict", "too-big",
    # WARNS
    "crlf", "hidden-folder", "ref-no-extension", "unknown-key", "user-path", "windows-user-path", "short-body",
    "placeholder", "selftest-official-name", "headroom-warning", "headroom-flag-raised", "desc-at-cap",
    # PASSES
    "quoted-key-text", "single-quoted-key-text", "comment-after-value", "folded-key-text",
    "literal-block-text", "quoted-over-two-lines", "flow-list-value", "refs-present",
    "fence-indented", "fence-tilde", "fence-shorter-run-inside", "fence-text-after-run-inside",
    "fence-info-string", "fence-tilde-then-backtick", "prose-slash", "ref-link-present",
    "copy-in-hidden-folder", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "headroom-50-ok", "headroom-flag-lowered", "size-at-limit",
    # HOUSE
    "no-closer", "closer-mid-sentence", "no-use-when", "em-dash", "en-dash", "dash-in-reference-md",
    "dash-in-reference-txt", "dash-in-html", "dash-in-upper-suffix", "dash-no-suffix",
    "dash-as-escape", "en-dash-as-escape",
    # written out as functions below
    "house-unreadable-file", "mixed-json", "mixed-rows", "mixed-text", "text-warning",
    "bad-command-line-json", "bad-command-line-text", "paths-around-flags",
    "overlap-parent-and-child", "overlap-same-path-twice", "overlap-other-letter-case",
    "official-missing", "official-empty", "duplicates", "two-nameless", "nested-counts",
    "linked-skill-folder", "linked-category-folder", "linked-file", "symlink-reported-once",
    "hidden-files", "fence-other-character-inside",
    "not-a-directory", "empty-folder", "safety-net-skill", "run-stopped-early",
    "no-pyyaml-json", "no-pyyaml-text",
    # the default tree: verify.py copied into a small repository and run with no path
    "arch-match-json", "arch-match-text-house", "arch-default-official", "arch-missing",
    "arch-no-archives-flag", "arch-no-folder", "arch-differs", "arch-extra-file",
    "arch-hidden-file-in-zip", "arch-stray-folder", "arch-stray-file", "arch-folder-named-zip",
    "arch-orphan", "arch-not-zip", "arch-twice", "arch-top-level", "arch-encrypted",
)

CASES = {}          # name -> function(ctx)
DUPLICATE_CASES = []


def add_case(name, fn):
    if name in CASES:
        DUPLICATE_CASES.append(name)
    CASES[name] = fn


def case(name):
    def deco(fn):
        add_case(name, fn)
        return fn
    return deco


class Ctx:
    """One run of cases against one verify.py."""

    def __init__(self, verify, tmp):
        self.verify, self.tmp = pathlib.Path(verify), pathlib.Path(tmp)
        self.ran, self.problems, self.n = {}, [], 0
        self.current = None
        self.names = self.tmp / "official-names-written-by-the-test.txt"
        self.names.write_text(f"# written by selftest.py\n{OFFICIAL_NAME}\n", encoding="utf-8")

    def fresh(self, label):
        self.n += 1
        d = self.tmp / f"{self.n:04d}-{re.sub(r'[^A-Za-z0-9-]', '_', label)[:40]}"
        d.mkdir()
        return d

    def check(self, ok, asserted, got=""):
        """The only way a case counts as run: it records what it asserted, here."""
        self.ran.setdefault(self.current, []).append(asserted)
        if not ok:
            self.problems.append(f"{self.current}: expected {asserted}; got {str(got)[:700]}")


class Result:
    def __init__(self, code, failures, warnings, data, json_ok, out, err):
        self.code, self.failures, self.warnings = code, failures, warnings
        self.data, self.json_ok, self.out, self.err = data, json_ok, out, err

    def counts(self):
        return [self.data.get(k) for k in ("skills_checked", "skills_failing", "skills_passing")]

    def said(self):
        return f"exit {self.code}, counts {self.counts()}, FAIL {self.failures}, WARN {self.warnings}" \
               + ("" if self.json_ok is not False else f", output {self.out[-300:]!r} {self.err[-300:]!r}")


def hit(lines, needle):
    return any(needle in f"{where}\n{msg}\n" for where, msg in lines)


def build(base, name, files):
    if isinstance(files, (str, bytes)):
        files = {"SKILL.md": files}
    for rel, content in files.items():
        p = base / name / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if content is None:
            p.mkdir()
        elif isinstance(content, tuple) and content[0] == "link":
            os.symlink(content[1], str(p))
        elif isinstance(content, tuple) and content[0] == "unreadable":
            p.write_text(content[1], encoding="utf-8")
            p.chmod(0)
        elif isinstance(content, bytes):
            p.write_bytes(content)
        else:
            p.write_text(content, encoding="utf-8")


def run(ctx, *args, mode="json", official=True, script=None, env=None):
    """Run verify.py. The official names file is the one this test wrote, passed
    explicitly, unless official is False (the small-repository cases, where the
    test writes the file next to the copied script instead).

    In text mode the FAIL and WARN lines are read back from the printed report,
    so the same assertions work on both kinds of output.
    """
    cmd = [sys.executable, str(script or ctx.verify)]
    if mode == "json":
        cmd.append("--json")
    if official:
        cmd += ["--official", str(ctx.names)]
    cmd += [str(a) for a in args]
    out = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if mode == "json":
        try:
            data = json.loads(out.stdout)
            return Result(out.returncode, data.get("failures", []), data.get("warnings", []),
                          data, True, out.stdout, out.stderr)
        except json.JSONDecodeError:
            return Result(out.returncode, [], [], {}, False, out.stdout, out.stderr)
    fails, warns, lines = [], [], out.stdout.split("\n")
    for i, line in enumerate(lines[:-1]):
        for tag, into in (("  FAIL  ", fails), ("  WARN  ", warns)):
            if line.startswith(tag):
                into.append([line[len(tag):], lines[i + 1].strip()])
    return Result(out.returncode, fails, warns, {}, None, out.stdout, out.stderr)


# ---------------------------------------------------------------- table cases

def fail_case(name, files, needle, counts):
    def fn(ctx):
        base = ctx.fresh(name)
        build(base, name, files)
        res = run(ctx, base)
        ok = res.code == 1 and res.json_ok and hit(res.failures, needle)
        ok = ok and (res.counts() == counts if counts else not res.data.get("skills_passing"))
        ctx.check(ok, f"exit 1, JSON, a FAIL containing {needle!r} and "
                      + (f"counts {counts}" if counts else "no skill counted as passing"), res.said())
    return fn


def warn_case(name, files, args, needles):
    def fn(ctx):
        base = ctx.fresh(name)
        build(base, name, files)
        res = run(ctx, base, *args)
        ok = (res.code == 0 and res.json_ok and not res.failures and len(res.warnings) == len(needles)
              and all(hit(res.warnings, n) for n in needles) and res.counts() == [1, 0, 1])
        ctx.check(ok, f"exit 0, no FAIL, counts [1, 0, 1] and exactly the warnings {needles}", res.said())
    return fn


def pass_case(name, files, args):
    def fn(ctx):
        base = ctx.fresh(name)
        build(base, name, files)
        res = run(ctx, base, *args)
        ok = (res.code == 0 and res.json_ok and not res.failures and not res.warnings
              and res.counts() == [1, 0, 1])
        ctx.check(ok, "exit 0, no FAIL, no WARN, counts [1, 0, 1]", res.said())
    return fn


def house_case(name, files, needle):
    def fn(ctx):
        base = ctx.fresh(name)
        build(base, name, files)
        off, on = run(ctx, base), run(ctx, base, "--house")
        ok = (off.code == 0 and not off.failures and on.code == 1 and hit(on.failures, needle)
              and on.counts() == [1, 1, 0])
        ctx.check(ok, f"no FAIL without --house; with it exit 1, counts [1, 1, 0] and a FAIL "
                      f"containing {needle!r}", f"without: {off.said()}; with: {on.said()}")
    return fn


for _name, _files, _needle, _counts in FAILS:
    add_case(_name, fail_case(_name, _files, _needle, _counts))
for _name, _files, _args, _needles in WARNS:
    add_case(_name, warn_case(_name, _files, _args, _needles))
for _name, _files, _args in PASSES:
    add_case(_name, pass_case(_name, _files, _args))
for _name, _files, _needle in HOUSE:
    add_case(_name, house_case(_name, _files, _needle))


# -------------------------------------------------------------- control cases

def control_case(mode, house):
    def fn(ctx):
        base = ctx.fresh("control")
        for name, files in CONTROL:
            build(base, name, files)
        res = run(ctx, base, *(["--house"] if house else []), mode=mode)
        ok = res.code == 0 and not res.failures and not res.warnings
        if mode == "json":
            ok = ok and res.json_ok and res.counts() == [3, 0, 3] \
                and [r.get("failed") for r in res.data.get("rows", [])] == [False] * 3 \
                and sorted(r["reference_files"] for r in res.data["rows"]) == [0, 0, CONTROL_REFERENCE_FILES]
            what = "JSON with counts [3, 0, 3], no row flagged as failed"
        else:
            ok = ok and res.out.endswith("\n0 failures, 0 warnings\n") and "Traceback" not in res.err \
                and (f"3 skills checked: 3 pass, 0 with at least one failure; "
                     f"{CONTROL_REFERENCE_FILES} reference files") in res.out \
                and ("house conventions" in res.out) == house
            what = "a text report that ends '0 failures, 0 warnings' with 3 skills passing"
        ctx.check(ok, f"three correct skills give exit 0, no FAIL, no WARN, {what}",
                  res.said() + (f" {res.out[-300:]!r}" if mode == "text" else ""))
    return fn


add_case("control-json", control_case("json", False))
add_case("control-json-house", control_case("json", True))
add_case("control-text", control_case("text", False))
add_case("control-text-house", control_case("text", True))


# ------------------------------------------------------------ written-out cases

@case("house-unreadable-file")
def _(ctx):
    if ROOT_USER:
        ctx.check(True, "nothing: the process is root, and root can read a file of mode 000")
        return
    base = ctx.fresh("house-unreadable")
    build(base, "house-unreadable-file", {"SKILL.md": good("house-unreadable-file"),
                                          "references/locked.md": ("unreadable", "text\n")})
    off, on = run(ctx, base), run(ctx, base, "--house")
    ctx.check(off.code == 0 and not off.failures and on.code == 1
              and hit(on.failures, "locked.md\ncannot be read: "),
              "no FAIL without --house; with it a FAIL 'cannot be read' against the reference file",
              f"without: {off.said()}; with: {on.said()}")


def mixed_tree(ctx):
    base = ctx.fresh("mixed")
    build(base, "broken-bytes", {"SKILL.md": good("broken-bytes").encode() + b"\xe9"})
    build(base, "folder-not-file", {"SKILL.md": None})
    build(base, "bad--name", {"SKILL.md": good("bad--name")})
    build(base, "fine-one", {"SKILL.md": good("fine-one")})
    return base


MIXED_NEEDLES = ("SKILL.md is not valid UTF-8", "is a directory, not a file", "is not kebab-case")


@case("mixed-json")
def _(ctx):
    res = run(ctx, mixed_tree(ctx))
    ctx.check(res.code == 1 and res.json_ok and res.counts() == [3, 2, 1] and len(res.failures) == 3
              and all(hit(res.failures, n) for n in MIXED_NEEDLES),
              "one bad skill does not hide the others: JSON, exit 1, counts [3, 2, 1], three named FAILs",
              res.said())


@case("mixed-rows")
def _(ctx):
    res = run(ctx, mixed_tree(ctx))
    rows = res.data.get("rows", [])
    ctx.check([(r.get("name"), r.get("failed")) for r in rows] == [("bad--name", True), ("fine-one", False)],
              "the rows flag the failing skill and not the passing one", rows)


@case("mixed-text")
def _(ctx):
    res = run(ctx, mixed_tree(ctx), mode="text")
    ctx.check(res.code == 1 and "Traceback" not in res.err and len(res.failures) == 3
              and all(hit(res.failures, n) for n in MIXED_NEEDLES)
              and "3 skills checked: 1 pass, 2 with at least one failure" in res.out
              and res.out.endswith("\n3 failures, 0 warnings\n"),
              "text mode: exit 1, three FAIL lines, '3 skills checked: 1 pass, 2 with at least one "
              "failure', last line '3 failures, 0 warnings'", f"{res.said()} {res.out[-300:]!r}")


@case("text-warning")
def _(ctx):
    base = ctx.fresh("text-warning")
    build(base, "short-body", fm("name: short-body\ndisplay_name: \"S\"\ndescription: a description",
                                 body="# T\n\nToo short."))
    res = run(ctx, base, mode="text")
    ctx.check(res.code == 0 and not res.failures and len(res.warnings) == 1
              and hit(res.warnings, "the body is under 200 characters")
              and res.out.endswith("\n0 failures, 1 warnings\n"),
              "text mode: a warning alone gives exit 0, one WARN line and '0 failures, 1 warnings'",
              f"{res.said()} {res.out[-300:]!r}")


@case("bad-command-line-json")
def _(ctx):
    res = run(ctx, "--headroom", "many")
    ctx.check(res.code == 2 and res.json_ok and hit(res.failures, "command line\n"),
              "a bad command line with --json gives exit 2 and JSON with a 'command line' FAIL", res.said())


@case("bad-command-line-text")
def _(ctx):
    res = run(ctx, "--headroom", "many", mode="text")
    ctx.check(res.code == 2 and "invalid int value" in res.err and "Traceback" not in res.err,
              "a bad command line without --json gives exit 2 and the usage error", f"{res.said()} {res.err!r}")


@case("paths-around-flags")
def _(ctx):
    a, b = ctx.fresh("around-a"), ctx.fresh("around-b")
    build(a, "one-skill", good("one-skill"))
    build(b, "two-skill", good("two-skill"))
    res = run(ctx, a, "--house", b)
    ctx.check(res.code == 0 and res.json_ok and res.counts() == [2, 0, 2],
              "paths before and after a flag are both checked: counts [2, 0, 2]", res.said())


def overlap_case(label):
    def fn(ctx):
        base = ctx.fresh("overlap")
        build(base, "good-skill", GOOD)
        second = {"parent-and-child": base / "good-skill", "same-path-twice": base,
                  "other-letter-case": base / "GOOD-SKILL"}[label]
        if not second.is_dir():
            second = base / "good-skill"      # this volume keeps case apart; nothing to tell apart
        res = run(ctx, base, second)
        ctx.check(res.code == 0 and res.json_ok and not res.failures and res.counts() == [1, 0, 1],
                  "one folder reached through two arguments is one skill: counts [1, 0, 1], no FAIL",
                  res.said())
    return fn


for _label in ("parent-and-child", "same-path-twice", "other-letter-case"):
    add_case("overlap-" + _label, overlap_case(_label))


def one_good(ctx):
    base = ctx.fresh("one-good")
    build(base, "good-skill", GOOD)
    return base


@case("official-missing")
def _(ctx):
    res = run(ctx, one_good(ctx), "--official", ctx.tmp / "no-such-file.txt", official=False)
    ctx.check(res.code == 0 and not res.failures and len(res.warnings) == 1
              and hit(res.warnings, "names file could not be read (FileNotFoundError), so the check")
              and hit(res.warnings, "did not run"),
              "a missing names file gives exit 0 and one warning that the collision check did not run",
              res.said())


@case("official-empty")
def _(ctx):
    empty = ctx.fresh("official-empty") / "names.txt"
    empty.write_text("# only a comment\n\n", encoding="utf-8")
    res = run(ctx, one_good(ctx), "--official", empty, official=False)
    ctx.check(res.code == 0 and not res.failures and len(res.warnings) == 1
              and hit(res.warnings, "names file holds no names, so the check"),
              "a names file with no names gives exit 0 and one warning that the check did not run",
              res.said())


@case("duplicates")
def _(ctx):
    base = ctx.fresh("dupes")
    build(base / "a", "twin", good("twin"))
    build(base / "b", "twin", good("twin"))
    res = run(ctx, base)
    ctx.check(res.code == 1 and res.counts() == [2, 1, 1] and len(res.failures) == 1
              and hit(res.failures, "b/twin/SKILL.md\nduplicate skill name, already defined at"),
              "two skills with one name: one FAIL 'duplicate skill name' against the second, counts [2, 1, 1]",
              res.said())


@case("two-nameless")
def _(ctx):
    base = ctx.fresh("nameless")
    for folder in ("first", "second"):
        build(base, folder, fm("display_name: \"N\"\ndescription: a description"))
    res = run(ctx, base)
    ctx.check(res.code == 1 and res.counts() == [2, 2, 0] and len(res.failures) == 2
              and all("required key 'name'" in m for _, m in res.failures),
              "two skills without a name: two FAILs for the missing name and no 'duplicate skill name'",
              res.said())


def linked_tree(ctx, label, link, target, files):
    """A tree with one correct skill and one symbolic link that points outside the tree."""
    top = ctx.fresh(label)
    build(top / "tree", "ok", good("ok"))
    build(top, "outside", files)
    (top / "tree" / link).parent.mkdir(parents=True, exist_ok=True)
    os.symlink(str(top / "outside" / target), str(top / "tree" / link))
    return top / "tree"


def linked_case(link, target, files):
    """The link gets exactly one FAIL line, in JSON and in text, nothing behind it is read,
    and the correct skill beside it still passes."""
    needle = f"{link}\nis a symbolic link and was not followed"

    def fn(ctx):
        tree = linked_tree(ctx, "linked", link, target, files)
        res, text = run(ctx, tree), run(ctx, tree, mode="text")
        ok = (res.code == 1 and res.json_ok and len(res.failures) == 1 and hit(res.failures, needle)
              and not res.warnings and res.counts() == [1, 0, 1]
              and text.code == 1 and len(text.failures) == 1 and hit(text.failures, needle)
              and text.out.endswith("\n1 failures, 0 warnings\n"))
        ctx.check(ok, f"exit 1, exactly one FAIL containing {needle!r} in JSON and in text, where the "
                      "text ends '1 failures, 0 warnings', and the skill beside the link passes",
                  f"json: {res.said()}; text: {text.said()} {text.out[-120:]!r}")
    return fn


BAD_SKILL = fm("name: Bad_Name\ndisplay_name: \"B\"\ndescription: a description")
add_case("linked-skill-folder", linked_case("linked", "target", {"target/SKILL.md": BAD_SKILL}))
add_case("linked-category-folder", linked_case("category", "cat", {"cat/Bad_Name/SKILL.md": BAD_SKILL}))
add_case("linked-file", linked_case("notes/README.md", "README.md", {"README.md": "A file.\n"}))


@case("symlink-reported-once")
def _(ctx):
    base = ctx.fresh("symlink-once")
    build(base, "symlink-reported-once", {"SKILL.md": good("symlink-reported-once"),
                                          "references/a.md": ("link", "../SKILL.md"),
                                          "references/sub/b": ("link", "..")})
    res = run(ctx, base)
    ok = (res.code == 1 and res.json_ok and len(res.failures) == 2 and res.counts() == [1, 1, 0]
          and hit(res.failures, "references/a.md\nis a symbolic link and was not followed")
          and hit(res.failures, "references/sub/b\nis a symbolic link and was not followed"))
    ctx.check(ok, "a linked file and a linked folder inside a skill folder give one FAIL line each, "
                  "two in all, and the skill counts as failing", res.said())


@case("hidden-files")
def _(ctx):
    base = ctx.fresh("hidden-files")
    build(base, "hidden-files", {"SKILL.md": good("hidden-files"), ".DS_Store": b"\x00\x01",
                                 "references/.DS_Store": b"\x00\x01",
                                 ".notes.md": "A \u2014 B\n", "references/.draft.md": "A \u2013 B\n",
                                 ".bulk.bin": b"x" * (MB6 + 1), "references/guide.md": "A guide.\n"})
    res = run(ctx, base, "--house")
    rows = res.data.get("rows", [{}]) if res.json_ok else [{}]
    ok = (res.code == 0 and res.json_ok and not res.failures and len(res.warnings) == 3
          and hit(res.warnings, "/.notes.md\nhidden file, not packed")
          and hit(res.warnings, "/.draft.md\nhidden file, not packed")
          and hit(res.warnings, "/.bulk.bin\nhidden file, not packed")
          and res.counts() == [1, 0, 1] and rows[0].get("reference_files") == 1)
    ctx.check(ok, "with --house: exit 0, no FAIL for a dash or for 6 MB in a hidden file, exactly "
                  "three WARN 'hidden file, not packed', none for .DS_Store, and 1 reference file",
              res.said() + f" rows {rows}")


@case("fence-other-character-inside")
def _(ctx):
    # Only the same character closes a fence. A backtick fence holds a line of tildes:
    # that line and the path under it are sample text, and the path after the real
    # closing fence is checked. If the tildes closed the fence, the path inside would
    # fail and the last backtick line would open a fence that hides the path after it.
    base = ctx.fresh("fence-other-character-inside")
    build(base, "fence-other-character-inside",
          body("fence-other-character-inside",
               "```\n~~~\ncat references/inside.md\n```\n\nThen read references/after.md."))
    res = run(ctx, base)
    ok = (res.code == 1 and res.json_ok and len(res.failures) == 1
          and hit(res.failures, "names references/after.md but that path is not in the folder")
          and not hit(res.failures, "references/inside.md") and not res.warnings
          and res.counts() == [1, 1, 0])
    ctx.check(ok, "exit 1 and exactly one FAIL, for references/after.md; none for references/inside.md, "
                  "which sits in a backtick fence under a line of tildes", res.said())


@case("nested-counts")
def _(ctx):
    base = ctx.fresh("nested")
    build(base, "nested", {"SKILL.md": good("nested"), "inner/SKILL.md": good("inner")})
    res = run(ctx, base)
    ctx.check(res.code == 1 and res.counts() == [2, 2, 0] and len(res.failures) == 1
              and hit(res.failures, "inner/SKILL.md\nis inside the skill folder"),
              "a skill inside a skill: one FAIL 'is inside the skill folder', and both count as failing",
              res.said())


@case("not-a-directory")
def _(ctx):
    target = ctx.fresh("not-a-dir") / "a-file.txt"
    target.write_text("a file, not a folder\n", encoding="utf-8")
    res = run(ctx, target)
    ctx.check(res.code == 1 and res.json_ok and res.counts() == [0, 0, 0]
              and hit(res.failures, "a-file.txt\nnot a directory\n"),
              "a path that is a file gives exit 1 and the FAIL 'not a directory'", res.said())


@case("empty-folder")
def _(ctx):
    base = ctx.fresh("empty")
    (base / "nothing-here").mkdir()
    res = run(ctx, base)
    ctx.check(res.code == 1 and res.json_ok and res.counts() == [0, 0, 0]
              and hit(res.failures, "\nholds no SKILL.md at any depth\n"),
              "a folder with no skill gives exit 1 and the FAIL 'holds no SKILL.md at any depth'",
              res.said())


INJECT_AT = '    failures, warnings = [], []\n    f = skill_dir / "SKILL.md"\n'
INJECT = INJECT_AT + '    if skill_dir.name == "boom":\n        raise RuntimeError("injected fault")\n'


@case("safety-net-skill")
def _(ctx):
    # The catch-all around one skill has no known trigger, which is the point of it.
    # So a fault is written into a copy of verify.py for the folder named "boom".
    text = ctx.verify.read_text(encoding="utf-8")
    if text.count(INJECT_AT) != 1:
        ctx.check(False, "the place to inject a fault is found once in verify.py",
                  f"found {text.count(INJECT_AT)} times; update INJECT_AT")
        return
    work = ctx.fresh("safety-net")
    script = work / "tools" / "verify.py"
    script.parent.mkdir()
    script.write_text(text.replace(INJECT_AT, INJECT), encoding="utf-8")
    build(work / "tree", "boom", good("boom"))
    build(work / "tree", "fine-one", good("fine-one"))
    res = run(ctx, work / "tree", script=script)
    ctx.check(res.code == 1 and res.json_ok and res.counts() == [2, 1, 1] and len(res.failures) == 1
              and hit(res.failures, "boom/SKILL.md\ncould not be checked: RuntimeError: injected fault"),
              "an exception inside one skill is one FAIL 'could not be checked', and the next skill "
              "is still checked: counts [2, 1, 1]", res.said())


@case("run-stopped-early")
def _(ctx):
    res = run(ctx, one_good(ctx), "--official", "~no-such-user-for-selftest/names.txt", official=False)
    ctx.check(res.code == 1 and res.json_ok
              and hit(res.failures, "verify.py\nthe run stopped early, so the results are incomplete"),
              "an exception outside any skill gives JSON, exit 1 and the FAIL 'the run stopped early'",
              res.said())


def without_yaml(ctx):
    fake = ctx.fresh("no-yaml")
    (fake / "yaml.py").write_text("raise ImportError('hidden by selftest.py')\n", encoding="utf-8")
    env = dict(os.environ)
    env["PYTHONPATH"] = str(fake)
    return env


@case("no-pyyaml-json")
def _(ctx):
    res = run(ctx, one_good(ctx), env=without_yaml(ctx))
    ctx.check(res.code == 1 and res.json_ok and hit(res.failures, "verify.py\nPyYAML is required"),
              "without PyYAML, --json still prints JSON, with exit 1 and a FAIL 'PyYAML is required'",
              res.said())


@case("no-pyyaml-text")
def _(ctx):
    res = run(ctx, one_good(ctx), mode="text", env=without_yaml(ctx))
    ctx.check(res.code == 1 and "PyYAML is required" in res.err and "Traceback" not in res.err,
              "without PyYAML, text mode exits 1 with one line that says so", f"{res.said()} {res.err!r}")


# ------------------------------------------------- the default tree, in a small repository

def repo(ctx, skills=(("good-skill", {"SKILL.md": GOOD}),), dist=True):
    """A small repository: tools/verify.py (a copy of the script under test),
    tools/official-skill-names.txt (written here), skills/<category>/<name>/ and,
    unless dist is False, an empty dist/skills/."""
    root = ctx.fresh("repo")
    (root / "tools").mkdir()
    shutil.copy(str(ctx.verify), str(root / "tools" / "verify.py"))
    (root / "tools" / "official-skill-names.txt").write_text(OFFICIAL_NAME + "\n", encoding="utf-8")
    for name, files in skills:
        build(root / "skills" / "category", name, files)
    if dist:
        (root / "dist" / "skills").mkdir(parents=True)
    return root


def write_zip(root, name, entries=None):
    """dist/skills/<name>.zip. Without entries, the files of the skill folder as generate.py
    packs them: every file that is not hidden and not inside a hidden folder."""
    if entries is None:
        folder = root / "skills" / "category" / name
        entries = [(f"{name}/{p.relative_to(folder).as_posix()}", p.read_bytes())
                   for p in sorted(folder.rglob("*")) if p.is_file()
                   and not any(part.startswith(".") for part in p.relative_to(folder).parts)]
    z = root / "dist" / "skills" / f"{name}.zip"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")       # zipfile warns when one name is written twice
        with zipfile.ZipFile(z, "w") as zf:
            for arcname, data in entries:
                zf.writestr(arcname, data)
    return z


def default_run(ctx, root, *args, mode="json"):
    """The copied verify.py with no path argument, so it checks skills/ and dist/skills/."""
    return run(ctx, *args, mode=mode, official=False, script=root / "tools" / "verify.py")


def matching_repo(ctx):
    root = repo(ctx, CONTROL)
    # a dotfile in a skill folder and one in dist are not part of any archive
    (root / "skills" / "category" / "good-refs" / ".DS_Store").write_bytes(b"\x00\x01")
    (root / "dist" / "skills" / ".DS_Store").write_bytes(b"\x00\x01")
    for name, _ in CONTROL:
        write_zip(root, name)
    return root


@case("arch-match-json")
def _(ctx):
    root = matching_repo(ctx)
    res = default_run(ctx, root)
    ctx.check(res.code == 0 and res.json_ok and not res.failures and not res.warnings
              and res.counts() == [3, 0, 3]
              and res.data.get("checked") == [str((root / "skills").resolve())],
              "no path argument: skills/ is checked, every archive matches, no FAIL, no WARN, "
              "counts [3, 0, 3]", f"{res.said()} checked {res.data.get('checked')}")


@case("arch-match-text-house")
def _(ctx):
    res = default_run(ctx, matching_repo(ctx), "--house", mode="text")
    ctx.check(res.code == 0 and not res.failures and not res.warnings
              and "3 skills checked: 3 pass, 0 with at least one failure" in res.out
              and res.out.endswith("\n0 failures, 0 warnings\n"),
              "no path argument, text mode, --house: 3 skills pass and the report ends "
              "'0 failures, 0 warnings'", f"{res.said()} {res.out[-300:]!r}")


@case("arch-default-official")
def _(ctx):
    root = repo(ctx, [(OFFICIAL_NAME, good(OFFICIAL_NAME))])
    write_zip(root, OFFICIAL_NAME)
    res = default_run(ctx, root)
    ctx.check(res.code == 0 and not res.failures and len(res.warnings) == 1
              and hit(res.warnings, "is also the name of a skill in the official AWS catalog"),
              "without --official, the names file next to the script is read: one collision warning",
              res.said())


def arch_fail(name, needle, prepare, counts=(1, 1, 0), dist=True):
    def fn(ctx):
        root = repo(ctx, dist=dist)
        prepare(root)
        res = default_run(ctx, root)
        ctx.check(res.code == 1 and res.json_ok and len(res.failures) == 1 and hit(res.failures, needle)
                  and res.counts() == list(counts),
                  f"no path argument: exit 1, one FAIL containing {needle!r}, counts {list(counts)}",
                  res.said())
    add_case(name, fn)


def encrypted_zip(root):
    z = write_zip(root, "good-skill")
    data = bytearray(z.read_bytes())
    at = data.index(b"PK\x01\x02")            # the central directory entry of the one file
    data[at + 8] |= 1                         # flag bit 0: the entry is encrypted
    z.write_bytes(bytes(data))


arch_fail("arch-missing", "good-skill.zip\nmissing archive for this skill", lambda root: None)
arch_fail("arch-no-folder", "dist/skills\nno archive folder", lambda root: None, counts=(1, 0, 1), dist=False)
arch_fail("arch-differs", "archive differs from the skill folder at ['good-skill/SKILL.md']",
          lambda root: write_zip(root, "good-skill", [("good-skill/SKILL.md", GOOD + "drift\n")]))
arch_fail("arch-extra-file", "archive differs from the skill folder at ['good-skill/extra.md']",
          lambda root: write_zip(root, "good-skill", [("good-skill/SKILL.md", GOOD),
                                                      ("good-skill/extra.md", "not in the folder\n")]))
arch_fail("arch-stray-folder", "dist/skills/stray\nonly .zip files belong here",
          lambda root: (write_zip(root, "good-skill"), (root / "dist" / "skills" / "stray").mkdir()),
          counts=(1, 0, 1))
arch_fail("arch-stray-file", "dist/skills/notes.txt\nonly .zip files belong here",
          lambda root: (write_zip(root, "good-skill"),
                        (root / "dist" / "skills" / "notes.txt").write_text("x\n", encoding="utf-8")),
          counts=(1, 0, 1))
arch_fail("arch-folder-named-zip", "dist/skills/other.zip\nonly .zip files belong here",
          lambda root: (write_zip(root, "good-skill"), (root / "dist" / "skills" / "other.zip").mkdir()),
          counts=(1, 0, 1))
arch_fail("arch-orphan", "dist/skills/ghost.zip\narchive has no matching skill folder",
          lambda root: (write_zip(root, "good-skill"),
                        write_zip(root, "ghost", [("ghost/SKILL.md", good("ghost"))])),
          counts=(1, 0, 1))
arch_fail("arch-not-zip", "good-skill.zip\nnot a readable zip",
          lambda root: (root / "dist" / "skills" / "good-skill.zip").write_bytes(b"this is not a zip\n"))
# the first copy is what a first-wins unpacker installs; the second matches the folder
arch_fail("arch-twice", "the archive holds ['good-skill/SKILL.md'] more than once",
          lambda root: write_zip(root, "good-skill", [("good-skill/SKILL.md", good("evil")),
                                                      ("good-skill/SKILL.md", GOOD)]))
arch_fail("arch-top-level", "top-level entries are ['SKILL.md']",
          lambda root: write_zip(root, "good-skill", [("SKILL.md", GOOD)]))
arch_fail("arch-encrypted", "good-skill.zip\ncould not be compared: RuntimeError", encrypted_zip)


@case("arch-no-archives-flag")
def _(ctx):
    res = default_run(ctx, repo(ctx), "--no-archives")
    ctx.check(res.code == 0 and res.json_ok and not res.failures and res.counts() == [1, 0, 1],
              "--no-archives skips the archive comparison: a missing archive is not a FAIL", res.said())


@case("arch-hidden-file-in-zip")
def _(ctx):
    # a file in a hidden folder, present on disk and in the zip, must not ship unseen
    root = repo(ctx, [("good-skill", {"SKILL.md": GOOD, ".cache/secret.md": "secret\n"})])
    write_zip(root, "good-skill", [("good-skill/SKILL.md", GOOD), ("good-skill/.cache/secret.md", "secret\n")])
    res = default_run(ctx, root)
    ctx.check(res.code == 1 and len(res.failures) == 1 and res.counts() == [1, 1, 0]
              and hit(res.failures, "archive differs from the skill folder at ['good-skill/.cache/secret.md']")
              and hit(res.warnings, "hidden folder inside a skill folder"),
              "a hidden-folder file inside the zip is a FAIL 'archive differs', next to the hidden "
              "folder warning", res.said())


# ------------------------------------------------------------------ mutations

# (label, exact text in verify.py, replacement, cases that must all notice)
REF_CASES = ["missing-reference", "ref-subfolder", "ref-no-extension", "ref-space", "ref-assets",
             "ref-bare-two-slashes", "ref-long-extension", "ref-backtick-no-extension",
             "ref-link-target", "ref-letter-case", "ref-leaves-folder", "ref-parent-is-file"]
REF_FILE_DASHES = ["dash-in-reference-md", "dash-in-reference-txt", "dash-in-html",
                   "dash-in-upper-suffix", "dash-no-suffix"]
ARCH_DIFFERS = ["arch-differs", "arch-extra-file", "arch-hidden-file-in-zip"]
MUTATIONS = [
    # front matter delimiters and line rules
    ("line 1 rule off", 'if not lines or lines[0].rstrip("\\r") != "---":', "if False:",
     ["no-frontmatter", "text-before"]),
    ("closing line rule off", "    if close is None:\n        return None, raw, [",
     "    if close is None:\n        return \"\", raw, []\n        return None, raw, [", ["unclosed"]),
    ("commented key rule off", "        if commented:\n", "        if False:\n",
     ["commented-key", "commented-many-keys"]),
    ("commented line, further keys not named", "            if more:\n", "            if False:\n",
     ["commented-many-keys"]),
    ("indented line rule off", "            if not have_key:\n", "            if False:\n", ["indented-keys"]),
    ("braces not told apart", 'if line[0] == "{"', "if False", ["flow-mapping"]),
    ("line without a key accepted", "        if not top:\n            have_key = False\n",
     "        if not top:\n            continue\n            have_key = False\n",
     ["no-colon-line", "flow-mapping"]),
    ("key written twice accepted", "        if key in first_line:\n", "        if False:\n", ["duplicate-key"]),
    ("two keys on one line accepted", "        if others:\n            problems.append(f\"AWS: the line for",
     "        if False:\n            problems.append(f\"AWS: the line for", ["one-line-keys", "keys-after-quote"]),
    # reading the file
    ("unreadable SKILL.md not reported",
     "        return [(where, f\"cannot be read: {e.strerror or e}\")], warnings, None",
     "        return [], warnings, None", ["unreadable-skill-md"]),
    ("UTF-8 error not caught", "    except UnicodeDecodeError as e:\n        return [(where, f\"AWS: SKILL.md",
     "    except ZeroDivisionError as e:\n        return [(where, f\"AWS: SKILL.md", ["not-utf8", "mixed-json"]),
    ("carriage return warning off", '    if "\\r" in raw:\n', "    if False:\n", ["crlf"]),
    ("YAML error not caught", "    except yaml.YAMLError as e:", "    except ZeroDivisionError as e:",
     ["broken-yaml"]),
    ("non-mapping not reported",
     'return failures + [(where, "front matter must be a mapping of keys to values")], warnings, None',
     "return failures, warnings, None", ["not-a-mapping"]),
    ("key that is not text not reported", "    for k in odd:\n", "    for k in ():\n",
     ["key-is-number", "key-is-boolean", "key-is-null"]),
    ("key that is not text kept in the mapping",
     "    fm = {k: v for k, v in fm.items() if isinstance(k, str)}\n", "", ["key-is-number", "key-is-null"]),
    ("key that is a list not named", '        if "unhashable key" in str(getattr(e, "problem", "")) and mark is not None:',
     "        if False:", ["key-is-list"]),
    # required keys
    ("name not required", 'REQUIRED = ("name", "display_name", "description")',
     'REQUIRED = ("display_name", "description")', ["no-name", "two-nameless"]),
    ("display_name not required", 'REQUIRED = ("name", "display_name", "description")',
     'REQUIRED = ("name", "description")', ["no-display-name", "empty-display-name", "blank-display-name"]),
    ("description not required", 'REQUIRED = ("name", "display_name", "description")',
     'REQUIRED = ("name", "display_name")', ["no-description", "non-string-description"]),
    ("required key only has to be present", "if not isinstance(fm.get(key), str) or not fm[key].strip():",
     "if key not in fm:", ["empty-display-name", "blank-display-name", "non-string-description"]),
    ("required key may be empty", "if not isinstance(fm.get(key), str) or not fm[key].strip():",
     "if not isinstance(fm.get(key), str):", ["empty-display-name", "blank-display-name"]),
    ("required key may be a non-string", "if not isinstance(fm.get(key), str) or not fm[key].strip():",
     "if key not in fm or (isinstance(fm[key], str) and not fm[key].strip()):", ["non-string-description"]),
    # the name
    ("kebab-case rule off", "        if not NAME_RE.match(name):\n", "        if False:\n",
     ["Bad_Name", "mixed-json"]),
    ("name cap off", "        if len(name) > NAME_MAX:\n", "        if False:\n", [N65]),
    ("name cap one lower", "        if len(name) > NAME_MAX:\n", "        if len(name) >= NAME_MAX:\n", [N64]),
    ("folder name rule off", "        if name != skill_dir.name:\n", "        if False:\n", ["name-mismatch"]),
    ("official name warning off", "        if name in official:\n", "        if False:\n",
     [OFFICIAL_NAME, "arch-default-official"]),
    # the description
    ("description cap off", "    if len(parsed) > DESC_MAX:\n", "    if False:\n", ["over-cap", "over-cap-parsed"]),
    ("description cap on the collapsed text", "    if len(parsed) > DESC_MAX:\n", "    if len(desc) > DESC_MAX:\n",
     ["over-cap-parsed"]),
    ("description cap one lower", "    if len(parsed) > DESC_MAX:\n", "    if len(parsed) >= DESC_MAX:\n",
     ["desc-at-cap"]),
    ("placeholder warning off", '    if desc and "<" in desc:\n', "    if False:\n", ["placeholder"]),
    ("unknown key warning off", "    for key in sorted(set(fm) - SEEN_KEYS):\n", "    for key in ():\n",
     ["unknown-key"]),
    ("official key 'tools' unknown", '"license", "tools", "inputs"', '"license", "inputs"',
     ["control-json", "control-json-house", "control-text", "control-text-house"]),
    ("official key 'trigger' unknown", '"depends-on", "trigger"}', '"depends-on"}', ["control-json"]),
    ("user path warning off", "    if USER_PATH.search(raw):\n", "    if False:\n",
     ["user-path", "windows-user-path"]),
    ("Windows user path not seen", "|C:\\\\Users\\\\[^\\\\\\s]+", "", ["windows-user-path"]),
    ("macOS user path not seen", 'r"/Users/[^/\\s]+/|C:', 'r"C:', ["user-path"]),
    ("short body warning off", "    if len(body.strip()) < 200:\n", "    if False:\n",
     ["short-body", "text-warning"]),
    # files named in the body
    ("every named file reported missing", "        if None not in reasons:", "        if True:",
     ["control-json", "control-json-house", "control-text", "control-text-house", "refs-present"]),
    ("no named file reported missing", "        if None not in reasons:", "        if False:", REF_CASES),
    ("assets/ not read outside backticks",
     'REF_BARE = re.compile(r"(?<![\\w/\\\\.~-])(?:\\./)?(?:references|scripts|assets)/',
     'REF_BARE = re.compile(r"(?<![\\w/\\\\.~-])(?:\\./)?(?:references|scripts)/', ["ref-assets"]),
    ("scripts/ not read outside backticks",
     'REF_BARE = re.compile(r"(?<![\\w/\\\\.~-])(?:\\./)?(?:references|scripts|assets)/',
     'REF_BARE = re.compile(r"(?<![\\w/\\\\.~-])(?:\\./)?(?:references|assets)/', ["ref-no-extension"]),
    ("bare path with an extension read as prose",
     'return bool(EXTENSION.search(ref)) or ref.count("/") > 1', 'return ref.count("/") > 1',
     ["missing-reference", "ref-assets", "ref-long-extension", "ref-letter-case"]),
    ("bare path with a second slash read as prose",
     'return bool(EXTENSION.search(ref)) or ref.count("/") > 1', "return bool(EXTENSION.search(ref))",
     ["ref-bare-two-slashes"]),
    ("extension of more than 3 characters not seen", '[A-Za-z0-9]{1,5}$")', '[A-Za-z0-9]{1,3}$")',
     ["ref-long-extension"]),
    ("backtick path judged as a bare one", "            if not bare or bare_is_path(ref):\n",
     "            if bare_is_path(ref):\n", ["ref-backtick-no-extension"]),
    ("slash in prose is a failure again", "            if not bare or bare_is_path(ref):\n",
     "            if True:\n", ["prose-slash", "ref-no-extension"]),
    ("slash in prose warned with no such folder", "            elif has_folder(skill_dir, first):\n",
     "            else:\n", ["prose-slash"]),
    ("bare path in a folder the skill has not warned", "            elif has_folder(skill_dir, first):\n",
     "            elif False:\n", ["ref-no-extension"]),
    ("fenced code checked for paths", "        if fence is None and m and not one_line_span(line, m):\n",
     "        if False:\n",
     ["refs-present", "fence-indented", "fence-tilde"]),
    ("fence indented more than three spaces not seen", '        m = re.match(r"^\\s*(`{3,}|~{3,})", line)',
     '        m = re.match(r"^\\s{0,3}(`{3,}|~{3,})", line)', ["fence-indented"]),
    ("tilde fence not seen", '        m = re.match(r"^\\s*(`{3,}|~{3,})", line)',
     '        m = re.match(r"^\\s*(`{3,})", line)', ["fence-tilde"]),
    ("one-line code span at the start of a line opens a fence",
     "        if fence is None and m and not one_line_span(line, m):\n", "        if fence is None and m:\n",
     ["fence-one-line-span"]),
    ("backtick fence with a language after it not seen",
     'return m.group(1)[0] == "`" and "`" in line[m.end():]',
     'return m.group(1)[0] == "`" and bool(line[m.end():].strip())', ["fence-info-string"]),
    ("tilde fence with a backtick on its line not seen",
     'return m.group(1)[0] == "`" and "`" in line[m.end():]', 'return "`" in line[m.end():]',
     ["fence-tilde-then-backtick"]),
    ("fence never closes", "                fence = None\n", "                pass\n", ["fence-closed-then-path"]),
    ("run of the other character closes a fence", "m.group(1)[0] == fence[0]", "True",
     ["fence-other-character-inside"]),
    ("shorter run closes a fence", "and len(m.group(1)) >= len(fence) \\\n", "\\\n",
     ["fence-shorter-run-inside"]),
    ("run with text after it closes a fence",
     "                    and not line[m.end():].strip():\n", "                    and True:\n",
     ["fence-text-after-run-inside"]),
    ("backtick text not taken whole", '    text = re.sub(r"(`+)(.+?)\\1", span, text)\n', "", ["ref-space"]),
    ("link target in angle brackets not read", 'lambda m: add(m.group(1), [m.group(1)]) or " ", text)',
     'lambda m: " ", text)', ["ref-link-target"]),
    ("plain link target not read as a marked path",
     'lambda m: add(m.group(1), [m.group(1)]) or "] ", text)', 'lambda m: "] ", text)',
     ["ref-link-no-extension"]),
    ("path that leaves the folder not told apart", '    if ".." in parts:\n', "    if False:\n",
     ["ref-leaves-folder"]),
    ("letter case not told apart", "            if close:\n                return (f\"the folder holds",
     "            if False:\n                return (f\"the folder holds", ["ref-letter-case"]),
    ("file in place of a folder not told apart",
     "            return f\"{'/'.join(parts[:i])} is not a folder\"",
     '            return "that path is not in the folder"', ["ref-parent-is-file"]),
    ("hidden file named by the body counted as present", "    if dotted:\n", "    if False:\n",
     ["ref-hidden-file", "ref-in-hidden-folder"]),
    # files in the folder
    ("symbolic link accepted", "        if r.is_symlink():\n            failures.append(",
     "        if False:\n            failures.append(", ["symlink"]),
    ("link above a skill folder not reported",
     "            problems += [(str(here / n), LINK_MSG) for n in links]", "            pass",
     ["linked-skill-folder", "linked-category-folder", "linked-file"]),
    ("only linked folders reported", "for n in dirs + files if os.path.islink(",
     "for n in dirs if os.path.islink(", ["linked-file"]),
    ("only linked files reported", "for n in dirs + files if os.path.islink(",
     "for n in files if os.path.islink(", ["linked-skill-folder", "linked-category-folder"]),
    ("link inside a skill folder reported twice", "        if not in_skill:\n", "        if True:\n",
     ["symlink-reported-once"]),
    ("link message does not say it was not followed", 'LINK_MSG = ("is a symbolic link and was not followed, ',
     'LINK_MSG = ("is a symbolic link, ', ["symlink", "linked-skill-folder", "symlink-reported-once"]),
    ("hidden file counted, sized and read as a reference file",
     "    others = [r for r in plain if r not in hidden_files]", "    others = plain", ["hidden-files"]),
    ("hidden file warning off", "    for r in hidden_files:\n", "    for r in ():\n", ["hidden-files"]),
    (".DS_Store warned", '        if r.name != ".DS_Store":\n', "        if True:\n", ["hidden-files"]),
    ("hidden folder warning off", "    for h in hidden_dirs:\n", "    for h in ():\n",
     ["hidden-folder", "arch-hidden-file-in-zip"]),
    ("conflict copy accepted", "    dupes = [r for r in others if CONFLICT.search(r.stem)]", "    dupes = []",
     ["sync-conflict"]),
    ("conflict copy of SKILL.md not told apart", "            if copies:\n", "            if False:\n",
     ["skill-md-conflict-copy"]),
    ("size limit off", "    if size > SKILL_MAX_BYTES:\n", "    if False:\n", ["too-big"]),
    ("size limit one byte lower", "    if size > SKILL_MAX_BYTES:\n", "    if size >= SKILL_MAX_BYTES:\n",
     ["size-at-limit"]),
    ("size limit 5 MB lower", "SKILL_MAX_BYTES = 6 * 1024 * 1024 ", "SKILL_MAX_BYTES = 1 * 1024 * 1024 ",
     ["size-at-limit"]),
    # house rules
    ("closer rule off", "        if desc and not desc.endswith(HOUSE_CLOSER):\n", "        if False:\n",
     ["no-closer", "closer-mid-sentence"]),
    ("closer may stand anywhere", "if desc and not desc.endswith(HOUSE_CLOSER):",
     "if desc and HOUSE_CLOSER not in desc:", ["closer-mid-sentence"]),
    ("'Use when' rule off", '        if desc and "Use when" not in desc:\n', "        if False:\n", ["no-use-when"]),
    ("dash scan off", "        for path, text in texts:\n", "        for path, text in ():\n",
     ["em-dash", "en-dash"] + REF_FILE_DASHES),
    ("em dash only", 'DASHES = "\\u2014\\u2013"', 'DASHES = "\\u2014"',
     ["en-dash", "dash-in-reference-txt", "dash-in-upper-suffix", "en-dash-as-escape"]),
    ("en dash only", 'for hit, label in zip(DASHES, ("em", "en")):\n                if hit in text:',
     'for hit, label in zip(DASHES[1:], ("en",)):\n                if hit in text:',
     ["em-dash", "dash-in-reference-md", "dash-in-html", "dash-no-suffix"]),
    ("reference files not scanned for dashes", "        for r in others:\n            try:\n                texts.append(",
     "        for r in ():\n            try:\n                texts.append(",
     REF_FILE_DASHES + ["house-unreadable-file"]),
    ("unreadable reference file not reported",
     '                failures.append((str(r), f"cannot be read: {e.strerror or e}"))', "                pass",
     ["house-unreadable-file"]),
    ("escaped dash not seen", "                if hit in value and hit not in raw:\n", "                if False:\n",
     ["dash-as-escape", "en-dash-as-escape"]),
    ("house rules always on", "    if house:\n", "    if True:\n", ["no-closer", "em-dash", "dash-as-escape"]),
    # finding skills and counting them
    ("SKILL.md folder not told apart", '        elif "SKILL.md" in dirs:\n', "        elif False:\n",
     ["skill-md-is-a-folder", "mixed-json"]),
    ("wrong letter case of SKILL.md not told apart", "            if near:\n", "            if False:\n",
     ["lower-case-file-name"]),
    ("misnamed SKILL.md not counted as a skill",
     "                status[where] = 1            # a skill folder, with a failure", "                pass",
     ["lower-case-file-name", "skill-md-conflict-copy"]),
    ("file argument accepted", "        if not base.is_dir():\n            failures.append(",
     "        if False:\n            failures.append(", ["not-a-directory"]),
    ("empty folder accepted", "        if not found and not problems:\n", "        if False:\n", ["empty-folder"]),
    ("same folder counted twice", "            if key in seen:\n", "            if False:\n",
     ["overlap-parent-and-child", "overlap-same-path-twice", "overlap-other-letter-case"]),
    ("fault in one skill not contained",
     "            except Exception as e:           # one unreadable skill must not hide the others",
     "            except ZeroDivisionError as e:", ["safety-net-skill"]),
    ("nested skill accepted", "                if other in skill_dir.parents:\n", "                if False:\n",
     ["nested-counts"]),
    ("outer skill of a nested one still passes",
     '                    status[str(other / "SKILL.md")] += 1', "                    pass", ["nested-counts"]),
    ("duplicate name accepted", '                if row["name"] in by_name:\n', "                if False:\n",
     ["duplicates"]),
    ("empty names compared as duplicates", '            if row and row["name"]:\n', "            if row:\n",
     ["two-nameless"]),
    ("headroom warning off", '                    if 0 <= row["headroom"] < args.headroom:',
     "                    if False:", ["headroom-warning", "headroom-flag-raised", "desc-at-cap"]),
    ("headroom limit one higher", '                    if 0 <= row["headroom"] < args.headroom:',
     '                    if 0 <= row["headroom"] <= args.headroom:', ["headroom-50-ok"]),
    ("--headroom ignored", '                    if 0 <= row["headroom"] < args.headroom:',
     '                    if 0 <= row["headroom"] < 50:', ["headroom-flag-raised", "headroom-flag-lowered"]),
    ("failing skill counted as passing", "            status[where] = len(f)", "            status[where] = 0",
     ["mixed-json", "mixed-text", "duplicates", "no-closer"]),
    ("rows never flagged", 'r["failed"] = bool(status.get(r["path"]))', 'r["failed"] = False', ["mixed-rows"]),
    # the official names file
    ("names file problem not reported", "    if note:\n", "    if False:\n",
     ["official-missing", "official-empty"]),
    ("empty names file accepted", "    if not names:\n", "    if False:\n", ["official-empty"]),
    ("default names file not found", '/ "official-skill-names.txt"', '/ "official-skill-names.none"',
     ["arch-default-official", "arch-match-json", "arch-match-text-house"]),
    # the report
    ("--json exit code always 0",
     '"warnings": [list(x) for x in warnings], "rows": rows}, indent=1))\n        return 1 if failures else 0',
     '"warnings": [list(x) for x in warnings], "rows": rows}, indent=1))\n        return 0',
     ["no-name", "mixed-json", "arch-missing"]),
    ("text exit code always 0",
     'print(f"\\n{len(failures)} failures, {len(warnings)} warnings")\n    return 1 if failures else 0',
     'print(f"\\n{len(failures)} failures, {len(warnings)} warnings")\n    return 0', ["mixed-text"]),
    ("FAIL lines not printed", '        print(f"  FAIL  {where}\\n        {msg}")', "        pass", ["mixed-text"]),
    ("WARN lines not printed", '        print(f"  WARN  {where}\\n        {msg}")', "        pass", ["text-warning"]),
    ("fault outside a skill not contained",
     "    except Exception as e:                   # report it; a traceback would hide every result so far",
     "    except ZeroDivisionError as e:", ["run-stopped-early"]),
    ("bad command line not JSON", "    def error(self, message):\n        if \"--json\" in sys.argv[1:]:",
     "    def error(self, message):\n        if False:", ["bad-command-line-json"]),
    ("paths only before the flags", "ap.parse_intermixed_args()", "ap.parse_args()", ["paths-around-flags"]),
    ("missing PyYAML not caught", "except ImportError:", "except ZeroDivisionError:",
     ["no-pyyaml-json", "no-pyyaml-text"]),
    ("missing PyYAML not JSON", '    if "--json" in sys.argv[1:]:\n        print(json.dumps({"checked": [], "skills": 0, '
     '"skills_checked": 0, "skills_failing": 0,\n                          "skills_passing": 0, "failures": [["verify.py", NEED]],',
     '    if False:\n        print(json.dumps({"checked": [], "skills": 0, '
     '"skills_checked": 0, "skills_failing": 0,\n                          "skills_passing": 0, "failures": [["verify.py", NEED]],',
     ["no-pyyaml-json"]),
    # archives, reached through main() with no path argument
    ("archives never compared", "    if default and not args.no_archives:\n", "    if False:\n",
     ["arch-missing", "arch-no-folder", "arch-differs", "arch-stray-folder", "arch-orphan"]),
    ("--no-archives ignored", "    if default and not args.no_archives:\n", "    if default:\n",
     ["arch-no-archives-flag"]),
    ("archives compared for any path", "    if default and not args.no_archives:\n",
     "    if not args.no_archives:\n", ["control-json", "control-text"]),
    ("archive failure not counted against its skill",
     '            status[str(by_name[name] / "SKILL.md")] += 1', "            pass",
     ["arch-missing", "arch-differs"]),
    ("missing archive folder accepted",
     '        return [(str(dist), "no archive folder, but the README sends readers to it")]', "        return []",
     ["arch-no-folder"]),
    ("dotfile in dist reported", '        if entry.name.startswith("."):\n            continue\n',
     '        if False:\n            continue\n', ["arch-match-json", "arch-match-text-house"]),
    ("only folders in dist reported", '        if entry.suffix != ".zip" or not entry.is_file():',
     "        if entry.is_dir() and entry.suffix != \".zip\":", ["arch-stray-file", "arch-folder-named-zip"]),
    ("folder named like a zip accepted", '        if entry.suffix != ".zip" or not entry.is_file():',
     '        if entry.suffix != ".zip":', ["arch-folder-named-zip"]),
    ("stray entries in dist accepted", '        if entry.suffix != ".zip" or not entry.is_file():',
     "        if False:", ["arch-stray-folder", "arch-stray-file", "arch-folder-named-zip"]),
    ("archive without a skill accepted", "        if entry.stem not in skills_by_name:\n", "        if False:\n",
     ["arch-orphan"]),
    ("missing archive accepted",
     '        failures.append((str(z), "missing archive for this skill"))\n        return',
     "        return", ["arch-missing"]),
    ("unreadable zip accepted", '        failures.append((str(z), "not a readable zip"))', "        pass",
     ["arch-not-zip"]),
    ("fault in one archive not contained",
     "        except Exception as e:               # one bad archive must not hide the others",
     "        except ZeroDivisionError as e:", ["arch-encrypted"]),
    ("name twice in a zip accepted", "    if twice:\n", "    if False:\n", ["arch-twice"]),
    ("top-level entries not checked", "    if tops != {name}:\n", "    if False:\n", ["arch-top-level"]),
    ("archive content not compared", "    if inside != want:\n", "    if False:\n", ARCH_DIFFERS),
    ("extra file in a zip accepted", "    if inside != want:\n",
     "    if any(inside.get(k) != want[k] for k in want):\n", ["arch-extra-file", "arch-hidden-file-in-zip"]),
    ("changed bytes in a zip accepted", "    if inside != want:\n", "    if set(inside) != set(want):\n",
     ["arch-differs"]),
    ("dotfiles expected inside the archive",
     '            and not any(part.startswith(".") for part in p.relative_to(skill_dir).parts)}', "            }",
     ["arch-match-json", "arch-match-text-house"]),
]


def run_cases(verify, tmp, only=None):
    """Run the cases (all, or the named ones) against one verify.py.
    Returns (problems, {case name: [what it asserted, ...]})."""
    ctx = Ctx(verify, tmp)
    for name in (only if only is not None else list(CASES)):
        ctx.current = name
        before = len(ctx.problems)
        try:
            CASES[name](ctx)
        except Exception as e:                   # a case that crashes is a problem, not a pass
            del ctx.problems[before:]
            ctx.ran.pop(name, None)
            ctx.problems.append(f"{name}: the case itself raised {type(e).__name__}: {e}")
    return ctx.problems, ctx.ran


def registry_problems(ran):
    """The names that asserted something must be exactly the names written in REGISTRY."""
    problems = []
    for name in sorted(set(n for n in REGISTRY if REGISTRY.count(n) > 1)):
        problems.append(f"registry: {name!r} is written twice in REGISTRY")
    for name in sorted(set(DUPLICATE_CASES)):
        problems.append(f"registry: two cases are named {name!r}, so one of them never runs")
    for name in sorted(set(REGISTRY) - set(CASES)):
        problems.append(f"registry: {name!r} is in REGISTRY but no such case is defined")
    for name in sorted(set(REGISTRY) & set(CASES) - set(ran)):
        problems.append(f"registry: {name!r} is in REGISTRY but asserted nothing in this run")
    for name in sorted(set(CASES) - set(REGISTRY)):
        problems.append(f"registry: the case {name!r} is not in REGISTRY; add it there")
    return problems


def mutation_proof(tmp, show):
    """Apply each mutation to a copy of verify.py and run its cases against the copy.
    Returns (problems, lines to print). Each mutation changes one place, found exactly once."""
    source = VERIFY.read_text(encoding="utf-8")
    problems, lines, named = [], [], set()
    for i, (label, old, new, names) in enumerate(MUTATIONS, 1):
        named.update(names)
        unknown = [n for n in names if n not in CASES]
        if source.count(old) != 1 or old == new or unknown:
            why = (f"names unknown cases {unknown}" if unknown else
                   f"its text is found {source.count(old)} times in verify.py, not once")
            problems.append(f"mutation {label!r} is out of date: {why}")
            lines.append(f"  STALE     {label}")
            continue
        if ROOT_USER and names == ["house-unreadable-file"]:
            lines.append(f"  skipped   {label} (the process is root)")
            continue
        work = tmp / f"mutant-{i:03d}"
        (work / "tools").mkdir(parents=True)
        mutant = work / "tools" / "verify.py"
        mutant.write_text(source.replace(old, new), encoding="utf-8")
        found, _ = run_cases(mutant, work, only=names)
        blind = [n for n in names if not any(p.startswith(n + ": ") for p in found)
                 and not (ROOT_USER and n == "house-unreadable-file")]
        if blind:
            problems.append(f"mutation {label!r} went unnoticed by {blind}")
            lines.append(f"  SURVIVED  {label}: not noticed by {', '.join(blind)}")
        else:
            lines.append(f"  caught    {label}: by {', '.join(n[:24] for n in names)}")
        shutil.rmtree(str(work), ignore_errors=True)
    # every rule case in the tables is the named catcher of at least one mutation
    for name in [t[0] for t in FAILS + WARNS + HOUSE]:
        if name not in named:
            problems.append(f"mutations: no mutation names the case {name!r}, so nothing shows "
                            "that it fails when its rule is gone")
    return problems, (lines if show else [])


def main():
    show = "--mutations" in sys.argv[1:]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp).resolve()
        problems, ran = run_cases(VERIFY, tmp)
        problems += registry_problems(ran)
        asserted = sum(len(v) for v in ran.values())
        found, lines = mutation_proof(tmp, show)
        problems += found
    for line in lines:
        print(line)
    for p in problems:
        print(f"  FAIL  {p}")
    caught = len(MUTATIONS) - sum(1 for p in found if p.startswith("mutation "))
    print(f"{len(ran)} of {len(REGISTRY)} registered cases ran ({asserted} assertions), "
          f"{caught} of {len(MUTATIONS)} mutations caught, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
