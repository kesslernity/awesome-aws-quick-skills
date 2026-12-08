#!/usr/bin/env python3
"""Generate skills/ and dist/skills/ from the source skill repository.

The skills in this repository are NOT hand written. They are generated from
kesslernity/awesome-copilot-agent-skills, which holds the same SKILL.md files
in a category tree. One text, several repositories, so a correction upstream
reaches AWS Quick on the next run of this script.

What the generator changes, and nothing else:

  1. Front matter. AWS's own packaging checker (package_skill.py in the
     official catalog, read 30 Nov 2026) treats three keys as required:
     name, display_name, description. Upstream carries name and description,
     so display_name is added, taken from the first heading of the body.
  2. Vendor terms. retarget() below, applied to descriptions, bodies (the
     heading that becomes display_name included) and reference files. One
     phrase, outside code. The run stops if the phrase survives anywhere.
  3. Exclusions. A skill whose subject is another runtime's file format is
     left out, and MANIFEST.json says which and why. A clause that sends the
     reader to it (", use <name> instead") is dropped from every text that
     ships, and the run stops if the name is still there after that.
  4. Overrides. overrides/<name>/ can replace a description, patch a body or
     replace a reference file. Empty today. An override that matches nothing
     stops the run, so a typo in a folder or file name cannot hide.
  5. Archives. One zip per skill in dist/skills/, the skill folder as the top
     level entry, because AWS Quick imports a skill from a .zip, a .md or a
     folder, one skill at a time. Stored, not deflated, with pinned
     timestamps, so a rebuild is byte identical on any machine.

    python3 tools/generate.py                     # source: ../awesome-copilot-agent-skills
    python3 tools/generate.py --source PATH
    python3 tools/generate.py --check             # fail if the output would change

What is carried from a source skill folder: SKILL.md and the files directly
under references/. The source README.md is skipped on purpose (it holds the
install notes for another product) and the skips are counted in MANIFEST.json.
Anything else in a source skill folder stops the run with the list of paths,
so no file is ever dropped without a message.

Needs PyYAML: python3 -m pip install pyyaml.
"""
import argparse, hashlib, io, json, os, pathlib, re, subprocess, sys, textwrap, zipfile

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: python3 -m pip install pyyaml")

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "skills"
DIST = ROOT / "dist" / "skills"
OVERRIDES = ROOT / "overrides"
DEFAULT_SOURCE = ROOT.parent / "awesome-copilot-agent-skills"

# The one vendor phrase that is rewritten. STRICT_TERM is what retarget() rewrites:
# the phrase as a whole word, whitespace (one line break included) between the
# two words, an optional article "a" in front. A hyphen on either side makes it a
# compound ("non-declarative agents") that has no mechanical rewrite, so the
# strict pattern leaves it alone and LOOSE_TERM, used for the check after the
# rewrite, catches it and stops the run.
#
# SAME_PARA is one whitespace character that does not start a blank line. A blank
# line ends a paragraph, so words on either side of one are not the phrase: the
# rewrite would otherwise join two paragraphs into one.
#
# The first group of STRICT_TERM takes the spaces in front of the phrase, so that
# retarget() can drop them when the rewrite leaves nothing else on the line before
# a kept line break. Without that a space is left at the end of the line.
#
# LOOSE_TERM is stricter than the rewrite on purpose. Between the two words it
# also accepts the Markdown marks >, * and _, so a phrase wrapped inside a
# blockquote ("declarative" at the end of one quoted line, "> agent" on the next)
# or split by emphasis marks is not rewritten but is still caught, and the run
# stops instead of shipping it. Its word boundaries treat the underscore as a
# mark, not as a letter, so "__declarative__ __agents__" is caught too. A quoted
# line that holds only ">" is not a blank line here: the check stays on the safe
# side and stops, and a person decides.
SAME_PARA = r"(?!\n[^\S\n]*\n)\s"
STRICT_TERM = re.compile(
    r"([ \t]*)(?<![\w-])(?:(a)((?:%s)+))?(declarative)(?:%s)+(agents?)(?![\w-])" % (SAME_PARA, SAME_PARA),
    re.IGNORECASE)
LOOSE_TERM = re.compile(
    r"(?<![^\W_])declarative(?:(?!\n[^\S\n]*\n)[\s>*_])+agents?(?![^\W_])", re.IGNORECASE)
# The fence rule, the same one the checker applies. A fence opens on a line whose
# first characters after the indentation are three or more backticks or three or
# more tildes. The indentation can be any depth, spaces or tabs, because a fence
# nested in a list item sits four or more spaces in and is still code. A run of
# backticks with another backtick after it on the same line is a code span, not a
# fence. It closes
# on the next line that starts, after its indentation, with at least as many of
# the same character and holds nothing after them but spaces. A fence that is
# never closed runs to the end of the file. Nothing inside a fence is rewritten.
FENCE_OPEN = re.compile(r"^[ \t]*(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)((?:(?!\n[ \t]*\n).)+?)(?<!`)\1(?!`)", re.S)

# Written to MANIFEST.json so a reader can see the rule without reading this file.
TERM_MAP = {
    "rule": ("'declarative agent(s)' is rewritten to 'agent(s)'. Matched without regard to case, "
             "with any whitespace between the two words (a line break included), on word "
             "boundaries, outside inline code spans and fenced code blocks. A leading article "
             "'a' becomes 'an'. A capital first letter is kept. Applied to the description, the "
             "body (the heading that becomes display_name included) and the reference files. "
             "The run stops if the phrase is still present outside code after the rewrite."),
    "replacements": {
        "a declarative agent": "an agent",
        "a declarative agents": "an agents",
        "declarative agents": "agents",
        "declarative agent": "agent",
    },
}

