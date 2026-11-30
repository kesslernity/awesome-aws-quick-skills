#!/usr/bin/env python3
"""Verify a tree of AWS Quick skills before anyone uploads one.

Why this exists. AWS's own format reference says a front matter block that is
nearly right does not raise an error: the skill installs with a blank name,
0 tools, and the whole block shown as instruction text. So the check has to
happen before the upload, not after.

Where the rules come from, so nobody mistakes this for the product's parser:

  AWS    rules read from package_skill.py and quick-skill-format.md in
         Amazon-Quick/Amazon-Quick-official-catalog (commit 2d31578, dated
         25 Nov 2026, read 30 Nov 2026) and from the AWS Quick User Guide
         pages "Teach agents with skills" and "Usage limits" (read live
         30 Nov 2026).
  SPEC   limits from the Agent Skills specification, which AWS says Quick
         skills follow.
  HOUSE  conventions of this repository only (--house).

This script has NOT been checked against AWS Quick itself. A pass means the
files meet the published rules, nothing more.

    python3 tools/verify.py                  # checks skills/ and dist/skills/
    python3 tools/verify.py PATH [PATH ...]  # any folder that holds skill folders, at any depth
    python3 tools/verify.py --house
    python3 tools/verify.py --json
    python3 tools/verify.py --official PATH  # another list of official AWS skill names

Exit 1 on any failure. Warnings alone exit 0. A file the checker cannot read
is a FAIL line, not a crash, and with --json the output is always JSON. The
summary counts skills checked, skills with at least one failure and skills
passing; a skill with a failure is never in the passing count.
"""
import argparse, json, os, pathlib, re, sys, unicodedata, urllib.parse, zipfile

try:
    import yaml
except ImportError:
    NEED = "PyYAML is required: python3 -m pip install pyyaml"
    if "--json" in sys.argv[1:]:
        print(json.dumps({"checked": [], "skills": 0, "skills_checked": 0, "skills_failing": 0,
                          "skills_passing": 0, "failures": [["verify.py", NEED]],
                          "warnings": [], "rows": []}, indent=1))
        sys.exit(1)
    sys.exit(NEED)

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NAME_MAX, DESC_MAX = 64, 1024
SKILL_MAX_BYTES = 6 * 1024 * 1024   # "Maximum size of a skill | 6 MB", AWS Quick User Guide, Usage limits, read live 30 Nov 2026
REQUIRED = ("name", "display_name", "description")
# Every key seen in the 171 official skills at commit 2d31578. A key outside
# this set is not proven to be read by anything.
SEEN_KEYS = {"name", "display_name", "icon", "description", "created_date", "last_updated",
             "license", "tools", "inputs", "checksum", "id", "origin", "readme",
             "preferred_model", "scripts", "preferred_thinking", "author", "metadata",
             "depends-on", "trigger"}
KNOWN_KEYS = ("display_name", "description", "icon", "trigger", "tools", "name")
# A front matter key as the AWS reference writes it: first column, then a colon
# followed by a space or the end of the line.
KEY_LINE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:[ \t]+(.*))?$")
BLOCK_SCALAR = re.compile(r"^[|>][0-9+-]*\s*(#.*)?$")   # "description: >-" and the like
REF_START = re.compile(r"^(?:\./)?(?:references|scripts|assets)/\S")
# Outside backticks: not part of a longer path or URL, and ending at white space,
# a quote or a bracket.
REF_BARE = re.compile(r"(?<![\w/\\.~-])(?:\./)?(?:references|scripts|assets)/[^\s`\"'()\[\]|,;]+")
# A file extension at the end of a path: a dot, then 1 to 5 letters or digits.
EXTENSION = re.compile(r"\.[A-Za-z0-9]{1,5}$")
CONFLICT = re.compile(r" \d+(\.[A-Za-z0-9]+)?$")       # "persona 2.md", the sync conflict copy
SKILL_COPY = re.compile(r"^SKILL \d+\.md$", re.I)       # "SKILL 2.md", the same copy of SKILL.md itself
USER_PATH = re.compile(r"/Users/[^/\s]+/|C:\\Users\\[^\\\s]+")
# Said of every symbolic link in the tree, inside a skill folder or above one.
LINK_MSG = ("is a symbolic link and was not followed, so what it points at was not checked; "
            "an archive packs whatever the link points at, which can be outside this tree, "
            "so put a real folder or file here")