# name -> reason. Recorded in MANIFEST.json so an absence is never silent.
EXCLUDE = {
    "skill-file-reviewer": (
        "Its subject is the skill file format itself, and its rule set describes another "
        "runtime (exactly two front matter keys). AWS Quick's checker requires three. A "
        "ported copy would review Quick skills against the wrong rules. It returns when a "
        "Quick rule set has been written and run in the product."
    ),
}

# AWS Quick checks, added 8 Dec 2026 from a review AWS Quick itself wrote of this generator.
# A description that names another vendor's product misleads a Quick user: the run stops,
# unless the skill is about that product as a data source and is listed in QUICK_FOREIGN_OK.
QUICK_FOREIGN = re.compile(r"\b(?:Microsoft 365 Copilot|Copilot Studio|Copilot|Microsoft 365|M365|Power Automate|SharePoint|OneDrive)\b")
QUICK_FOREIGN_OK = {
    "sharepoint-review-sweeper": "Its job is reviewing SharePoint content that AWS Quick can reach through a connector.",
}
QUICK_HEADROOM_WARN = 40       # characters left under DESC_MAX before a warning
QUICK_DISPLAY_MAX = 64         # warn above this display_name length
# Read by hand, skill by skill (8 Dec 2026), not matched by keyword: every skill here works on what
# the user pastes or attaches, and these also read the sources named when AWS Quick can reach them.
# A keyword match would have tagged skills that only mention an email the user pastes.
QUICK_REACH = {
    "commitment-catcher": ["email", "chat", "meeting transcripts"],
    "custom-daily-brief": ["email", "calendar", "chat"],
    "inbox-triage": ["email"],
    "meeting-prep-onepager": ["calendar", "email", "chat"],
    "report-attachment-analyzer": ["email"],
    "news-monitor-digest": ["web search"],
}
# Built to be run again on a cadence without a person in the loop at each step. commitment-catcher
# is left out on purpose: its step 7 waits for the user's typed approval. Whether AWS Quick can run
# a skill inside a routine has not been tried; the README says so.
QUICK_RECURRING = {"custom-daily-brief", "news-monitor-digest", "report-attachment-analyzer"}

# A text that ships must not send its reader to a skill this collection leaves out. The source
# texts say "..., use skill-file-reviewer instead". POINTER is that clause for any excluded name,
# with or without backticks around the name: drop_pointers() removes it. EXCLUDED_NAME is the
# name anywhere else, as a whole word: it has no mechanical rewrite, so the run stops and says where.
_EXCLUDED = "|".join(re.escape(n) for n in sorted(EXCLUDE))
POINTER = re.compile(rf",\s+use\s+`?(?:{_EXCLUDED})`?\s+instead")
EXCLUDED_NAME = re.compile(rf"(?<![a-z0-9-])(?:{_EXCLUDED})(?![a-z0-9-])")

FM_BOUNDARY = re.compile(r"^-{3}\s*$", re.MULTILINE)
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")   # the pattern AWS's package_skill.py enforces
NAME_MAX = 64
DESC_MAX = 1024                                     # Agent Skills specification
ZIP_TIME = (1980, 1, 1, 0, 0, 0)
JUNK = ".DS_Store"                                  # Finder writes it anywhere; never content
# A link to a file inside the repository opens GitHub's page for that file, with one more
# click to get it. This address saves the zip in one click, from any page that quotes the row.
DOWNLOAD_BASE = "https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/"

CATEGORY_TITLES = {
    "customer-support": "Customer support",
    "daily-briefings": "Daily briefings",
    "dashboards-microapps": "Dashboards and micro-apps",
    "data-analytics": "Data and analytics",
    "data-privacy": "Data privacy",
    "email-inbox": "Email and inbox",
    "engineering-document-control": "Engineering document control",
    "engineering-pfd-to-pid": "Engineering, process diagrams (PFD to P&ID)",
    "executive": "Executive office",
    "executive-review": "Executive review",
    "finance": "Finance",
    "hr-people": "HR and people",
    "it-operations": "IT operations",
    "learning-development": "Learning and development",
    "legal-contracts": "Legal and contracts",
    "marketing-communications": "Marketing and communications",
    "meetings": "Meetings",
    "meta-skills": "Working with agents and skills",
    "operations": "Operations",
    "procurement": "Procurement",
    "product-management": "Product management",
    "project-management": "Project management",
    "quality-audit": "Quality and audit",
    "reporting-analysis": "Reporting and analysis",
    "risk-ethics-compliance": "Risk, ethics and compliance",
    "sales-bd": "Sales and business development",
    "security-grc": "Security, governance and risk",
    "trade-compliance": "Trade compliance",
    "writing-communication": "Writing and communication",
}


def code_spans(text):
    """(start, end) offsets of fenced code blocks and inline code spans."""
    spans, masked, pos, fence, fence_start = [], [], 0, None, 0
    for line in text.splitlines(keepends=True):
        m = FENCE_OPEN.match(line)
        if fence is None:
            # a run of backticks opens a fence only when no other backtick follows it on the
            # line: "```x``` is the file." is a code span in ordinary text, and reading it as
            # a fence would treat the rest of the file as code that is never rewritten
            if m and not (m.group(1)[0] == "`" and "`" in line[m.end():]):
                fence, fence_start = m.group(1), pos
        else:
            closing = m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                and not line[m.end():].strip()
            if closing:
                spans.append((fence_start, pos + len(line)))
                fence = None
        pos += len(line)
    if fence is not None:                       # a fence left open runs to the end of the text
        spans.append((fence_start, len(text)))
    # blank the fenced blocks, offsets kept, so their backticks cannot pair with inline ones
    chars = list(text)
    for a, b in spans:
        for i in range(a, b):
            if chars[i] != "\n":
                chars[i] = " "
    for m in INLINE_CODE.finditer("".join(chars)):
        spans.append((m.start(), m.end()))
    return sorted(spans)


def in_code(spans, start, end):
    return any(a < end and start < b for a, b in spans)


def retarget(text):
    """Rewrite the vendor phrase outside code and report which forms fired."""
    spans = code_spans(text)
    fired = []

    def swap(m):
        lead, article, gap, adjective, noun = m.groups()
        start = m.start() + len(lead)           # where the phrase itself begins
        if in_code(spans, start, m.end()):
            return m.group(0)
        fired.append(("a " if article else "") + "declarative " + noun.lower())
        if article:
            head, word = ("An" if article == "A" else "an"), noun
        elif adjective.isupper():
            head, word = "", noun.upper()
        elif adjective[0].isupper():
            head, word = "", noun[0].upper() + noun[1:]
        else:
            head, word = "", noun
        matched = m.group(0)[len(lead):]
        if "\n" not in matched:
            return lead + head + (gap if article else "") + word
        # The phrase was split across lines. Joining it on one line would make the
        # line longer than the author wrapped it, so one line break is kept where
        # the first one stood, followed by the indentation the source had before
        # the next word.
        after_break = matched[matched.index("\n") + 1:]
        next_line = after_break.split("\n")[-1]
        indent = next_line[:len(next_line) - len(next_line.lstrip(" \t"))]
        if article:
            return lead + head + "\n" + indent + word
        # No article: the break would be the first thing in the replacement. When
        # only indentation stands before the phrase on its line, a kept break would
        # leave an empty line, which Markdown reads as a paragraph break, so the
        # word takes the place of the phrase on that line instead.
        line_start = text.rfind("\n", 0, start) + 1
        if not text[line_start:start].strip():
            return lead + word
        # The spaces in front of the phrase are dropped: they would be left at the
        # end of the line, just before the kept break.
        return "\n" + indent + word

    return STRICT_TERM.sub(swap, text), fired


def leftover_hits(text):
    """(line number, phrase) for each vendor phrase left outside code.

    Compounds are included, and so is a phrase with Markdown marks between its
    two words. The line number counts from 1 in the text given and is the line
    the phrase starts on.
    """
    spans = code_spans(text)
    return [(text.count("\n", 0, m.start()) + 1, " ".join(m.group(0).split()))
            for m in LOOSE_TERM.finditer(text)
            if not in_code(spans, m.start(), m.end())]


def leftover_terms(text):
    """Occurrences of the vendor phrase outside code, compounds included."""
    return [phrase for _, phrase in leftover_hits(text)]


def drop_pointers(text):
    """The text without ', use <excluded skill> instead', and how many clauses were dropped."""
    return POINTER.subn("", text)


def decode_text(data):
    """UTF-8 text with line ends normalised to LF, or None when the bytes are not UTF-8."""
    try:
        return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        return None


def split_skill(raw, where):
    parts = FM_BOUNDARY.split(raw, 2)
    if len(parts) < 3 or parts[0].strip():
        sys.exit(f"{where}: no parseable front matter")
    fm = yaml.safe_load(parts[1])
    if not isinstance(fm, dict):
        sys.exit(f"{where}: front matter is not a mapping")
    return fm, parts[2]


def first_heading(body, where):
    """The display name is the body's own first heading, so it is never invented here."""
    for line in body.splitlines():
        if not line.strip():
            continue
        if line.startswith("# ") and line[2:].strip():
            return line[2:].strip()
        break
    sys.exit(f"{where}: the body does not open with a level-one heading, so there is no display name")


def render(name, display_name, description):
    """Three keys, one per line, starting at column 1. Line 1 is exactly '---'.

    The description is a folded block scalar. AWS's own first-party skill
    aws-quick/admin-onboarding-buddy uses the same form, and it lets the
    upstream text keep its double quotes and apostrophes without escaping.
    """
    if '"' in display_name or "\\" in display_name:
        sys.exit(f"{name}: display name {display_name!r} needs escaping, handle it before shipping")
    body = "  " + "\n  ".join(
        textwrap.wrap(description, width=98, break_long_words=False, break_on_hyphens=False)
    )
    return (f"---\nname: {name}\ndisplay_name: \"{display_name}\"\n"
            f"description: >-\n{body}\n---")