HOUSE_CLOSER = "Drafts for human review; never approves, authorises or signs off."
DASHES = "\u2014\u2013"   # em dash, en dash

OFFICIAL = pathlib.Path(__file__).resolve().parent / "official-skill-names.txt"


def official_names(path):
    """Return (names, warning). A file that is missing or unreadable is never read as
    "no official skill has this name": the warning says the check did not run."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        return set(), (str(path), "the official skill names file could not be read "
                                  f"({type(e).__name__}), so the check for a name that collides "
                                  "with an official AWS skill did not run")
    names = {l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")}
    if not names:
        return set(), (str(path), "the official skill names file holds no names, so the check "
                                  "for a name that collides with an official AWS skill did not run")
    return names, None


def front_matter(raw):
    """Return (block, body, problems). The four AWS delimiter and line rules."""
    lines = raw.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        return None, raw, ["AWS: line 1 must be exactly '---' with nothing above it; without it "
                           "Quick installs the skill with a blank name and shows the block as text"]
    close = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r") == "---"), None)
    if close is None:
        return None, raw, ["AWS: no line that is exactly '---' closes the front matter, so the "
                           "block swallows the body"]
    block = [l.rstrip("\r") for l in lines[1:close]]
    problems = line_rules(block)
    return "\n".join(block), "\n".join(lines[close + 1:]), problems


def open_text(value):
    """The part of a value where a second key would stand in the open.

    Text inside quotes, inside a flow collection, after a block scalar marker
    or after a YAML comment sign is content, not structure, so it is left out.
    """
    value = value.strip()
    if not value or value[0] in "[{" or BLOCK_SCALAR.match(value):
        return ""
    if value[0] == '"':
        i = 1
        while i < len(value) and value[i] != '"':
            i += 2 if value[i] == "\\" else 1
        value = value[i + 1:]            # empty when the quote closes on a later line
    elif value[0] == "'":
        i = 1
        while i < len(value):
            if value[i] == "'":
                if value[i + 1:i + 2] == "'":
                    i += 2
                    continue
                break
            i += 1
        value = value[i + 1:]
    return re.split(r"(?:^|\s)#", value, 1)[0]


def keys_in(text, skip=None):
    return sorted(k for k in KNOWN_KEYS if k != skip
                  and re.search(rf"(?<![\w-]){k}\s*:(?=\s|$)", text))


def line_rules(block):
    """The line rules, checked on the text before any YAML parser sees it.

    A YAML parser accepts a block whose keys are all indented, a one-line
    mapping in braces and a key written twice. The AWS format reference asks
    for one key per line, starting in the first column, so those shapes are
    judged here, on the lines themselves.
    """
    problems, bad, first_line = [], [], {}
    in_scalar = have_key = False
    for n, line in enumerate(block, 2):          # line 1 of the file is the opening '---'
        if not line.strip():
            continue
        indented = line[0] in " \t"
        if indented and in_scalar:
            continue                             # text of a folded or literal block
        commented = re.match(r"^\s*#+\s*([A-Za-z_][A-Za-z0-9_-]*)\s*:(.*)$", line)
        if commented:
            msg = (f"AWS: a key is commented out with '#': {line.strip()[:60]!r}; "
                   "Quick sees the key as missing")
            more = keys_in(commented.group(2), commented.group(1))
            if more:
                msg += f"; the line also holds {', '.join(more)}, and keys must be one per line"
            problems.append(msg)
            continue
        if line.lstrip().startswith("#"):
            continue
        if indented:
            if not have_key:
                bad.append((n, line, "it is indented and follows no key"))
            continue
        in_scalar = False
        top = KEY_LINE.match(line.rstrip())
        if not top:
            have_key = False
            why = ("a mapping written in braces is not one key per line" if line[0] == "{"
                   else "it does not start with a key and a colon")
            bad.append((n, line, why))
            continue
        have_key = True
        key, value = top.group(1), top.group(2) or ""
        if key in first_line:
            problems.append(f"AWS: key {key!r} is written twice, on lines {first_line[key]} and "
                            f"{n}; readers disagree on which one counts, so keep one")
        else:
            first_line[key] = n
        in_scalar = bool(BLOCK_SCALAR.match(value.strip()))
        others = keys_in(open_text(value), key)
        if others:
            problems.append(f"AWS: the line for {key!r} also holds "
                            f"{', '.join(others)}; keys must be one per line")
    if bad:
        n, line, why = bad[0]
        also = f" (and {len(bad) - 1} more lines)" if len(bad) > 1 else ""
        problems.append(f"AWS: front matter must hold one key per line, starting in the first "
                        f"column; line {n} breaks that{also}: {why}: {line.strip()[:60]!r}")
    return problems


def strings_in(value, key=""):
    """Every (key path, string) inside a parsed front matter value."""
    if isinstance(value, str):
        yield key, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings_in(v, f"{key}.{k}" if key else str(k))
            if isinstance(k, str):
                yield f"{key} (a key name)" if key else "a key name", k
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from strings_in(v, key)


def without_fences(body):
    """The body with fenced code blocks blanked. A path inside a fence is sample text.

    The fence rule, the same one the generator uses: a fence opens on a line whose
    first non-space characters are three or more backticks or three or more tildes,
    at any indentation, so a fence indented inside a list item counts. A run of
    backticks opens a fence only when no other backtick follows it on that line:
    "```references/x.md``` is the file." is a code span in ordinary text, and to read
    it as a fence would leave the rest of the body unchecked. It closes on the next
    line whose first non-space characters are at least as many of the same
    character, with nothing after them but spaces.
    """
    # The closing test reads three things, each on its own: the run is of the same
    # character as the opening one, it is at least as long, and only spaces follow it.
    # A line of tildes inside a backtick fence fails the first and is sample text.
    def one_line_span(line, m):
        return m.group(1)[0] == "`" and "`" in line[m.end():]

    out, fence = [], None
    for line in body.split("\n"):
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence is None and m and not one_line_span(line, m):
            fence = m.group(1)
            out.append("")
        elif fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                    and not line[m.end():].strip():
                fence = None
            out.append("")
        else:
            out.append(line)
    return "\n".join(out)


def tidy_ref(text):
    """A mention as a path: no './', no '#anchor', no percent escapes, no closing punctuation."""
    text = text.strip()
    if text.startswith("./"):
        text = text[2:]
    text = text.split("#", 1)[0]
    if "%" in text:
        text = urllib.parse.unquote(text)
    return text.rstrip(".,;:!?").rstrip("/")


def mentioned_paths(body):
    """Paths the body names under references/, scripts/ or assets/, outside fenced code.

    Returns a list of (mention, (readings, bare)). Text in backticks is taken whole,
    so a file name with spaces is found. It is also read up to its first space, since
    `scripts/run.py --fast` is a command and its path is the first word. Outside
    backticks a path ends at white space or a bracket. A mention with a placeholder
    or a wildcard in it (<name>, {name}, *) is a pattern, not a path, and is skipped.

    bare is True when the mention stands in running text: not in backticks, not a
    link target [text](target) and not a link target in angle brackets. There a slash can be plain prose ("the assets/liabilities
    ratio"), so check_skill judges a bare mention more carefully. A mention first
    seen in backticks stays a marked one.
    """
    text = without_fences(body)
    found = {}

    def add(mention, readings, bare=False):
        readings = [r for r in (tidy_ref(x) for x in readings) if "/" in r]
        if readings and not re.search(r"[<>{}*]|\.\.\.", mention):
            found.setdefault(tidy_ref(mention), (readings, bare))

    def span(m):
        inner = m.group(2).strip()
        if REF_START.match(inner):
            add(inner, [inner, inner.split()[0]] if " " in inner else [inner])
        return " "

    text = re.sub(r"(`+)(.+?)\1", span, text)
    # a link target in angle brackets may hold spaces: [guide](<references/my file.md>)
    text = re.sub(r"\(<((?:\./)?(?:references|scripts|assets)/[^>\n]*)>\)",
                  lambda m: add(m.group(1), [m.group(1)]) or " ", text)
    # a plain link target, [guide](references/guide), is a marked path whatever its
    # shape: the author wrote it as a link, so it cannot be a slash in prose. It ends
    # at white space (a title may follow) or at the closing bracket.
    text = re.sub(r"\]\(\s*((?:\./)?(?:references|scripts|assets)/[^\s)]*)",
                  lambda m: add(m.group(1), [m.group(1)]) or "] ", text)
    for m in REF_BARE.finditer(text):
        add(m.group(0), [m.group(0)], bare=True)
    return sorted(found.items())


def bare_is_path(ref):
    """True when a mention outside backticks can only be a path: it ends in a file
    extension, or it has a second slash. "assets/logo.png" and "references/sub/deep"
    are paths. "assets/liabilities" may be two words joined by a slash."""
    return bool(EXTENSION.search(ref)) or ref.count("/") > 1


def has_folder(skill_dir, name):
    """True when the skill folder holds a real folder with exactly this name."""
    try:
        return name in os.listdir(str(skill_dir)) and (skill_dir / name).is_dir()
    except OSError:
        return False


def missing_reason(skill_dir, ref):
    """None when ref exists in the skill folder with exactly this spelling and is a
    file that is packed, else why not.

    Each part is looked up in the real directory listing. is_file() would say yes
    to references/Guide.md when the file is guide.md, because this volume ignores
    case; GitHub and the system that unpacks the archive do not.
    """
    here = skill_dir
    parts = [x for x in ref.split("/") if x not in ("", ".")]
    if ".." in parts:
        return "that path leaves the skill folder"
    for i, part in enumerate(parts):
        try:
            names = os.listdir(str(here))
        except OSError:
            return f"{'/'.join(parts[:i])} is not a folder"
        want = unicodedata.normalize("NFC", part)
        if want not in {unicodedata.normalize("NFC", n) for n in names}:
            close = [n for n in names if n.lower() == part.lower()]
            if close:
                return (f"the folder holds {'/'.join(parts[:i] + [close[0]])}, spelled with "
                        "different letter case; a case-sensitive system will not find it")
            return "that path is not in the folder"
        here = here / part
    # The path is on disk, but a hidden file, or a file inside a hidden folder, is
    # never packed (see tree_files). The installed skill would name a file it lacks.
    dotted = [p for p in parts if p.startswith(".")]
    if dotted:
        what = "that file is hidden" if dotted[-1] == parts[-1] and len(dotted) == 1 \
            else f"that file is inside the hidden folder {dotted[0]}"
        return f"{what} and is not packed, so the installed skill will not have it"
    return None


def check_skill(skill_dir, house, official):
    """One skill folder. Returns (failures, warnings, row or None)."""
    failures, warnings = [], []
    f = skill_dir / "SKILL.md"
    where = str(f)
    try:
        data = f.read_bytes()
    except OSError as e:
        return [(where, f"cannot be read: {e.strerror or e}")], warnings, None
    try:
        raw = data.decode("utf-8")
    except UnicodeDecodeError as e:
        return [(where, f"AWS: SKILL.md is not valid UTF-8 (byte {e.start} cannot be decoded); "
                        "save the file as UTF-8")], warnings, None

    if "\r" in raw:
        warnings.append((where, "AWS: the file has carriage returns (Windows line endings); the "
                                "format reference asks for a line that is exactly '---', and "
                                "whether Quick accepts '---' plus a carriage return is untested, "
                                "so save the file with LF line endings"))
    block, body, problems = front_matter(raw)
    failures += [(where, p) for p in problems]
    if block is None:
        return failures, warnings, None
    try:
        fm = yaml.safe_load(block)
    except yaml.YAMLError as e:
        why = str(e).splitlines()[0]
        # A key that is a list or a mapping ("? [a, b]") stops the parse. Say so, and where.
        mark = getattr(e, "problem_mark", None)
        if "unhashable key" in str(getattr(e, "problem", "")) and mark is not None:
            why += (f": found unhashable key on line {mark.line + 2}, "
                    f"{block.split(chr(10))[mark.line].strip()[:60]!r}; a key must be a plain word")
        return failures + [(where, f"invalid YAML front matter: {why}")], warnings, None
    if not isinstance(fm, dict):
        return failures + [(where, "front matter must be a mapping of keys to values")], warnings, None
    # YAML reads "1: x" as a number key, "true: y" as a boolean key and "null: z" as an
    # empty key. None of them is a key Quick can know, and a mix of key types cannot be
    # sorted, so each is reported as YAML read it and then set aside.
    odd = sorted((k for k in fm if not isinstance(k, str)), key=repr)
    for k in odd:
        failures.append((where, f"AWS: front matter key {k!r} is not text; YAML read it as a value "
                                f"of type {type(k).__name__}, and a key must be a plain word such "
                                "as name or description"))
    fm = {k: v for k, v in fm.items() if isinstance(k, str)}

    for key in REQUIRED:
        if not isinstance(fm.get(key), str) or not fm[key].strip():
            failures.append((where, f"AWS: required key {key!r} is missing or empty"))
    name = fm.get("name") if isinstance(fm.get("name"), str) else ""
    # parsed is the string the product receives. desc is the same text with runs of
    # whitespace collapsed, which the house wording rules read.
    parsed = fm["description"] if isinstance(fm.get("description"), str) else ""
    desc = " ".join(parsed.split())

    if name:
        if not NAME_RE.match(name):
            failures.append((where, f"AWS: name {name!r} is not kebab-case "
                                    "(lowercase letters, digits, single hyphens)"))
        if len(name) > NAME_MAX:
            failures.append((where, f"SPEC: name is {len(name)} characters, the maximum is {NAME_MAX}"))
        if name != skill_dir.name:
            failures.append((where, f"AWS: name {name!r} must match the folder name "
                                    f"{skill_dir.name!r}"))
        if name in official:
            warnings.append((where, f"{name} is also the name of a skill in the official AWS "
                                    "catalog; what Quick does when both are installed is untested"))
    if len(parsed) > DESC_MAX:
        both = (f" as YAML parses it ({len(desc)} with whitespace collapsed)"
                if len(parsed) != len(desc) else "")
        failures.append((where, f"SPEC: description is {len(parsed)} characters{both}, "
                                f"the maximum is {DESC_MAX}"))
    if desc and "<" in desc:
        warnings.append((where, "AWS: the description contains '<', which reads as an unfilled "
                                "template placeholder"))
    for key in sorted(set(fm) - SEEN_KEYS):
        warnings.append((where, f"front matter key {key!r} does not appear in any official skill, "
                                "so nothing is known to read it"))
    if USER_PATH.search(raw):
        warnings.append((where, "AWS: an absolute user path appears in SKILL.md, which makes the "
                                "skill unshareable"))
    if len(body.strip()) < 200:
        warnings.append((where, "AWS: the body is under 200 characters; Quick skills are "
                                "multi-step workflows, not prompt templates"))

    for ref, (tried, bare) in mentioned_paths(body):
        reasons = [missing_reason(skill_dir, t) for t in tried]
        if None not in reasons:              # None means that reading is a real path
            first = ref.split("/", 1)[0]
            if not bare or bare_is_path(ref):
                failures.append((where, f"names {ref} but {reasons[0]}"))
            elif has_folder(skill_dir, first):
                # One slash, no extension, outside backticks: it may be prose. It is only
                # worth a word when the skill really has a folder of that first name.
                warnings.append((where, f"mentions {ref} outside backticks, and the skill has the "
                                        f"folder {first}/, but {reasons[0]}; if it is a file of "
                                        "this skill fix the path, if it is prose reword it"))
    everything = sorted(skill_dir.rglob("*"))
    for r in everything:
        if r.is_symlink():
            failures.append((str(r), LINK_MSG))
    hidden_dirs = sorted({str(skill_dir / pathlib.Path(*r.relative_to(skill_dir).parts[:i + 1]))
                          for r in everything
                          for i, part in enumerate(r.relative_to(skill_dir).parts[:-1])
                          if part.startswith(".")}
                         | {str(r) for r in everything if r.is_dir() and r.name.startswith(".")})
    for h in hidden_dirs:
        warnings.append((h, "hidden folder inside a skill folder; its files are not checked "
                            "and must not be in the archive, so move or delete it"))
    # Real files outside hidden folders. A hidden one among them is never packed (see
    # tree_files), so it is not a reference file: it is left out of the count and the
    # size and --house does not read it. .DS_Store is the Finder's own file and is passed
    # over without a word; any other hidden file gets a warning, since it may be a
    # reference file that was named with a dot by mistake.
    plain = [r for r in everything if r.is_file() and not r.is_symlink() and r.name != "SKILL.md"
             and not any(part.startswith(".") for part in r.relative_to(skill_dir).parts[:-1])]
    hidden_files = [r for r in plain if r.name.startswith(".")]
    for r in hidden_files:
        if r.name != ".DS_Store":
            warnings.append((str(r), "hidden file, not packed: it is left out of the archive, the "
                                     "reference file count and the size, and its text is not "
                                     "checked, so rename it without the dot or delete it"))
    others = [r for r in plain if r not in hidden_files]
    dupes = [r for r in others if CONFLICT.search(r.stem)]
    for r in dupes:
        failures.append((str(r), "looks like a sync conflict copy of "
                                 f"{CONFLICT.sub('', r.stem)}{r.suffix}; delete it before committing"))
    size = f.stat().st_size + sum(r.stat().st_size for r in others)
    if size > SKILL_MAX_BYTES:
        failures.append((where, f"AWS: the skill folder is {size / 1048576:.1f} MB, the documented "
                                "maximum size of a skill is 6 MB"))

    if house:
        if desc and not desc.endswith(HOUSE_CLOSER):
            failures.append((where, f"HOUSE: the description must end with {HOUSE_CLOSER!r}"))
        if desc and "Use when" not in desc:
            failures.append((where, "HOUSE: the description must say when to use the skill; "
                                    "Quick matches a request against the description alone"))
        texts = [(f, raw)]
        for r in others:
            try:
                texts.append((r, r.read_bytes().decode("utf-8")))
            except UnicodeDecodeError:
                pass                         # not text, so there is no dash to read
            except OSError as e:
                failures.append((str(r), f"cannot be read: {e.strerror or e}"))
        for path, text in texts:
            for hit, label in zip(DASHES, ("em", "en")):
                if hit in text:
                    line = next(i for i, l in enumerate(text.splitlines(), 1) if hit in l)
                    failures.append((f"{path}:{line}", f"HOUSE: {label} dash"))
        # A dash written as a YAML escape is not in the raw text, only in the parsed value.
        for key, value in sorted(strings_in(fm)):
            for hit, label in zip(DASHES, ("em", "en")):
                if hit in value and hit not in raw:
                    failures.append((where, f"HOUSE: {label} dash in the value of {key!r}, "
                                            "written as an escape"))

    row = {"name": name, "path": where, "description_chars": len(parsed),
           "description_chars_collapsed": len(desc),
           "headroom": DESC_MAX - len(parsed), "reference_files": len(others) - len(dupes)}
    return failures, warnings, row


def tree_files(skill_dir):
    """The files an archive must hold: every file, except a hidden file and anything
    inside a hidden folder. An archive that holds one of those differs and fails."""
    return {p.relative_to(skill_dir).as_posix(): p.read_bytes()
            for p in sorted(skill_dir.rglob("*")) if p.is_file()
            and not any(part.startswith(".") for part in p.relative_to(skill_dir).parts)}


def check_archives(dist, skills_by_name, bad=None):
    """Every skill has one archive, every archive has one skill, and the bytes agree."""
    failures = []
    if not dist.is_dir():
        return [(str(dist), "no archive folder, but the README sends readers to it")]
    for entry in sorted(dist.iterdir()):
        if entry.name.startswith("."):
            continue
        if entry.suffix != ".zip" or not entry.is_file():
            failures.append((str(entry), "only .zip files belong here; an unzipped skill left in "
                                         "dist ships as a silent second copy"))
            continue
        if entry.stem not in skills_by_name:
            failures.append((str(entry), "archive has no matching skill folder"))
    for name, skill_dir in sorted(skills_by_name.items()):
        z = dist / f"{name}.zip"
        before = len(failures)
        try:
            compare_archive(z, name, skill_dir, failures)
        except Exception as e:               # one bad archive must not hide the others
            failures.append((str(z), f"could not be compared: {type(e).__name__}: {e}"))
        if bad is not None and len(failures) > before:
            bad.add(name)
    return failures


def compare_archive(z, name, skill_dir, failures):
    if not z.is_file():
        failures.append((str(z), "missing archive for this skill"))
        return
    try:
        with zipfile.ZipFile(z) as zf:
            entries = [i for i in zf.infolist() if not i.is_dir()]
            inside = {i.filename: zf.read(i) for i in entries}
    except zipfile.BadZipFile:
        failures.append((str(z), "not a readable zip"))
        return
    names = [i.filename for i in entries]
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        failures.append((str(z), f"the archive holds {twice[:3]} more than once; which copy gets "
                                 "installed depends on the program that unpacks it, so only one "
                                 "may be there; run tools/generate.py"))
        return
    tops = {k.split("/", 1)[0] for k in inside}
    if tops != {name}:
        failures.append((str(z), f"top-level entries are {sorted(tops)}; it must be the one "
                                 f"folder {name!r}, since Quick expects a skill folder"))
        return
    want = {f"{name}/{rel}": data for rel, data in tree_files(skill_dir).items()}
    if inside != want:
        diff = sorted(set(inside) ^ set(want)) or sorted(k for k in want if inside.get(k) != want[k])
        failures.append((str(z), f"archive differs from the skill folder at {diff[:3]}; "
                                 "run tools/generate.py"))


def find_skills(base):
    """Walk base and return (skill folders, problems).

    The walk reads real directory listings. A lookup by name would accept
    skill.md on a case-insensitive volume, and would report a directory named
    SKILL.md as a skill. Hidden folders such as .git are not entered: a copy of
    a skill in there is not a skill of this tree.

    A symbolic link is never followed, and never passed over in silence: a linked
    category folder, skill folder or file gets one FAIL line here. Links inside a
    skill folder are left to check_skill, which lists them, so each link is
    reported once.
    """
    skills, problems = [], []
    for cur, dirs, files in os.walk(str(base)):
        here = pathlib.Path(cur)
        in_skill = "SKILL.md" in files or any(s in here.parents for s in skills)
        links = sorted(n for n in dirs + files if os.path.islink(os.path.join(cur, n)))
        if not in_skill:
            problems += [(str(here / n), LINK_MSG) for n in links]
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in links)
        if "SKILL.md" in files:
            skills.append(here)
        elif "SKILL.md" in dirs:
            dirs.remove("SKILL.md")
            problems.append((str(here / "SKILL.md"), "is a directory, not a file, so this folder "
                                                     "is not a skill; nothing in it was read"))
        else:
            near = sorted(n for n in files if n.lower() == "skill.md")
            if near:
                problems.append((str(here / near[0]), f"AWS: the file must be named SKILL.md in "
                                 f"exactly that case; {near[0]} is only found on a volume that "
                                 "ignores case, and GitHub and Linux do not"))
                continue
            # A folder with "SKILL 2.md" and no SKILL.md is a skill whose only SKILL.md is
            # the copy a sync program made. With a SKILL.md beside it, check_skill reports
            # the copy as any other conflict copy.
            copies = sorted(n for n in files if SKILL_COPY.match(n))
            if copies:
                problems.append((str(here / copies[0]), "SKILL.md itself is a sync conflict copy: "
                                 f"the folder holds {copies[0]} and no SKILL.md, so it is not "
                                 "read as a skill; rename the file to SKILL.md"))
    return sorted(skills), problems


def true_case(path):
    """The path spelled as the directory listings spell it. On a volume that ignores
    case, 'Skills/OK' opens 'skills/ok', and the folder name check must see 'ok'."""
    out = pathlib.Path(path.anchor)
    for part in path.parts[1:]:
        try:
            names = os.listdir(str(out))
        except OSError:
            return path
        if part not in names:
            close = [n for n in names if n.lower() == part.lower()]
            if len(close) == 1:
                part = close[0]
        out = out / part
    return out


def same_folder_key(path):
    """Two spellings of one folder give the same key, also through links and letter case."""
    st = os.stat(str(path))
    return (st.st_dev, st.st_ino)


def collect(args, root, rep):
    """Fill rep in place, so a crash half way still leaves what was found."""
    default = not args.paths
    bases = [true_case(p.expanduser().resolve()) for p in args.paths] or [root / "skills"]
    rep["checked"] = [str(b) for b in bases]
    failures, warnings, rows = rep["failures"], rep["warnings"], rep["rows"]
    official, note = official_names(args.official.expanduser())
    if note:
        warnings.append(note)

    status = rep["_status"]                  # SKILL.md path -> number of failures of that skill
    by_name, seen, folders = {}, set(), []
    for base in bases:
        if not base.is_dir():
            failures.append((str(base), "not a directory"))
            continue
        found, problems = find_skills(base)
        failures += problems
        for where, msg in problems:
            if msg.startswith(("AWS: the file must be named", "SKILL.md itself is")):
                status[where] = 1            # a skill folder, with a failure
        if not found and not problems:
            failures.append((str(base), "holds no SKILL.md at any depth"))
        for skill_dir in found:
            key = same_folder_key(skill_dir)
            if key in seen:
                continue                     # the same folder, reached through another argument
            seen.add(key)
            where = str(skill_dir / "SKILL.md")
            try:
                f, w, row = check_skill(skill_dir, args.house, official)
            except Exception as e:           # one unreadable skill must not hide the others
                f, w, row = [(where, f"could not be checked: {type(e).__name__}: {e}")], [], None
            for other in folders:
                if other in skill_dir.parents:
                    f.append((where, f"is inside the skill folder {other}; a skill folder holds "
                                     "one SKILL.md, and this one would also ship as a file of "
                                     "the outer skill"))
                    status[str(other / "SKILL.md")] += 1
            folders.append(skill_dir)
            if row and row["name"]:
                if row["name"] in by_name:
                    f.append((where, "duplicate skill name, already defined at "
                                     f"{by_name[row['name']]}"))
                else:
                    by_name[row["name"]] = skill_dir
                    if 0 <= row["headroom"] < args.headroom:   # over the cap is a failure already
                        w.append((where, f"description is {row['description_chars']} "
                                         f"characters, {row['headroom']} short of the {DESC_MAX} cap"))
            failures += f; warnings += w
            status[where] = len(f)
            if row:
                rows.append(row)

    if default and not args.no_archives:
        bad = set()
        failures += check_archives(root / "dist" / "skills", by_name, bad)
        for name in bad:
            status[str(by_name[name] / "SKILL.md")] += 1


class Parser(argparse.ArgumentParser):
    """With --json even a bad command line is reported as JSON."""
    def error(self, message):
        if "--json" in sys.argv[1:]:
            print(json.dumps({"checked": [], "skills": 0, "skills_checked": 0, "skills_failing": 0,
                              "skills_passing": 0, "failures": [["command line", message]],
                              "warnings": [], "rows": []}, indent=1))
            sys.exit(2)
        super().error(message)


def main():
    ap = Parser()
    ap.add_argument("paths", nargs="*", type=pathlib.Path)
    ap.add_argument("--house", action="store_true",
                    help="also enforce this repository's conventions: the draft closer, a "
                         "\"Use when\" clause, and no em or en dashes")
    ap.add_argument("--headroom", type=int, default=50,
                    help="warn when a description has fewer than N characters spare (default 50)")
    ap.add_argument("--no-archives", action="store_true", help="skip the dist/skills comparison")
    ap.add_argument("--official", type=pathlib.Path, default=OFFICIAL, metavar="PATH",
                    help="file with one official AWS skill name per line, for the name collision "
                         "warning (default: official-skill-names.txt next to this script)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_intermixed_args()   # paths may stand before and after the flags

    root = pathlib.Path(__file__).resolve().parent.parent
    rep = {"checked": [], "failures": [], "warnings": [], "rows": [], "_status": {}}
    try:
        collect(args, root, rep)
    except Exception as e:                   # report it; a traceback would hide every result so far
        rep["failures"].append(("verify.py", "the run stopped early, so the results are "
                                             f"incomplete: {type(e).__name__}: {e}"))
    status = rep.pop("_status")
    failures, warnings, rows = rep["failures"], rep["warnings"], rep["rows"]
    checked = len(status)
    failing = sum(1 for n in status.values() if n)
    for r in rows:
        r["failed"] = bool(status.get(r["path"]))

    if args.json:
        # "skills" is kept for older readers and means skills checked, not skills passing.
        print(json.dumps({"checked": rep["checked"], "skills": checked, "skills_checked": checked,
                          "skills_failing": failing, "skills_passing": checked - failing,
                          "failures": [list(x) for x in failures],
                          "warnings": [list(x) for x in warnings], "rows": rows}, indent=1))
        return 1 if failures else 0

    print("rules: AWS packaging checker and format reference (catalog commit 2d31578), "
          "Agent Skills limits" + (", house conventions" if args.house else ""))
    print("note:  not checked against AWS Quick itself")
    for b in rep["checked"]:
        print(f"checked: {b}")
    for where, msg in failures:
        print(f"  FAIL  {where}\n        {msg}")
    for where, msg in warnings:
        print(f"  WARN  {where}\n        {msg}")
    print(f"\n{checked} skills checked: {checked - failing} pass, {failing} with at least one "
          f"failure; {sum(r['reference_files'] for r in rows)} reference files")
    if rows:
        tight = sorted(rows, key=lambda r: r["headroom"])[:3]
        print("tightest descriptions: " + ", ".join(f"{r['name']} ({r['headroom']} spare)" for r in tight))
    print(f"\n{len(failures)} failures, {len(warnings)} warnings")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