def build_zip(name, files):
    """Byte-stable archive: sorted entries, stored, pinned timestamps and modes."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as zf:
        for rel in sorted(files):
            info = zipfile.ZipInfo(f"{name}/{rel}", date_time=ZIP_TIME)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            info.create_system = 3
            zf.writestr(info, files[rel])
    return buf.getvalue()


def source_state(src):
    """(commit, dirty). The commit is HEAD, or UNKNOWN when there is none.

    dirty is True when git reports uncommitted changes under skills/, which
    means the commit does not contain the text that was generated. It is None
    when git cannot say.
    """
    def git(*argv):
        try:
            out = subprocess.run(["git", "-C", str(src)] + list(argv),
                                 capture_output=True, text=True, timeout=30)
        except Exception:
            return None
        return out.stdout if out.returncode == 0 else None

    # --verify fails on a repository with no commit; without it git prints the word HEAD
    head = (git("rev-parse", "--verify", "HEAD") or "").strip()
    commit = head if re.fullmatch(r"[0-9a-f]{40,64}", head) else "UNKNOWN"
    status = git("status", "--porcelain", "--", "skills")
    dirty = None if status is None else bool(status.strip())
    return commit, dirty


def commit_label(commit, dirty):
    return commit[:12] + (" plus uncommitted changes" if dirty else "")


def fill_markers(text, blocks):
    """Replace the text between <!-- key:start --> and <!-- key:end --> markers.

    Markers, not {{PLACEHOLDER}} tokens. A placeholder is consumed the first time
    it is filled, so the second run has nothing to substitute. Markers survive.
    Returns the new text and the keys found, and writes nothing, so --check can
    compare the result with the file on disk.
    """
    filled = []
    for key, value in blocks.items():
        pat = re.compile(rf"(<!-- {key}:start -->).*?(<!-- {key}:end -->)", re.S)
        if not pat.search(text):
            continue
        text = pat.sub(lambda m: m.group(1) + value + m.group(2), text)
        filled.append(key)
    return text, filled


SENTENCE_END = re.compile(r"\.(?= [A-Z])")


def one_liner(description):
    """The line of the directory table: the first sentence of a description,
    stopped at its first colon.

    The text before " Use when", then its first sentence. A sentence ends at a
    full stop followed by a space and an uppercase letter. A full stop followed
    by a lowercase letter or a digit (v1.2, e.g. for) is not an end. If that
    sentence holds a colon followed by a space, outside brackets, the line
    stops there and is closed with a full stop: what follows a colon in these
    descriptions is the detail of the result. Nothing is ever cut in the middle
    of a phrase, so a reader is never shown a line that breaks off.
    """
    text = description.split(" Use when")[0].strip()
    stop = SENTENCE_END.search(text)
    if stop and stop.start() > 0:
        text = text[:stop.start() + 1]
    depth = 0
    for i, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif ch == ":" and depth == 0 and text[i + 1:i + 2] == " ":
            return text[:i] + "."
    return text if text.endswith(".") else text + "."


def anchor(heading):
    """The address GitHub gives a heading: lower case, punctuation dropped, spaces to hyphens."""
    return "".join(ch for ch in heading.lower() if ch.isalnum() or ch in " -_").replace(" ", "-")


def table_text(text):
    """Text that cannot break a row of a Markdown table."""
    return text.replace("|", "\\|")


def directory_table(records, descriptions):
    """The list of skills in the README, written for the person who will use one.

    An index of the areas of work, then one table per area. A row gives the title
    of the skill as AWS Quick shows it (display_name), linked to the text of the
    skill, then one sentence, then a link that downloads the zip in one click.
    """
    by_cat = {}
    for r in records:
        by_cat.setdefault(r["category"], []).append(r)
    untitled = sorted(set(by_cat) - set(CATEGORY_TITLES))
    if untitled:
        print(f"  note: no title for {', '.join(untitled)}, using the slug")
    cats = sorted(by_cat, key=lambda c: CATEGORY_TITLES.get(c, c))
    titles = {c: f"{CATEGORY_TITLES.get(c, c.replace('-', ' ').capitalize())} ({len(by_cat[c])})" for c in cats}
    lines = ["", "Jump to: " + " · ".join(f"[{titles[c]}](#{anchor(titles[c])})" for c in cats)]
    for cat in cats:
        rows = sorted(by_cat[cat], key=lambda r: r["display_name"].lower())
        lines += ["", f"### {titles[cat]}", "",
                  "| Skill | What it does | Can also read | Download |", "|---|---|---|---|"]
        for r in rows:
            reach = ", ".join(r.get("quick_reach", []))
            if r.get("quick_recurring"):
                reach = (reach + "; " if reach else "") + "built to repeat"
            lines.append(f"| [{table_text(r['display_name'])}](skills/{cat}/{r['name']}/SKILL.md) | "
                         f"{table_text(one_liner(descriptions[r['name']]))} | {reach} | "
                         f"[Download]({DOWNLOAD_BASE}{r['name']}.zip) |")
    return "\n".join(lines) + "\n"


def read_tree(base):
    """Every file under base as bytes. Dot-files count, so a stray one is seen
    and removed. Only .DS_Store is left out: Finder writes it at any time."""
    current = {}
    if base.is_dir():
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name != JUNK:
                current[p.relative_to(base).as_posix()] = p.read_bytes()
    return current


def sync_tree(wanted, current):
    """Touch only what differs. A wipe-and-rebuild on a synced Desktop makes the
    sync daemon spawn '<name> 2.md' conflict copies."""
    added = sorted(set(wanted) - set(current))
    removed = sorted(set(current) - set(wanted))
    changed = sorted(k for k in set(wanted) & set(current) if wanted[k] != current[k])
    return added, removed, changed


def stale_dirs(base, wanted):
    """Directories that hold no wanted file and no file at all except .DS_Store.

    read_tree cannot see them, so without this a left-over folder is never
    reported and never pruned. Only the top of each stale tree is returned.
    """
    keep = set()
    for rel in wanted:
        keep.update(p.as_posix() for p in pathlib.PurePosixPath(rel).parents)
    stale = []
    if base.is_dir():
        for d in sorted(base.rglob("*")):
            if not d.is_dir() or d.is_symlink():
                continue
            rel = d.relative_to(base).as_posix()
            if rel in keep or any(rel.startswith(s + "/") for s in stale):
                continue
            if all(f.name == JUNK for f in d.rglob("*") if not f.is_dir()):
                stale.append(rel)
    return stale


def case_mismatches(base, wanted):
    """(existing, wanted) pairs of paths under base that differ only by case.

    On a case-insensitive volume mkdir(exist_ok=True) reuses the old spelling,
    so a case-only rename upstream would never reach the disk.
    """
    pairs, seen = [], set()
    for rel in sorted(wanted):
        parts = pathlib.PurePosixPath(rel).parts
        for depth in range(1, len(parts) + 1):
            want = "/".join(parts[:depth])
            if want in seen:
                continue
            seen.add(want)
            parent = base.joinpath(*parts[:depth - 1])
            if not parent.is_dir():
                break
            names = os.listdir(parent)
            if parts[depth - 1] in names:
                continue
            twins = [n for n in names if n.lower() == parts[depth - 1].lower()]
            if twins:
                pairs.append(("/".join(parts[:depth - 1] + (twins[0],)), want))
            break       # below a missing or wrongly cased folder there is nothing to compare yet
    return pairs


def fix_case(base, wanted):
    """Rename wrongly cased paths through a temporary name, top level first."""
    done = []
    while True:
        pairs = case_mismatches(base, wanted)
        if not pairs:
            return done
        have, want = pairs[0]
        tmp = (base / want).with_name(f".case-rename-{os.getpid()}.tmp")
        if tmp.exists():
            sys.exit(f"{tmp}: left over from an earlier run, remove it and run again")
        (base / have).rename(tmp)
        tmp.rename(base / want)
        done.append((have, want))


def write_tree(base, wanted, added, removed, changed):
    for rel in removed:
        (base / rel).unlink()
    for rel in added + changed:
        f = base / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(wanted[rel])
    pruned = stale_dirs(base, wanted)
    for rel in pruned:
        for p in sorted((base / rel).rglob("*"), reverse=True):
            if p.is_dir() and not p.is_symlink():
                p.rmdir()
            else:
                p.unlink()
        (base / rel).rmdir()
    return pruned


def paths_under(folder, root):
    """Every file under folder, or the folder itself when it holds none."""
    files = sorted(p for p in folder.rglob("*") if not p.is_dir() and p.name != JUNK)
    if not files:
        return [folder.relative_to(root).as_posix() + "/"]
    return [p.relative_to(root).as_posix() for p in files]


def find_links(base, root):
    """Every symbolic link at or under base, as a path relative to root.

    A link in the source would make the generator read whatever it points at,
    a file outside the repository included, and publish it. So links are only
    listed here, with lstat, and never opened or walked into: os.walk does not
    descend into a linked folder unless asked, and a linked folder is reported
    from the list of folder names.
    """
    links = []
    if base.is_symlink():
        return [base.relative_to(root).as_posix()]
    if not base.is_dir():
        return links
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for entry in dirnames + filenames:
            p = pathlib.Path(dirpath) / entry
            if p.is_symlink():
                links.append(p.relative_to(root).as_posix())
    return sorted(links)


def refuse_links(src):
    """Stop the run when the source skills or the overrides hold a symbolic link."""
    found = [f"{src}/{r}" for r in find_links(src / "skills", src)]
    found += [f"{ROOT}/{r}" for r in find_links(OVERRIDES, ROOT)]
    if found:
        sys.exit("STOP, nothing written. Symbolic links are not carried, because the generator "
                 "would publish whatever a link points at.\n  Replace each link with a real "
                 "file or folder, or remove it:\n" + "\n".join(f"    {p}" for p in found))


def discover(src):
    """Find the source skills and refuse anything the generator would not carry.

    Returns (skills, total, readme_skipped). skills is a list of
    (category, name, folder, reference paths). total is the number of SKILL.md
    files found by a separate walk of the whole tree, at any depth and in any
    letter case, so a skill the main listing cannot see still gets counted.
    Every problem is collected first and printed in one message.
    """
    base = src / "skills"
    problems = []

    independent = []
    for dirpath, dirnames, filenames in os.walk(base):
        for fn in filenames:
            if fn.lower() == "skill.md":
                independent.append((pathlib.Path(dirpath) / fn).relative_to(base).as_posix())
    misplaced = sorted(r for r in independent
                       if len(r.split("/")) != 3 or r.split("/")[-1] != "SKILL.md")
    if misplaced:
        problems.append("skill files that are not exactly at skills/<category>/<name>/SKILL.md:\n"
                        + "\n".join(f"    skills/{r}" for r in misplaced))

    skills, readme_skipped, unexpected, no_skill = [], 0, [], []
    for cat in sorted(base.iterdir()):
        if cat.name == JUNK and cat.is_file():          # the Finder file only: a FOLDER of that name is not junk
            continue
        if not cat.is_dir():
            unexpected.append(cat.relative_to(src).as_posix())
            continue
        if cat.name.startswith("."):
            # a hidden folder is tooling, not a category: carrying it would write a
            # hidden folder into the generated tree
            unexpected += paths_under(cat, src)
            continue
        for folder in sorted(cat.iterdir()):
            if folder.name == JUNK and folder.is_file():
                continue
            if not folder.is_dir():
                unexpected.append(folder.relative_to(src).as_posix())
                continue
            if folder.name.startswith("."):
                unexpected += paths_under(folder, src)
                continue
            names = os.listdir(folder)          # real spelling, also on a case-insensitive volume
            if "SKILL.md" not in names or not (folder / "SKILL.md").is_file():
                no_skill.append(folder.relative_to(src).as_posix() + "/")
                continue
            refs = []
            for entry in sorted(folder.iterdir()):
                if (entry.name == JUNK and entry.is_file()) or entry.name == "SKILL.md":
                    continue
                if entry.name == "README.md" and entry.is_file():
                    readme_skipped += 1
                elif entry.name == "references" and entry.is_dir():
                    for ref in sorted(entry.iterdir()):
                        if ref.name == JUNK and ref.is_file():
                            continue
                        if ref.is_dir():
                            unexpected += paths_under(ref, src)
                        elif ref.is_file() and not ref.name.startswith("."):
                            refs.append(ref)
                        else:
                            unexpected.append(ref.relative_to(src).as_posix())
                elif entry.is_dir():
                    unexpected += paths_under(entry, src)
                else:
                    unexpected.append(entry.relative_to(src).as_posix())
            skills.append((cat.name, folder.name, folder, refs))

    if no_skill:
        problems.append("folders at skills/<category>/<name>/ that hold no SKILL.md:\n"
                        + "\n".join(f"    {r}" for r in no_skill))
    if unexpected:
        problems.append("paths the generator does not carry (it carries SKILL.md and the files "
                        "directly under references/, and skips README.md).\n  Move them, or teach "
                        "the generator to carry them:\n" + "\n".join(f"    {r}" for r in unexpected))
    if problems:
        sys.exit(f"STOP, nothing written. Source {src}:\n  " + "\n  ".join(problems))
    return skills, len(independent), readme_skipped


def check_overrides(generated, reference_names):
    """An override that matches nothing is a correction that never ships, so it stops the run."""
    if not OVERRIDES.is_dir():
        return
    bad = []
    for folder in sorted(OVERRIDES.iterdir()):
        if not folder.is_dir():
            continue                            # overrides/README.md and the like
        if folder.name not in generated:
            bad.append(f"overrides/{folder.name}/ matches no generated skill")
            continue
        for p in sorted(folder.rglob("*")):
            if p.is_dir() or p.name == JUNK:
                continue
            rel = p.relative_to(folder).as_posix()
            if rel in ("description.txt", "patch.json"):
                continue
            if rel.startswith("references/") and rel in reference_names[folder.name]:
                continue
            bad.append(f"overrides/{folder.name}/{rel} is not used: the generator reads "
                       f"description.txt, patch.json and references/<a file the source skill has>")
    if bad:
        sys.exit("STOP, nothing written. Overrides that match nothing:\n  " + "\n  ".join(bad))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=pathlib.Path, default=DEFAULT_SOURCE)
    ap.add_argument("--check", action="store_true",
                    help="write nothing; exit 1 if the tree, the archives, the manifest or "
                         "README.md would change")
    args = ap.parse_args()

    src = args.source.expanduser().resolve()
    if not (src / "skills").is_dir():
        sys.exit(f"source repo not found: {src}/skills")
    refuse_links(src)                           # before any source or override file is read

    found, source_total, readme_skipped = discover(src)

    staged, excluded, leftovers, named, quick_warns = {}, [], [], [], []
    for category, name, folder, refs in found:
        skill_md = folder / "SKILL.md"
        if name in EXCLUDE:
            excluded.append({"name": name, "source": f"skills/{category}/{name}",
                             "reason": EXCLUDE[name]})
            continue
        raw = decode_text(skill_md.read_bytes())
        if raw is None:
            sys.exit(f"{skill_md}: not UTF-8 text")
        fm, body = split_skill(raw, skill_md)
        # lines of the source file that stand before the body, so a leftover in the
        # body can be reported with its line in the source file
        body_first_line = raw[:len(raw) - len(body)].count("\n")

        if set(fm) != {"name", "description"}:
            sys.exit(f"{skill_md}: front matter must hold exactly name and description. "
                     f"Missing: {sorted({'name', 'description'} - set(fm)) or 'none'}. "
                     f"Unexpected: {sorted(str(k) for k in set(fm) - {'name', 'description'}) or 'none'}")
        for key in ("name", "description"):
            value = fm[key]
            if not isinstance(value, str) or not value.strip():
                sys.exit(f"{skill_md}: front matter {key} must be a non-empty string, "
                         f"it is {type(value).__name__} {value!r}")
        if fm["name"] != name:
            sys.exit(f"{skill_md}: front matter name {fm['name']!r} != folder {name!r}")

        desc, d_fired = retarget(" ".join(fm["description"].split()))
        body, b_fired = retarget(body)
        desc, d_dropped = drop_pointers(desc)
        body, b_dropped = drop_pointers(body)
        dropped = d_dropped + b_dropped

        ov = OVERRIDES / name
        overridden = []
        ov_desc = ov / "description.txt"
        if ov_desc.is_file():
            desc = " ".join(ov_desc.read_text(encoding="utf-8").split())
            overridden.append("description")
        ov_patch = ov / "patch.json"
        if ov_patch.is_file():
            # a patch file that is not what the overrides page describes gets a message, not a traceback
            try:
                edits = json.loads(ov_patch.read_text(encoding="utf-8"))
            except (ValueError, UnicodeDecodeError) as e:
                sys.exit(f"STOP, nothing written. overrides/{name}/patch.json is not valid JSON: {e}")
            if not isinstance(edits, list) or not all(
                    isinstance(e, dict) and all(isinstance(e.get(k), str) and e.get(k) for k in ("old", "new", "why"))
                    for e in edits):
                sys.exit(f"STOP, nothing written. overrides/{name}/patch.json must be a list of edits, each "
                         f"with three text values that are not empty: old, new and why")
            for i, edit in enumerate(edits):
                if body.count(edit["old"]) != 1:
                    sys.exit(f"{name}: patch {i} matches {body.count(edit['old'])} times, "
                             f"it must match exactly once. Upstream text changed; update the patch.")
                body = body.replace(edit["old"], edit["new"], 1)
                overridden.append(f"body patch {i}: {edit['why']}")

        display = first_heading(body, skill_md)
        files = {"SKILL.md": (render(name, display, desc) + body).encode("utf-8")}
        texts = {"description": desc, "SKILL.md": body}
        binary = []

        for ref in refs:
            rel = f"references/{ref.name}"
            ov_ref = ov / "references" / ref.name
            if ov_ref.is_file():
                data = ov_ref.read_bytes()
                text = decode_text(data)
                overridden.append(rel)
            else:
                data = ref.read_bytes()
                text = decode_text(data)
                if text is not None:
                    text, r_fired = retarget(text)
                    b_fired += r_fired
                    text, r_dropped = drop_pointers(text)
                    dropped += r_dropped
            if text is None:
                # not UTF-8 (an image, a workbook): carried byte for byte and named in the manifest
                files[rel] = data
                binary.append(rel)
            else:
                files[rel] = text.encode("utf-8")
                texts[rel] = text

        # invariants checked before anything is written
        if not NAME_RE.match(name) or len(name) > NAME_MAX:
            sys.exit(f"{name}: fails the kebab-case name pattern or the {NAME_MAX} character cap")
        if not 1 <= len(desc) <= DESC_MAX:
            sys.exit(f"{name}: description is {len(desc)} characters, the cap is {DESC_MAX}")
        if name in staged:
            sys.exit(f"{name}: two source skills share this name")
        foreign = QUICK_FOREIGN.search(desc)
        if foreign and name not in QUICK_FOREIGN_OK:
            sys.exit(f"{name}: description names {foreign.group(0)!r}, a product AWS Quick does not have. "
                     "Fix it upstream or with an override, or add the skill to QUICK_FOREIGN_OK with a reason")
        if DESC_MAX - len(desc) < QUICK_HEADROOM_WARN:
            quick_warns.append(f"{name}: description has {DESC_MAX - len(desc)} characters left under {DESC_MAX}")
        if len(display) > QUICK_DISPLAY_MAX:
            quick_warns.append(f"{name}: display_name is {len(display)} characters, over {QUICK_DISPLAY_MAX}")
        if "Use when" not in desc:
            quick_warns.append(f"{name}: description has no 'Use when' trigger phrase")
        for rel, text in texts.items():
            for line, hit in leftover_hits(text):
                if rel == "description":
                    where = "description"       # folded to one line, so no line number
                elif rel == "SKILL.md":
                    where = f"SKILL.md line {line + body_first_line}"
                else:
                    where = f"{rel} line {line}"
                leftovers.append(f"{name}: {where}: {hit!r}")
            for m in EXCLUDED_NAME.finditer(text):
                around = " ".join(text[max(0, m.start() - 40):m.end() + 20].split())
                named.append(f"{name}: {rel}: {around!r}")

        archive = build_zip(name, files)
        staged[name] = {
            "category": category,
            "files": files,
            "zip": archive,
            "desc": desc,
            "record": {
                "name": name,
                "display_name": display,
                "source": f"skills/{category}/{name}",
                "category": category,
                "description_chars": len(desc),
                "headroom": DESC_MAX - len(desc),
                "reference_files": sorted(k for k in files if k != "SKILL.md"),
                "binary_reference_files": binary,
                "terms_rewritten": sorted(set(d_fired + b_fired)),
                "quick_reach": QUICK_REACH.get(name, []),
                "quick_recurring": name in QUICK_RECURRING,
                "excluded_pointers_dropped": dropped,
                "overridden": overridden,
                "sha256": hashlib.sha256(files["SKILL.md"]).hexdigest()[:16],
                "zip_sha256": hashlib.sha256(archive).hexdigest()[:16],
            },
        }

    if leftovers:
        sys.exit("STOP, nothing written. The vendor phrase is still present outside code after "
                 "the rewrite.\n  A compound such as 'non-declarative agents', or a phrase with a "
                 "blockquote or emphasis mark between its two words, has no mechanical\n  rewrite: "
                 "fix it upstream or with overrides/<name>/patch.json. A line number is "
                 "the line the phrase starts on.\n  "
                 + "\n  ".join(leftovers))
    if named:
        sys.exit("STOP, nothing written. A skill that is left out of this collection is still named in a "
                 "text that would ship.\n  The clause ', use <name> instead' is dropped by rule. Any other "
                 "mention has no mechanical rewrite: fix it upstream or with an override.\n  "
                 + "\n  ".join(named))
    stale_quick = sorted((set(QUICK_REACH) | QUICK_RECURRING | set(QUICK_FOREIGN_OK)) - set(staged))
    if stale_quick:
        quick_warns.append("QUICK_REACH, QUICK_RECURRING or QUICK_FOREIGN_OK names skills that are "
                           "not generated, so their tags are unused: " + ", ".join(stale_quick))
    stale_exclusions = sorted(set(EXCLUDE) - {e["name"] for e in excluded})
    if stale_exclusions:
        sys.exit("STOP, nothing written. EXCLUDE names skills that are not in the source: "
                 + ", ".join(stale_exclusions))
    if len(staged) + len(excluded) != source_total:
        sys.exit(f"STOP, nothing written. The count does not close: {source_total} SKILL.md files in "
                 f"the source, {len(staged)} generated + {len(excluded)} excluded")
    check_overrides(set(staged), {n: set(s["files"]) for n, s in staged.items()})

    commit, dirty = source_state(src)
    manifest = {
        "generated_from": {
            "repository": "kesslernity/awesome-copilot-agent-skills",
            "commit": commit,
            "dirty": dirty,
        },
        "generator": "tools/generate.py",
        "term_map": TERM_MAP,
        "source_skill_count": source_total,
        "skill_count": len(staged),
        "source_readme_skipped": readme_skipped,
        "excluded": excluded,
        "skills": [staged[n]["record"] for n in sorted(staged)],
    }

    def dump(m):
        return json.dumps(m, indent=1) + "\n"

    wanted = {f"{s['category']}/{n}/{rel}": data
              for n, s in staged.items() for rel, data in s["files"].items()}
    wanted_zip = {f"{n}.zip": s["zip"] for n, s in staged.items()}
    mpath = ROOT / "MANIFEST.json"
    on_disk = mpath.read_text(encoding="utf-8") if mpath.is_file() else None

    # The source commit and its dirty flag are provenance, not content. In --check
    # they are taken from the manifest on disk, so a commit upstream that touches
    # no skill is a note and not a drift.
    notes = []
    if args.check and on_disk is not None:
        try:
            old_from = json.loads(on_disk)["generated_from"]
            old_commit, old_dirty = old_from["commit"], old_from.get("dirty")
        except Exception:
            old_from = None
        if isinstance(old_from, dict) and isinstance(old_commit, str):
            if old_commit != commit:
                notes.append(f"  note: source commit is {commit[:12]}, MANIFEST.json records "
                             f"{old_commit[:12]}. Not a drift by itself.")
            if "dirty" in old_from and old_dirty != dirty:
                notes.append(f"  note: source dirty is {dirty}, MANIFEST.json records {old_dirty}. "
                             f"Not a drift by itself.")
                manifest["generated_from"]["dirty"] = old_dirty
            manifest["generated_from"]["commit"] = old_commit
    manifest_text = dump(manifest)
    manifest_differs = on_disk != manifest_text

    descs = {n: s["desc"] for n, s in staged.items()}
    official_file = ROOT / "tools" / "official-skill-names.txt"
    official = ({l.strip() for l in official_file.read_text(encoding="utf-8").splitlines() if l.strip()}
                if official_file.is_file() else set())
    collisions = sorted(set(staged) & official)
    largest = max((sum(len(d) for d in s["files"].values()), n) for n, s in staged.items())
    tightest = sorted(manifest["skills"], key=lambda r: r["headroom"])[0]
    # The count a reader is shown is a rounded floor ("130+"), never the exact figure: it stays
    # true as skills are added, so no page that quotes it needs a recount. The exact count is in
    # MANIFEST.json, which is data. "%2B" is the plus sign in the badge address.
    floor = len(staged) // 10 * 10
    shown = f"{floor}+" if floor else str(len(staged))       # under ten there is nothing to round to
    blocks = {
        "n-skills": shown,
        "badge-skills": (f"[![Skills](https://img.shields.io/badge/skills-{shown.replace('+', '%2B')}-blue)]"
                         "(skills/)"),
        "n-categories": str(len({r["category"] for r in manifest["skills"]})),
        "n-references": str(sum(len(r["reference_files"]) for r in manifest["skills"])),
        "n-excluded": str(len(excluded)),
        "tightest-headroom": str(tightest["headroom"]),
        "tightest-skill": tightest["name"],
        "source-commit": commit_label(manifest["generated_from"]["commit"],
                                      manifest["generated_from"]["dirty"]),
        "skill-directory": "\n" + directory_table(manifest["skills"], descs),
        # derived, never typed: a figure in prose goes stale the day a skill is added
        "n-official-collisions": str(len(collisions)),
        "official-collisions": ", ".join(f"`{n}`" for n in collisions) or "none",
        "largest-skill": f"`{largest[1]}`, {largest[0] / 1024:.0f} KB",
    }
    readme = ROOT / "README.md"
    readme_now = readme.read_text(encoding="utf-8") if readme.is_file() else None
    readme_new, filled = fill_markers(readme_now, blocks) if readme_now is not None else (None, [])
    readme_differs = readme_new != readme_now

    if args.check:
        current, current_zip = read_tree(OUT), read_tree(DIST)
        added, removed, changed = sync_tree(wanted, current)
        z_added, z_removed, z_changed = sync_tree(wanted_zip, current_zip)
        stale = [f"skills/{d}/" for d in stale_dirs(OUT, wanted)] + \
                [f"dist/skills/{d}/" for d in stale_dirs(DIST, wanted_zip)]
        drift = bool(added or removed or changed or z_added or z_removed or z_changed
                     or stale or manifest_differs or readme_differs)
        for label, items in (("added", added), ("removed", removed), ("changed", changed)):
            for k in items:
                print(f"  {label}: skills/{k}")
        for label, items in (("added", z_added), ("removed", z_removed), ("changed", z_changed)):
            for k in items:
                print(f"  {label}: dist/skills/{k}")
        for k in stale:
            print(f"  stale directory: {k}")
        if manifest_differs:
            print("  changed: MANIFEST.json")
        if readme_differs:
            print("  changed: README.md (a marker value differs from what a run would write)")
        for line in notes:
            print(line)
        print(f"CHECK: {'DRIFT, run tools/generate.py' if drift else 'clean'}")
        return 1 if drift else 0

    renamed = [f"skills/{a} -> skills/{b}" for a, b in fix_case(OUT, wanted)] + \
              [f"dist/skills/{a} -> dist/skills/{b}" for a, b in fix_case(DIST, wanted_zip)]
    current, current_zip = read_tree(OUT), read_tree(DIST)
    added, removed, changed = sync_tree(wanted, current)
    z_added, z_removed, z_changed = sync_tree(wanted_zip, current_zip)
    pruned = [f"skills/{d}/" for d in write_tree(OUT, wanted, added, removed, changed)]
    pruned += [f"dist/skills/{d}/" for d in write_tree(DIST, wanted_zip, z_added, z_removed, z_changed)]
    mpath.write_text(manifest_text, encoding="utf-8")
    if readme_differs:
        readme.write_text(readme_new, encoding="utf-8")

    rewritten = [r["name"] for r in manifest["skills"] if r["terms_rewritten"]]
    over = [r["name"] for r in manifest["skills"] if r["overridden"]]
    tight = sorted((r["headroom"], r["name"]) for r in manifest["skills"])[:3]
    print(f"{len(staged)} skills written to skills/ from {src}")
    print(f"  source commit      {commit[:12]}")
    if dirty:
        print(f"  WARNING: the source has uncommitted changes under skills/. Commit {commit[:12]} "
              f"does not contain the text that was generated. MANIFEST.json records dirty: true.")
    print(f"  source skills      {source_total} ({len(excluded)} excluded: "
          f"{', '.join(e['name'] for e in excluded) or 'none'})")
    print(f"  source READMEs     {readme_skipped} skipped on purpose")
    print(f"  reference files    {sum(len(r['reference_files']) for r in manifest['skills'])}")
    print(f"  term rewrites      {len(rewritten)}: {', '.join(rewritten) or 'none'}")
    pointed = [r["name"] for r in manifest["skills"] if r["excluded_pointers_dropped"]]
    print(f"  pointers dropped   {len(pointed)}: {', '.join(pointed) or 'none'}")
    print(f"  overridden         {len(over)}: {', '.join(over) or 'none'}")
    print(f"  tightest headroom  " + ", ".join(f"{n} ({h} chars)" for h, n in tight))
    for line in renamed:
        print(f"  renamed (letter case only): {line}")
    for line in pruned:
        print(f"  pruned stale directory: {line}")
    print(f"  skills   added {len(added)}  changed {len(changed)}  removed {len(removed)}")
    print(f"  archives added {len(z_added)}  changed {len(z_changed)}  removed {len(z_removed)}")
    print(f"  README markers     {len(filled)} filled")
    # AWS Quick checks: printed on a write run only, after the summary, so --check output
    # stays a list of drift and nothing else.
    for w in quick_warns:
        print(f"  warn: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
