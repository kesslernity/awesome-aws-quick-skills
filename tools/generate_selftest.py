#!/usr/bin/env python3
"""Self-test of tools/generate.py.

A rule nobody has seen fail is not a rule. This file makes each rule of the
generator fire in a small throwaway repository and checks what happened.

How it works:

1. Fixtures. Each case builds, in a temporary folder, a small source repository
   (skills/<category>/<name>/SKILL.md) and a small target repository that holds
   a copy of generate.py in tools/, a README.md with markers and nothing else.
   The copied generator is run with --source. The real source repository is
   never read and nothing is written outside the temporary folder. The real
   generate.py is only read as text, never run.

2. A registry. REGISTRY is the written list of case names. A case counts as run
   only when it asserted something. The run fails unless the names that ran are
   exactly the names in REGISTRY, so a deleted case, a case shadowed by another
   of the same name or a case that returns early cannot pass in silence.

3. Mutations. MUTATIONS is a list of exact text replacements in generate.py,
   each of which removes one rule. Each is applied to a copy of the text, and
   the cases named beside it are run against that copy. At least one of them
   has to fail. A replacement text that is not found exactly once is out of
   date and is a failure. Every registered case has to be named by at least
   one mutation, which shows that the case passes only when its rule fires.
   Only the named cases are run for a mutation, not all of them: that keeps
   the run short and it is the stricter test, because a mutation cannot be
   caught by an unrelated case by accident. EVERY case named beside a
   mutation has to fail, not one of them, so a case cannot ride on another.
   A mutated generator that ends in a Python traceback is not a catch: the
   case has to fail by its own assertion, so a crash is reported as a problem.

4. Forms. A rule has several forms (the vendor term with and without an
   article, on one line or split over two, in the body, the description, a
   reference file or the heading). One fixture per rule lets a change to one
   form through, so each form has a case and a mutation of its own. Some
   cases run the generator twice, because a rule about what a run removes or
   reports as drift cannot fire in a fresh target.

    python3 tools/generate_selftest.py

The last line is "N of N registered cases ran, M of M mutations caught,
P problems". Exit code 1 unless P is 0.

Two cases (letter case renames) need a volume that ignores letter case, which
is the macOS default. The volume of the temporary folder is probed at the
start (a file named a is created, then A is looked for). On a volume that
distinguishes letter case the generator needs no rename step, so those two
cases and their mutation are skipped, they are not counted as problems, and
the last line says so.

Python 3.9, standard library and PyYAML only.
"""
import concurrent.futures, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, zipfile

import yaml

GENERATOR = pathlib.Path(__file__).resolve().parent / "generate.py"
STOP = "STOP, nothing written."

# Git must behave the same on any machine: no user or system configuration.
GIT_ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")

LONG_DESC = ("Reconciles the general ledger against the bank statement and lists every line that "
             "does not match, with the amount and the date of each one. Use when the month closes.")

README = """# Fixture

Skills: <!-- n-skills:start -->?<!-- n-skills:end -->
Badge: <!-- badge-skills:start -->?<!-- badge-skills:end -->
Categories: <!-- n-categories:start -->?<!-- n-categories:end -->
References: <!-- n-references:start -->?<!-- n-references:end -->
Excluded: <!-- n-excluded:start -->?<!-- n-excluded:end -->
Commit: <!-- source-commit:start -->?<!-- source-commit:end -->

<!-- skill-directory:start -->?<!-- skill-directory:end -->
"""
README_KEYS = 7
BADGE = "[![Skills](https://img.shields.io/badge/skills-%s-blue)](skills/)"


def skill(name, description="Does one thing. Use when asked.", body=None, front=None):
    """The text of a source SKILL.md. front replaces the two front matter lines."""
    if front is None:
        front = "name: %s\ndescription: %s" % (name, json.dumps(description))
    if body is None:
        body = "# %s\n\nBody text.\n" % name.replace("-", " ").title()
    return "---\n%s\n---\n%s" % (front, body)


def base_source():
    """Three skills in three categories. One is the skill the generator excludes."""
    return {
        "skills/finance/alpha-skill/SKILL.md": skill("alpha-skill", LONG_DESC),
        "skills/finance/alpha-skill/references/notes.md": "# Notes\n\nA plain reference file.\n",
        "skills/finance/alpha-skill/README.md": "Install notes for another product.\n",
        "skills/meetings/beta-skill/SKILL.md": skill("beta-skill"),
        "skills/meta-skills/skill-file-reviewer/SKILL.md": skill("skill-file-reviewer"),
    }


def write_files(root, files):
    for rel, data in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            p.write_bytes(data)
        else:
            p.write_text(data, encoding="utf-8")


def git(src, *argv):
    out = subprocess.run(["git", "-C", str(src)] + list(argv), capture_output=True, text=True,
                         env=GIT_ENV, timeout=60)
    if out.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(argv), out.stderr.strip()))
    return out.stdout.strip()


class Fixture:
    """One source repository and one target repository, side by side."""

    def __init__(self, ctx, extra=None, drop=(), commit=False):
        ctx.n += 1
        self.ctx = ctx
        self.root = ctx.tmp / ("f%04d" % ctx.n)
        self.src, self.tgt = self.root / "source", self.root / "target"
        self.root.mkdir()                       # fails if the folder is there: a fixture is never reused
        files = base_source()
        for rel in drop:
            del files[rel]
        files.update(extra or {})
        write_files(self.src, files)
        write_files(self.tgt, {"tools/generate.py": ctx.generator_text, "README.md": README})
        if commit:
            git(self.src, "init", "-q")
            self.commit_all()

    def commit_all(self):
        git(self.src, "add", "-A")
        git(self.src, "commit", "-q", "--allow-empty", "-m", "fixture")
        return git(self.src, "rev-parse", "HEAD")

    def run(self, *args):
        """Run the copied generator. Returns (exit code, everything it printed)."""
        out = subprocess.run([sys.executable, str(self.tgt / "tools" / "generate.py"),
                              "--source", str(self.src)] + list(args),
                             capture_output=True, text=True, env=GIT_ENV, timeout=60)
        if "Traceback (most recent call last)" in out.stderr:
            self.ctx.crashes.append("%s: %s" % (self.ctx.current, out.stderr.strip().splitlines()[-1]))
        return out.returncode, out.stdout + out.stderr

    def out(self, rel):
        return (self.tgt / rel).read_text(encoding="utf-8")

    def manifest(self):
        return json.loads(self.out("MANIFEST.json"))

    def record(self, name):
        return [r for r in self.manifest()["skills"] if r["name"] == name][0]

    def marker(self, key):
        m = re.search(r"<!-- %s:start -->(.*?)<!-- %s:end -->" % (key, key), self.out("README.md"), re.S)
        return m.group(1) if m else None

    def table_row(self, category, name):
        """One row of the README directory table: (title shown, 'What it does' cell, download address)."""
        # Columns: Skill | What it does | Can also read | Download (the third added 8 Dec 2026).
        pat = re.compile(r"^\| \[(.*)\]\(skills/%s/%s/SKILL\.md\) \| (.*) \|\s*([^|]*?)\s*\| \[Download\]\((\S+)\) \|$"
                         % (re.escape(category), re.escape(name)))
        for line in (self.marker("skill-directory") or "").splitlines():
            m = pat.match(line)
            if m:
                return m.group(1), m.group(2), m.group(4)
        return None

    def table_cell(self, category, name):
        """The 'What it does' cell of one row of the README directory table."""
        row = self.table_row(category, name)
        return row[1] if row else None

    def wrote_nothing(self):
        return not any((self.tgt / p).exists() for p in ("skills", "dist", "MANIFEST.json"))


class Ctx:
    def __init__(self, tmp, generator_text):
        self.tmp, self.generator_text = tmp, generator_text
        self.n, self.current = 0, None
        self.ran, self.problems = {}, []
        self.failed, self.crashes = set(), []

    def check(self, ok, what):
        """One assertion. A case that never calls this did not run."""
        self.ran[self.current] = self.ran.get(self.current, 0) + 1
        if not ok:
            self.failed.add(self.current)
            self.problems.append("%s: %s" % (self.current, what))
        return ok

    def ok_run(self, fx, *args):
        """Run and require exit code 0. Returns what was printed."""
        code, text = fx.run(*args)
        self.check(code == 0, "the run should succeed, exit code %s:\n%s" % (code, text.strip()))
        return text

    def stops(self, fx, *needles):
        """Run and require a refusal that holds every needle and writes nothing."""
        code, text = fx.run()
        self.check(code != 0, "the run should stop, it exited 0")
        for needle in needles:
            self.check(needle in text, "the message should hold %r, it is:\n%s" % (needle, text.strip()))
        self.check(fx.wrote_nothing(), "a stopped run must write nothing")
        return text


# ------------------------------------------------------------------ registry

REGISTRY = (
    "happy path",
    "excluded skill is left out and counted",
    "exclusion: a pointer to the excluded skill is dropped from the description",
    "exclusion: a pointer in the body is dropped",
    "exclusion: a pointer in a reference file is dropped, with backticks",
    "exclusion: the manifest counts the pointers dropped",
    "exclusion: another mention of the excluded skill stops the run",
    "exclusion: a longer name that holds the excluded name is not a mention",
    "references sub-folder stops the run",
    "scripts file stops the run",
    "hidden file in references stops the run",
    "hidden file in a skill folder stops the run",
    "ds_store is ignored",
    "source readme is skipped and counted",
    "skill file at the wrong depth stops the run",
    "link to a file outside the source stops the run",
    "link to a file inside the source stops the run",
    "linked folder stops the run",
    "link under overrides stops the run",
    "term: lower case",
    "term: capital",
    "term: with an article",
    "term: plural",
    "term: split across one line break",
    "term: not across a blank line",
    "term: not inside an inline code span",
    "term: not inside a fence",
    "term: not inside an indented fence",
    "term: not inside a tilde fence",
    "term: a one-line triple-backtick span opens no fence",
    "term: the description is covered",
    "term: a reference file is covered",
    "term: the display name heading is covered",
    "leftover: a compound stops the run",
    "leftover: a phrase wrapped in a blockquote stops the run",
    "check: a changed skill file is drift",
    "check: a changed archive is drift",
    "check: a changed manifest is drift",
    "check: a changed readme marker is drift",
    "check: a new source commit alone is clean",
    "dirty source is recorded",
    "name that is not text stops the run",
    "description that is not text stops the run",
    "override folder that matches no skill stops the run",
    "category renamed by letter case converges",
    "skill folder renamed by letter case converges",
    "one-liner: ends at the first sentence",
    "one-liner: cut before Use when",
    "one-liner: stops at the first colon",
    "one-liner: a long description is kept whole",
    "one-liner: a pipe is escaped in the table",
    "term: with an article, split across one line break",
    "term: the article on the line before the phrase",
    "term: split across one line break at the start of a line",
    "term: the indentation after a kept line break is kept",
    "term: not inside a longer word",
    "term: not inside a fence that holds a shorter fence",
    "term: a fence does not close on the other fence character",
    "term: a fence does not close on a line with text after the run",
    "term: a fence left open runs to the end",
    "term: not inside a two-backtick code span",
    "term: not inside a three-backtick code span",
    "term: a code span does not cross a blank line",
    "term: the description without an article",
    "term: a reference file, with an article and a line break",
    "term: code in a reference file is left alone",
    "term: the display name heading with an article",
    "leftover: a compound in a reference file stops the run",
    "leftover: a compound in the description stops the run",
    "leftover: a compound with the hyphen after it stops the run",
    "leftover: a phrase split by asterisks stops the run",
    "leftover: a phrase split by underscores stops the run",
    "leftover: a compound inside code does not stop the run",
    "visible file in a skill folder stops the run",
    "file directly in a category folder stops the run",
    "hidden file directly in a category folder stops the run",
    "file directly in skills stops the run",
    "hidden category folder stops the run",
    "hidden skill folder stops the run",
    "folder without a skill file stops the run",
    "exclusion that names no source skill stops the run",
    "quick: a description naming another vendor's product stops the run",
    "quick: an allowlisted product name is accepted",
    "quick: a hand-tagged skill shows what it can also read",
    "second run: a skill removed from the source disappears",
    "second run: a stray file under skills is drift and is removed",
    "second run: a stray file under dist/skills is drift and is removed",
    "second run: an empty folder under skills is drift and is pruned",
    "second run: an empty folder under dist/skills is drift and is pruned",
    "second run: a changed source text reaches every output",
    "check: a missing skill file is drift",
    "check: a missing archive is drift",
    "dirty: a new reference file that was never committed is recorded",
    "dirty: a new skill that was never committed is recorded",
    "dirty: a change outside skills is not recorded",
    "source without git is recorded as unknown",
    "one-liner: a long first sentence is kept whole",
    "one-liner: a late colon still ends the line",
    "one-liner: a closing full stop is not doubled",
    "one-liner: a colon inside brackets does not end the line",
    "one-liner: a colon with no space after it does not end the line",
    "one-liner: a colon after the first sentence is not used",
    "directory: a row names the skill, links to its text and to a direct download",
    "directory: an index of the areas stands above the first table",
    "directory: an index link drops punctuation as GitHub does",
    "directory: rows follow the order of the names shown",
    "directory: the order of rows ignores letter case",
    "count: 1 skill is shown as 1",
    "count: 9 skills are shown as 9",
    "count: 10 skills are shown as 10+",
    "count: 19 skills are shown as 10+",
    "count: 20 skills are shown as 20+",
    "count: the badge address carries %2B",
    "count: the manifest keeps the exact count",
    "ds_store folder at skills stops the run",
    "ds_store folder in a category stops the run",
    "ds_store folder in a skill folder stops the run",
    "ds_store folder in references stops the run",
    "ds_store in the generated tree is left alone",
    "second run: a folder that holds only ds_store is pruned",
    "ds_store under overrides is ignored",
    "override file with a mistyped name stops the run",
    "override reference file the source skill does not have stops the run",
    "overrides that match are applied",
    "description of 1025 characters stops the run",
    "description of exactly 1024 characters is generated",
    "override description of 1025 characters stops the run",
    "front matter name that differs from the folder stops the run",
    "front matter name that differs by letter case stops the run",
    "source skills folder that is a link stops the run",
    "overrides folder that is a link stops the run",
    "linked category folder stops the run",
    "check: a source that turned dirty alone is clean",
    "check: a dirty source that was committed alone is clean",
    "display name with a double quote stops the run",
    "display name with a backslash stops the run",
    "reference file that is not UTF-8 is carried byte for byte",
    "skill file that is not UTF-8 stops the run",
    "patch file that is not JSON stops the run",
    "patch entry with no why stops the run",
    "patch entry whose why is not text stops the run",
    "patch entry whose old is an empty text stops the run",
    "patch file that is not a list stops the run",
    "patch that matches once is applied and recorded with its why",
    "patch that matches zero times stops the run",
    "patch that matches twice stops the run",
    "override reference file with the phrase outside code stops the run",
    "override description with the phrase outside code stops the run",
    "override text with the phrase in code is shipped as written",
)

CASES, DUPLICATES = {}, []


def case(name):
    def register(fn):
        if name in CASES:
            DUPLICATES.append(name)
        CASES[name] = fn
        return fn
    return register


# ------------------------------------------------------------------ happy path

@case("happy path")
def happy_path(ctx):
    # Proves the whole normal run: front matter, references, archives, manifest, README, --check.
    fx = Fixture(ctx, commit=True)
    head = git(fx.src, "rev-parse", "HEAD")
    ctx.ok_run(fx)

    text = fx.out("skills/finance/alpha-skill/SKILL.md")
    ctx.check(text.startswith('---\nname: alpha-skill\ndisplay_name: "Alpha Skill"\ndescription: >-\n  '),
              "front matter should open with name, display_name from the heading, a folded description:\n"
              + text[:200])
    front = yaml.safe_load(text.split("\n---", 1)[0][4:])
    ctx.check(list(front) == ["name", "display_name", "description"], "three keys in order, got %s" % list(front))
    ctx.check(front["description"] == LONG_DESC, "the folded description should read back as the source text")
    ctx.check(text.count("\n", 0, text.index("\n---")) > 4, "a long description should fold over several lines")
    ctx.check(text.endswith("\n# Alpha Skill\n\nBody text.\n"), "the body should follow the front matter unchanged")

    ref = "skills/finance/alpha-skill/references/notes.md"
    ctx.check((fx.tgt / ref).is_file() and fx.out(ref) == base_source()[ref], "the reference file should be carried as is")

    zips = sorted(p.name for p in (fx.tgt / "dist" / "skills").iterdir())
    ctx.check(zips == ["alpha-skill.zip", "beta-skill.zip"], "one archive per generated skill, got %s" % zips)
    zpath = fx.tgt / "dist" / "skills" / "alpha-skill.zip"
    with zipfile.ZipFile(zpath) as zf:
        infos = zf.infolist()
        ctx.check([i.filename for i in infos] == ["alpha-skill/SKILL.md", "alpha-skill/references/notes.md"],
                  "the skill folder should be the top entry of the archive, got %s" % [i.filename for i in infos])
        ctx.check(all(i.compress_type == zipfile.ZIP_STORED for i in infos), "archive entries should be stored, not deflated")
        ctx.check(all(i.date_time == (1980, 1, 1, 0, 0, 0) for i in infos), "archive timestamps should be pinned to 1980")
        ctx.check(zf.read("alpha-skill/SKILL.md").decode("utf-8") == text, "the archive should hold the generated SKILL.md")

    man = fx.manifest()
    ctx.check([r["name"] for r in man["skills"]] == ["alpha-skill", "beta-skill"],
              "MANIFEST.json should list every generated skill, got %s" % [r["name"] for r in man["skills"]])
    ctx.check(man["skill_count"] == 2, "skill_count should be 2")
    ctx.check(man["generated_from"]["commit"] == head, "the manifest should record the source commit")
    ctx.check(man["generated_from"]["dirty"] is False, "a clean source should be recorded as dirty: false")
    ctx.check(fx.record("alpha-skill")["display_name"] == "Alpha Skill", "the manifest should record the display name")
    ctx.check(fx.record("alpha-skill")["reference_files"] == ["references/notes.md"], "the manifest should list the reference file")

    for key, want in (("n-skills", "2"), ("n-categories", "2"), ("n-references", "1"),
                      ("n-excluded", "1"), ("source-commit", head[:12])):
        ctx.check(fx.marker(key) == want, "README marker %s should be %r, it is %r" % (key, want, fx.marker(key)))
    ctx.check(fx.marker("badge-skills") == BADGE % "2", "the badge should show 2, it is %r" % fx.marker("badge-skills"))
    ctx.check(fx.table_cell("finance", "alpha-skill") is not None and fx.table_cell("meetings", "beta-skill") is not None,
              "the README directory should have a row for each generated skill")

    before = dict((p.relative_to(fx.tgt).as_posix(), p.read_bytes())
                  for p in sorted(fx.tgt.rglob("*")) if p.is_file())
    second = ctx.ok_run(fx)
    after = dict((p.relative_to(fx.tgt).as_posix(), p.read_bytes())
                 for p in sorted(fx.tgt.rglob("*")) if p.is_file())
    ctx.check(before == after, "a second run should leave every file byte identical")
    ctx.check("README markers     %d filled" % README_KEYS in second, "the second run should still find all the markers")

    code, text = fx.run("--check")
    ctx.check(code == 0 and text.strip().endswith("CHECK: clean"), "--check straight after a run should be clean:\n" + text)


# ------------------------------------------------------------------ what is carried

@case("excluded skill is left out and counted")
def excluded_counted(ctx):
    # Proves the exclusion: absent from the output, named in the manifest, and the count closes.
    fx = Fixture(ctx)
    printed = ctx.ok_run(fx)
    independent = sum(1 for _, _, names in os.walk(str(fx.src / "skills")) for n in names if n == "SKILL.md")
    man = fx.manifest()
    ctx.check(not list(fx.tgt.rglob("skill-file-reviewer*")), "the excluded skill should not be written anywhere")
    ctx.check([e["name"] for e in man["excluded"]] == ["skill-file-reviewer"] and man["excluded"][0]["reason"],
              "the manifest should name the excluded skill with a reason")
    ctx.check(man["source_skill_count"] == independent,
              "source_skill_count should be %d, it is %s" % (independent, man["source_skill_count"]))
    ctx.check(man["skill_count"] + len(man["excluded"]) == independent, "generated plus excluded should equal the SKILL.md count")
    ctx.check("(1 excluded: skill-file-reviewer)" in printed, "the run should print the excluded skill")


@case("references sub-folder stops the run")
def references_subfolder(ctx):
    # Proves a folder under references/ is refused and its file is named.
    rel = "skills/finance/alpha-skill/references/deep/more.md"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, "paths the generator does not carry", rel)


@case("scripts file stops the run")
def scripts_file(ctx):
    # Proves a folder other than references/ in a skill is refused and its file is named.
    rel = "skills/finance/alpha-skill/scripts/run.py"
    ctx.stops(Fixture(ctx, {rel: "print(1)\n"}), STOP, "paths the generator does not carry", rel)


@case("hidden file in references stops the run")
def hidden_reference(ctx):
    # Proves a dot-file under references/ is refused, not carried.
    rel = "skills/finance/alpha-skill/references/.secret"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, "paths the generator does not carry", rel)


@case("hidden file in a skill folder stops the run")
def hidden_file(ctx):
    # Proves a stray file beside SKILL.md is refused and named.
    rel = "skills/finance/alpha-skill/.env"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, "paths the generator does not carry", rel)


@case("ds_store is ignored")
def ds_store_ignored(ctx):
    # Proves .DS_Store at every level neither stops the run nor reaches the output.
    fx = Fixture(ctx, dict(("skills/" + d + ".DS_Store", b"\x00\x01") for d in
                           ("", "finance/", "finance/alpha-skill/", "finance/alpha-skill/references/")))
    ctx.ok_run(fx)
    ctx.check(not list(fx.tgt.rglob(".DS_Store")), ".DS_Store should not be written to the target")
    if (fx.tgt / "MANIFEST.json").is_file():
        ctx.check(fx.record("alpha-skill")["reference_files"] == ["references/notes.md"], ".DS_Store should not be a reference file")


@case("source readme is skipped and counted")
def readme_skipped(ctx):
    # Proves the source README.md of a skill is left out and the skips are counted.
    fx = Fixture(ctx, {"skills/meetings/beta-skill/README.md": "Other install notes.\n"})
    printed = ctx.ok_run(fx)
    ctx.check(fx.manifest()["source_readme_skipped"] == 2, "two source READMEs should be counted as skipped")
    ctx.check("source READMEs     2 skipped" in printed, "the run should print the number of skipped READMEs")
    ctx.check(not list((fx.tgt / "skills").rglob("README.md")), "no source README should be written")
    with zipfile.ZipFile(fx.tgt / "dist" / "skills" / "beta-skill.zip") as zf:
        ctx.check(zf.namelist() == ["beta-skill/SKILL.md"], "no source README should be in the archive")


@case("skill file at the wrong depth stops the run")
def wrong_depth(ctx):
    # Proves a SKILL.md that is not at skills/<category>/<name>/ is refused by the depth rule.
    rel = "skills/finance/group/gamma-skill/SKILL.md"
    ctx.stops(Fixture(ctx, {rel: skill("gamma-skill")}), STOP,
              "not exactly at skills/<category>/<name>/SKILL.md", "    " + rel)


# ------------------------------------------------------------------ symbolic links

LINKS = "Symbolic links are not carried"


@case("link to a file outside the source stops the run")
def link_outside(ctx):
    # Proves a link to a file outside the repository is refused before it is read.
    fx = Fixture(ctx)
    write_files(fx.root, {"outside/secret.txt": "not for publication\n"})
    link = fx.src / "skills/finance/alpha-skill/references/leak.md"
    os.symlink(str(fx.root / "outside" / "secret.txt"), str(link))
    ctx.stops(fx, STOP, LINKS, str(link))


@case("link to a file inside the source stops the run")
def link_inside(ctx):
    # Proves a link is refused even when it points at a file of the same source.
    fx = Fixture(ctx)
    link = fx.src / "skills/finance/alpha-skill/references/same.md"
    os.symlink("notes.md", str(link))
    ctx.stops(fx, STOP, LINKS, str(link))


@case("linked folder stops the run")
def link_folder(ctx):
    # Proves a linked folder is refused, reported by its own name and not walked into.
    fx = Fixture(ctx)
    link = fx.src / "skills/finance/alpha-skill/references/more"
    os.symlink(str(fx.src / "skills" / "meetings"), str(link))
    text = ctx.stops(fx, STOP, LINKS, str(link))
    ctx.check(str(link) + "/" not in text, "nothing under the linked folder should be listed")


@case("link under overrides stops the run")
def link_overrides(ctx):
    # Proves a link under overrides/ in the target is refused as well.
    fx = Fixture(ctx)
    write_files(fx.root, {"outside/description.txt": "A description from somewhere else.\n"})
    link = fx.tgt / "overrides" / "alpha-skill" / "description.txt"
    link.parent.mkdir(parents=True)
    os.symlink(str(fx.root / "outside" / "description.txt"), str(link))
    ctx.stops(fx, STOP, LINKS, str(link))


# ------------------------------------------------------------------ the vendor term

def term_run(ctx, body=None, description=None, reference=None):
    """Generate alpha-skill with the given texts. Returns (fixture, SKILL.md, printed)."""
    extra = {"skills/finance/alpha-skill/SKILL.md":
             skill("alpha-skill", description or LONG_DESC, body)}
    if reference is not None:
        extra["skills/finance/alpha-skill/references/notes.md"] = reference
    fx = Fixture(ctx, extra)
    printed = ctx.ok_run(fx)
    path = fx.tgt / "skills/finance/alpha-skill/SKILL.md"
    return fx, (path.read_text(encoding="utf-8") if path.is_file() else ""), printed


def fired(fx):
    return fx.record("alpha-skill")["terms_rewritten"] if (fx.tgt / "MANIFEST.json").is_file() else None


@case("term: lower case")
def term_lower(ctx):
    # Proves the plain phrase is rewritten in the body and recorded in the manifest.
    fx, text, printed = term_run(ctx, "# Alpha\n\nBuild the declarative agent first.\n")
    ctx.check("Build the agent first.\n" in text, "the phrase should be rewritten:\n" + text)
    ctx.check(fired(fx) == ["declarative agent"], "the manifest should record the form that fired, got %s" % fired(fx))
    ctx.check("term rewrites      1: alpha-skill" in printed, "the run should print the rewritten skill")


@case("term: capital")
def term_capital(ctx):
    # Proves the match ignores case and a capital first letter is kept.
    fx, text, _ = term_run(ctx, "# Alpha\n\nDeclarative agent files go here. DECLARATIVE AGENT too.\n")
    ctx.check("\nAgent files go here. AGENT too.\n" in text, "the capital should be kept:\n" + text)


@case("term: with an article")
def term_article(ctx):
    # Proves "a declarative agent" becomes "an agent", capital article included.
    fx, text, _ = term_run(ctx, "# Alpha\n\nIt is a declarative agent. A declarative agent helps.\n")
    ctx.check("It is an agent. An agent helps.\n" in text, "the article should become an:\n" + text)
    ctx.check(fired(fx) == ["a declarative agent"], "the manifest should record the article form, got %s" % fired(fx))


@case("term: plural")
def term_plural(ctx):
    # Proves the plural is rewritten and keeps its s.
    fx, text, _ = term_run(ctx, "# Alpha\n\nAll declarative agents share this.\n")
    ctx.check("All agents share this.\n" in text, "the plural should be rewritten:\n" + text)
    ctx.check(fired(fx) == ["declarative agents"], "the manifest should record the plural form, got %s" % fired(fx))


@case("term: split across one line break")
def term_line_break(ctx):
    # Proves a phrase split over two lines is rewritten, the break kept, no space left before it.
    fx, text, _ = term_run(ctx, "# Alpha\n\nBuild the declarative\nagent today.\n")
    ctx.check("Build the\nagent today.\n" in text, "the break should be kept with no space before it:\n%r" % text[-60:])
    ctx.check(not any(line != line.rstrip() for line in text.splitlines()), "no line should end with a space")


@case("term: not across a blank line")
def term_blank_line(ctx):
    # Proves two paragraphs are not read as one phrase and are not joined.
    fx, text, _ = term_run(ctx, "# Alpha\n\nThe format is declarative\n\nagent work comes later.\n")
    ctx.check("The format is declarative\n\nagent work comes later.\n" in text, "the two paragraphs should be left alone:\n" + text)
    ctx.check(fired(fx) == [], "nothing should be recorded as rewritten, got %s" % fired(fx))


@case("term: not inside an inline code span")
def term_inline_code(ctx):
    # Proves an inline code span is left alone while the same phrase beside it is rewritten.
    fx, text, _ = term_run(ctx, "# Alpha\n\nSet `declarative agent` in the file of the declarative agent.\n")
    ctx.check("Set `declarative agent` in the file of the agent.\n" in text, "only the phrase outside the span should change:\n" + text)


# The blank lines inside each fence matter: without them a three-backtick pair
# would also read as one inline code span, and the fence rule would not be the
# only thing that protects the phrase.
FENCED = "# Alpha\n\nBefore the declarative agent.\n\n%s\nkind:\n\ndeclarative agent\n\nend\n%s\n\nAfter the declarative agent.\n"


def fence_case(ctx, opening, closing, indent=""):
    block = FENCED % (indent + opening, indent + closing)
    fx, text, _ = term_run(ctx, block)
    ctx.check("\n\ndeclarative agent\n\nend\n" in text, "the phrase inside the fence should be left alone:\n" + text)
    ctx.check("Before the agent.\n" in text and "After the agent.\n" in text,
              "the phrase before and after the fence should be rewritten:\n" + text)


@case("term: not inside a fence")
def term_fence(ctx):
    # Proves a backtick fence protects its content and ends where it closes.
    fence_case(ctx, "```yaml", "```")


@case("term: not inside an indented fence")
def term_indented_fence(ctx):
    # Proves a fence indented four spaces, as in a list item, is still a fence.
    fence_case(ctx, "```yaml", "```", indent="    ")


@case("term: not inside a tilde fence")
def term_tilde_fence(ctx):
    # Proves a tilde fence protects its content.
    fence_case(ctx, "~~~", "~~~")


@case("term: a one-line triple-backtick span opens no fence")
def term_one_line_span(ctx):
    # Proves a line that starts with a closed triple-backtick span does not hide the rest of the file.
    fx, text, _ = term_run(ctx, "# Alpha\n\n```manifest.json``` is the file.\n\nIt holds\n\nthe declarative agent.\n")
    ctx.check("```manifest.json``` is the file.\n" in text, "the span line should be unchanged:\n" + text)
    ctx.check("the agent.\n" in text, "the phrase after the span line should be rewritten:\n" + text)


@case("term: the description is covered")
def term_description(ctx):
    # Proves the rule reaches the description, in the front matter and in the manifest.
    fx, text, _ = term_run(ctx, description="Reviews a declarative agent before release. Use when shipping.")
    ctx.check("\n  Reviews an agent before release. Use when shipping.\n---" in text, "the description should be rewritten:\n" + text)
    ctx.check(fired(fx) == ["a declarative agent"], "the manifest should record the rewrite, got %s" % fired(fx))


@case("term: a reference file is covered")
def term_reference(ctx):
    # Proves the rule reaches the files under references/.
    fx, _, _ = term_run(ctx, reference="# Notes\n\nEvery declarative agent needs these.\n")
    ref = fx.tgt / "skills/finance/alpha-skill/references/notes.md"
    got = ref.read_text(encoding="utf-8") if ref.is_file() else ""
    ctx.check(got == "# Notes\n\nEvery agent needs these.\n", "the reference file should be rewritten:\n" + got)
    ctx.check(fired(fx) == ["declarative agent"], "the manifest should record the rewrite, got %s" % fired(fx))


@case("term: the display name heading is covered")
def term_display_name(ctx):
    # Proves display_name is taken from the heading after the rewrite, not before.
    fx, text, _ = term_run(ctx, "# Declarative Agent Builder\n\nBody text.\n")
    ctx.check('\ndisplay_name: "Agent Builder"\n' in text, "display_name should be rewritten:\n" + text[:120])
    ctx.check("\n# Agent Builder\n" in text, "the heading should be rewritten")


# ------------------------------------------------------------------ the leftover check

LEFT = "The vendor phrase is still present outside code after the rewrite."


def leftover_case(ctx, body, hit):
    extra = {"skills/finance/alpha-skill/SKILL.md": skill("alpha-skill", LONG_DESC, body)}
    ctx.stops(Fixture(ctx, extra), STOP, LEFT, "alpha-skill: SKILL.md line 8: %r" % hit)


@case("leftover: a compound stops the run")
def leftover_compound(ctx):
    # Proves a hyphenated compound, which has no mechanical rewrite, stops the run with its line.
    leftover_case(ctx, "# Alpha\n\nIntro.\nAvoid non-declarative agents here.\n", "declarative agents")


@case("leftover: a phrase wrapped in a blockquote stops the run")
def leftover_blockquote(ctx):
    # Proves a phrase split by a blockquote mark is not rewritten and is not shipped either.
    leftover_case(ctx, "# Alpha\n\nIntro.\n> Build the declarative\n> agent today.\n", "declarative > agent")


# ------------------------------------------------------------------ --check

def drift_case(ctx, rel, change, line):
    """Generate, change one generated file, and require --check to name it."""
    fx = Fixture(ctx)
    ctx.ok_run(fx)
    code, text = fx.run("--check")
    ctx.check(code == 0 and "CHECK: clean" in text, "--check should be clean before the change:\n" + text)
    change(fx.tgt / rel)
    code, text = fx.run("--check")
    ctx.check(code == 1, "--check should exit 1 after %s changed, it exited %s" % (rel, code))
    ctx.check("CHECK: DRIFT, run tools/generate.py" in text, "--check should report drift:\n" + text)
    ctx.check(line in text, "--check should print %r:\n%s" % (line, text))
    ctx.check(text.count("\n") == 2, "--check should name the changed file and nothing else:\n" + text)


def append(data):
    def change(path):
        path.write_bytes(path.read_bytes() + data)
    return change


@case("check: a changed skill file is drift")
def check_skill(ctx):
    # Proves --check sees a generated SKILL.md that was edited by hand.
    rel = "skills/finance/alpha-skill/SKILL.md"
    drift_case(ctx, rel, append(b"edited by hand\n"), "  changed: " + rel)


@case("check: a changed archive is drift")
def check_archive(ctx):
    # Proves --check compares the archives byte for byte.
    rel = "dist/skills/alpha-skill.zip"
    drift_case(ctx, rel, append(b"\x00"), "  changed: " + rel)


@case("check: a changed manifest is drift")
def check_manifest(ctx):
    # Proves --check sees a MANIFEST.json value that no run would write.
    def change(path):
        path.write_text(path.read_text(encoding="utf-8").replace('"skill_count": 2', '"skill_count": 3'), encoding="utf-8")
    drift_case(ctx, "MANIFEST.json", change, "  changed: MANIFEST.json")


@case("check: a changed readme marker is drift")
def check_readme(ctx):
    # Proves --check sees a README marker value that no run would write.
    def change(path):
        path.write_text(path.read_text(encoding="utf-8").replace(
            "<!-- n-skills:start -->2<", "<!-- n-skills:start -->3<"), encoding="utf-8")
    drift_case(ctx, "README.md", change, "  changed: README.md")


@case("check: a new source commit alone is clean")
def check_commit_only(ctx):
    # Proves a new upstream commit that touches no skill is a note, not a drift.
    fx = Fixture(ctx, commit=True)
    ctx.ok_run(fx)
    old = fx.manifest()["generated_from"]["commit"]
    new = fx.commit_all()
    ctx.check(new != old, "the fixture should have a second commit")
    code, text = fx.run("--check")
    ctx.check(code == 0 and text.strip().endswith("CHECK: clean"), "--check should be clean when only the commit differs:\n" + text)
    ctx.check("note: source commit is %s, MANIFEST.json records %s" % (new[:12], old[:12]) in text,
              "--check should say that the commit differs:\n" + text)


@case("dirty source is recorded")
def dirty_source(ctx):
    # Proves uncommitted changes under skills/ are recorded in the manifest, the README and the output.
    fx = Fixture(ctx, commit=True)
    path = fx.src / "skills/finance/alpha-skill/SKILL.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nAn uncommitted line.\n", encoding="utf-8")
    printed = ctx.ok_run(fx)
    head = git(fx.src, "rev-parse", "HEAD")
    ctx.check(fx.manifest()["generated_from"]["dirty"] is True, "the manifest should record dirty: true")
    ctx.check("WARNING: the source has uncommitted changes under skills/" in printed, "the run should warn about the dirty source")
    ctx.check(fx.marker("source-commit") == head[:12] + " plus uncommitted changes",
              "the README commit label should say so, it is %r" % fx.marker("source-commit"))


# ------------------------------------------------------------------ front matter and overrides

def front_case(ctx, front, key, kind):
    rel = "skills/finance/alpha-skill/SKILL.md"
    fx = Fixture(ctx, {rel: skill("alpha-skill", front=front)})
    ctx.stops(fx, "%s: front matter %s must be a non-empty string, it is %s" % (fx.src / rel, key, kind))


@case("name that is not text stops the run")
def name_not_text(ctx):
    # Proves a name that YAML reads as a number is refused and the file is named.
    front_case(ctx, "name: 2026\ndescription: Does one thing.", "name", "int 2026")


@case("description that is not text stops the run")
def description_not_text(ctx):
    # Proves a description that YAML reads as a list is refused and the file is named.
    front_case(ctx, "name: alpha-skill\ndescription:\n  - one\n  - two", "description", "list ['one', 'two']")


@case("override folder that matches no skill stops the run")
def override_no_match(ctx):
    # Proves a mistyped overrides/<name>/ folder cannot hide.
    fx = Fixture(ctx)
    write_files(fx.tgt, {"overrides/alpha-skil/description.txt": "A corrected description.\n",
                         "overrides/README.md": "Notes.\n"})
    ctx.stops(fx, STOP, "Overrides that match nothing", "overrides/alpha-skil/ matches no generated skill")


# ------------------------------------------------------------------ letter case renames

def swap_case(path, new_name):
    """Rename by letter case only, through a temporary name so any volume does it."""
    tmp = path.with_name("case-swap.tmp")
    path.rename(tmp)
    tmp.rename(path.with_name(new_name))


def converged(ctx, fx, parent, want):
    names = os.listdir(str(fx.tgt / parent))
    ctx.check(want in names, "%s should hold %r after the run, it holds %s" % (parent, want, names))
    code, text = fx.run("--check")
    ctx.check(code == 0 and "CHECK: clean" in text, "--check should be clean after the rename:\n" + text)


@case("category renamed by letter case converges")
def case_category(ctx):
    # Proves a category renamed upstream from Finance to finance reaches the disk.
    fx = Fixture(ctx)
    swap_case(fx.src / "skills" / "finance", "Finance")
    ctx.ok_run(fx)
    ctx.check("Finance" in os.listdir(str(fx.tgt / "skills")), "the first run should write the old spelling")
    swap_case(fx.src / "skills" / "Finance", "finance")
    ctx.ok_run(fx)
    converged(ctx, fx, "skills", "finance")


@case("skill folder renamed by letter case converges")
def case_skill(ctx):
    # Proves a generated skill folder left in an old spelling is renamed, not kept.
    fx = Fixture(ctx)
    ctx.ok_run(fx)
    swap_case(fx.tgt / "skills" / "finance" / "alpha-skill", "Alpha-Skill")
    ctx.ok_run(fx)
    converged(ctx, fx, "skills/finance", "alpha-skill")


# ------------------------------------------------------------------ pointers to a skill that is left out
#
# A text that ships must not send its reader to a skill this collection does not hold. The clause
# ", use <name> instead" is dropped. Any other mention of the name stops the run.

POINTER_DESC = "Sorts the inbox by sender. Do not use to review one file, use skill-file-reviewer instead. Use when asked."
POINTER_BODY = "# Gamma Skill\n\nDo not use to review one file, use skill-file-reviewer instead.\n"
GAMMA = "skills/meetings/gamma-skill/SKILL.md"


def gamma_front(fx):
    """The front matter of the generated gamma-skill, or {} when the run wrote nothing."""
    if not (fx.tgt / GAMMA).is_file():
        return {}
    return yaml.safe_load(fx.out(GAMMA).split("\n---", 1)[0][4:])


@case("exclusion: a pointer to the excluded skill is dropped from the description")
def pointer_description(ctx):
    # Proves a description does not send its reader to a skill this collection leaves out.
    fx = Fixture(ctx, {GAMMA: skill("gamma-skill", POINTER_DESC)})
    ctx.ok_run(fx)
    got = gamma_front(fx).get("description")
    ctx.check(got == "Sorts the inbox by sender. Do not use to review one file. Use when asked.",
              "the description should lose the clause and nothing else, it is %r" % got)


@case("exclusion: a pointer in the body is dropped")
def pointer_body(ctx):
    # Proves the rule reaches the body of the skill.
    fx = Fixture(ctx, {GAMMA: skill("gamma-skill", body=POINTER_BODY)})
    ctx.ok_run(fx)
    text = fx.out(GAMMA) if (fx.tgt / GAMMA).is_file() else ""
    ctx.check(text.endswith("# Gamma Skill\n\nDo not use to review one file.\n"),
              "the body should lose the clause and nothing else, the file ends with %r" % text[-90:])


@case("exclusion: a pointer in a reference file is dropped, with backticks")
def pointer_reference(ctx):
    # Proves the rule reaches the files under references/, and takes a name written in backticks.
    fx = Fixture(ctx, {GAMMA: skill("gamma-skill"),
                       "skills/meetings/gamma-skill/references/notes.md":
                           "# Notes\n\nDo not review one file here, use `skill-file-reviewer` instead.\n"})
    ctx.ok_run(fx)
    ref = fx.tgt / "skills/meetings/gamma-skill/references/notes.md"
    got = ref.read_text(encoding="utf-8") if ref.is_file() else ""
    ctx.check(got == "# Notes\n\nDo not review one file here.\n", "the reference file should lose the clause:\n" + got)


@case("exclusion: the manifest counts the pointers dropped")
def pointer_count(ctx):
    # Proves the manifest says how many clauses were dropped, per skill, and 0 where there was none.
    fx = Fixture(ctx, {GAMMA: skill("gamma-skill", POINTER_DESC, body=POINTER_BODY)})
    ctx.ok_run(fx)
    if not (fx.tgt / "MANIFEST.json").is_file():
        return
    got = [fx.record(n).get("excluded_pointers_dropped") for n in ("gamma-skill", "alpha-skill")]
    ctx.check(got == [2, 0], "gamma-skill should count 2 and alpha-skill 0, the manifest has %s" % got)


@case("exclusion: another mention of the excluded skill stops the run")
def pointer_other_mention(ctx):
    # Proves a mention that is not the clause is never shipped and never dropped in silence.
    fx = Fixture(ctx, {GAMMA: skill("gamma-skill", body="# Gamma Skill\n\nSee skill-file-reviewer for the rules.\n")})
    ctx.stops(fx, STOP, "left out of this collection", "gamma-skill: SKILL.md", "skill-file-reviewer")


@case("exclusion: a longer name that holds the excluded name is not a mention")
def pointer_longer_name(ctx):
    # Proves the name is matched as a whole word, so another skill's longer name does not stop the run.
    fx = Fixture(ctx, {GAMMA: skill("gamma-skill", body="# Gamma Skill\n\nKeep the my-skill-file-reviewer-notes folder.\n")})
    ctx.ok_run(fx)
    text = fx.out(GAMMA) if (fx.tgt / GAMMA).is_file() else ""
    ctx.check("my-skill-file-reviewer-notes" in text, "the longer name should ship as it is, the file ends with %r" % text[-90:])


# ------------------------------------------------------------------ the README one-liner

def one_liner_cell(ctx, description):
    fx = Fixture(ctx, {"skills/meetings/gamma-skill/SKILL.md": skill("gamma-skill", description)})
    ctx.ok_run(fx)
    return fx.table_cell("meetings", "gamma-skill") if (fx.tgt / "MANIFEST.json").is_file() else None


@case("one-liner: ends at the first sentence")
def one_liner_sentence(ctx):
    # Proves a full stop ends the line only before a space and a capital, so v1.2 and e.g. do not.
    cell = one_liner_cell(ctx, "Checks the v1.2 ledger, e.g. for audits. Then it lists the gaps. Use when closing.")
    ctx.check(cell == "Checks the v1.2 ledger, e.g. for audits.", "the cell should be the first sentence, it is %r" % cell)


@case("one-liner: cut before Use when")
def one_liner_use_when(ctx):
    # Proves the trigger part of a description is cut even when no full stop stands before it.
    cell = one_liner_cell(ctx, "Sorts the inbox by sender Use when the inbox is full")
    ctx.check(cell == "Sorts the inbox by sender.", "the cell should stop before Use when, it is %r" % cell)


@case("one-liner: stops at the first colon")
def one_liner_colon(ctx):
    # Proves the first colon ends the line: what follows it is the detail of the result.
    cell = one_liner_cell(ctx, "Runs three checks: ledger totals, bank lines and open items")
    ctx.check(cell == "Runs three checks.", "the cell should stop at the colon, it is %r" % cell)


@case("one-liner: a long description is kept whole")
def one_liner_long(ctx):
    # Proves a description with no early end is never cut in the middle: a reader sees no half sentence.
    description = " ".join(["ledger"] * 50)
    cell = one_liner_cell(ctx, description)
    ctx.check(cell == description + ".", "the cell should be the 50 words and a full stop, it is %r" % cell)


@case("one-liner: a pipe is escaped in the table")
def one_liner_pipe(ctx):
    # Proves a pipe in a description cannot break the table row.
    cell = one_liner_cell(ctx, "Sorts the A | B columns")
    ctx.check(cell == "Sorts the A \\| B columns.", "the pipe should be escaped, the cell is %r" % cell)


# ------------------------------------------------------------------ more forms of each rule
#
# One case per form. A rule with one fixture form lets through a change to any
# other form: the cases below were each written against a change that the cases
# above did not notice, or against a form of a rule they did not hold.

def rewritten(ctx, body, want, forms=None):
    """Generate with body and require want in the generated SKILL.md."""
    fx, text, _ = term_run(ctx, body)
    ctx.check(want in text, "the generated text should hold %r, it ends:\n%r" % (want, text[-160:]))
    if forms is not None:
        ctx.check(fired(fx) == forms, "the manifest should record %s, got %s" % (forms, fired(fx)))
    return text


@case("term: with an article, split across one line break")
def term_article_line_break(ctx):
    # Proves the article form keeps the author's line break: an, then the break, then the noun.
    text = rewritten(ctx, "# Alpha\n\nIt is a declarative\nagent today.\n", "It is an\nagent today.\n",
                     ["a declarative agent"])
    ctx.check("It is an agent today." not in text, "the two lines should not be joined")


@case("term: the article on the line before the phrase")
def term_article_before_break(ctx):
    # Proves the article is still read when the line break stands between it and the phrase.
    rewritten(ctx, "# Alpha\n\nIt is a\ndeclarative agent today.\n", "It is an\nagent today.\n",
              ["a declarative agent"])


@case("term: split across one line break at the start of a line")
def term_line_break_line_start(ctx):
    # Proves no empty line is left when the phrase opens its line: an empty line would start a new paragraph.
    rewritten(ctx, "# Alpha\n\nUse it.\ndeclarative\nagent today.\n", "\n\nUse it.\nagent today.\n",
              ["declarative agent"])


@case("term: the indentation after a kept line break is kept")
def term_line_break_indent(ctx):
    # Proves a wrapped list item keeps the indentation of its second line.
    rewritten(ctx, "# Alpha\n\n- Build the declarative\n  agent today.\n", "- Build the\n  agent today.\n")


@case("term: not inside a longer word")
def term_longer_word(ctx):
    # Proves the phrase is matched on word boundaries only.
    body = "# Alpha\n\nThe nondeclarative agent and the declarative agentic flow stay.\n"
    rewritten(ctx, body, body, [])


NESTED = ("# Alpha\n\nBefore the declarative agent.\n\n%s\n\nkind: declarative agent\n\n%s\n\n"
          "After the declarative agent.\n")


def nested_case(ctx, opening, closing):
    """A fence that holds lines which look like a closing line and are not one."""
    fx, text, _ = term_run(ctx, NESTED % (opening, closing))
    ctx.check("\n\nkind: declarative agent\n\n" in text, "the phrase inside the outer fence should be left alone:\n" + text)
    ctx.check("Before the agent.\n" in text and "After the agent.\n" in text,
              "the phrase before and after the outer fence should be rewritten:\n" + text)


@case("term: not inside a fence that holds a shorter fence")
def term_nested_fence(ctx):
    # Proves a four-backtick fence does not close on the three-backtick fence it holds.
    nested_case(ctx, "````markdown\n```yaml\nkind: x\n```", "````")


@case("term: a fence does not close on the other fence character")
def term_fence_other_character(ctx):
    # Proves a backtick fence does not close on a tilde line.
    nested_case(ctx, "```\n~~~", "~~~\n```")


@case("term: a fence does not close on a line with text after the run")
def term_fence_text_after(ctx):
    # Proves a line of three backticks and a word does not close a fence.
    nested_case(ctx, "```\n```python", "```")


@case("term: a fence left open runs to the end")
def term_open_fence(ctx):
    # Proves a fence that is never closed protects everything after it.
    fx, text, _ = term_run(ctx, "# Alpha\n\nBefore the declarative agent.\n\n```yaml\nkind:\n\ndeclarative agent\n")
    ctx.check(text.endswith("\n```yaml\nkind:\n\ndeclarative agent\n"), "the open fence should be left alone:\n" + text)
    ctx.check("Before the agent.\n" in text, "the phrase before the fence should be rewritten:\n" + text)


def span_case(ctx, ticks):
    line = "Set %sdeclarative agent%s in the file of the declarative agent.\n" % (ticks, ticks)
    want = "Set %sdeclarative agent%s in the file of the agent.\n" % (ticks, ticks)
    fx, text, _ = term_run(ctx, "# Alpha\n\n" + line)
    ctx.check(want in text, "only the phrase outside the %d-backtick span should change:\n%s" % (len(ticks), text))


@case("term: not inside a two-backtick code span")
def term_span_two(ctx):
    # Proves a code span opened by two backticks is left alone.
    span_case(ctx, "``")


@case("term: not inside a three-backtick code span")
def term_span_three(ctx):
    # Proves a code span opened by three backticks in the middle of a line is left alone.
    span_case(ctx, "```")


@case("term: a code span does not cross a blank line")
def term_span_blank_line(ctx):
    # Proves two stray backticks in two paragraphs do not hide the paragraph between them.
    rewritten(ctx, "# Alpha\n\nA stray ` mark.\n\nBuild the declarative agent.\n\nAnother ` mark.\n",
              "A stray ` mark.\n\nBuild the agent.\n\nAnother ` mark.\n", ["declarative agent"])


# The description has no line break form: the generator folds it to one line
# before the rule runs, so a phrase wrapped in the source front matter reaches
# the rule on one line.
@case("term: the description without an article")
def term_description_plain(ctx):
    # Proves the plain form is rewritten in the description too.
    fx, text, _ = term_run(ctx, description="Reviews declarative agents before release. Use when shipping.")
    ctx.check("\n  Reviews agents before release. Use when shipping.\n---" in text, "the description should be rewritten:\n" + text)
    ctx.check(fired(fx) == ["declarative agents"], "the manifest should record the rewrite, got %s" % fired(fx))


def reference_text(fx):
    ref = fx.tgt / "skills/finance/alpha-skill/references/notes.md"
    return ref.read_text(encoding="utf-8") if ref.is_file() else ""


@case("term: a reference file, with an article and a line break")
def term_reference_article_break(ctx):
    # Proves the article and line break form holds in a reference file.
    fx, _, _ = term_run(ctx, reference="# Notes\n\nIt is a declarative\nagent file.\n")
    got = reference_text(fx)
    ctx.check(got == "# Notes\n\nIt is an\nagent file.\n", "the reference file should keep its line break:\n%r" % got)
    ctx.check(fired(fx) == ["a declarative agent"], "the manifest should record the rewrite, got %s" % fired(fx))


@case("term: code in a reference file is left alone")
def term_reference_code(ctx):
    # Proves the span and fence rules protect a reference file as they protect the body.
    source = "# Notes\n\nSet `declarative agent` here.\n\n```yaml\nkind:\n\ndeclarative agent\n\n```\n"
    fx, _, _ = term_run(ctx, reference=source)
    got = reference_text(fx)
    ctx.check(got == source, "the reference file should be unchanged:\n" + got)
    ctx.check(fired(fx) == [], "nothing should be recorded as rewritten, got %s" % fired(fx))


@case("term: the display name heading with an article")
def term_display_name_article(ctx):
    # Proves the article form reaches the heading and the display name.
    fx, text, _ = term_run(ctx, "# Build a Declarative Agent\n\nBody text.\n")
    ctx.check('\ndisplay_name: "Build an Agent"\n' in text, "display_name should be rewritten:\n" + text[:120])
    ctx.check("\n# Build an Agent\n" in text, "the heading should be rewritten")


# ------------------------------------------------------------------ more forms of the leftover check

@case("leftover: a compound in a reference file stops the run")
def leftover_reference(ctx):
    # Proves the check reads the reference files, not only SKILL.md.
    rel = "skills/finance/alpha-skill/references/notes.md"
    ctx.stops(Fixture(ctx, {rel: "# Notes\n\nAvoid non-declarative agents here.\n"}), STOP, LEFT,
              "alpha-skill: references/notes.md line 3: 'declarative agents'")


@case("leftover: a compound in the description stops the run")
def leftover_description(ctx):
    # Proves the check reads the description.
    rel = "skills/finance/alpha-skill/SKILL.md"
    fx = Fixture(ctx, {rel: skill("alpha-skill", "Sorts non-declarative agents by owner. Use when asked.")})
    ctx.stops(fx, STOP, LEFT, "alpha-skill: description: 'declarative agents'")


@case("leftover: a compound with the hyphen after it stops the run")
def leftover_hyphen_after(ctx):
    # Proves a hyphen after the phrase makes a compound as well: not rewritten, not shipped.
    leftover_case(ctx, "# Alpha\n\nIntro.\nUse a declarative agent-based flow.\n", "declarative agent")


@case("leftover: a phrase split by asterisks stops the run")
def leftover_asterisks(ctx):
    # Proves emphasis marks between the two words do not hide the phrase.
    leftover_case(ctx, "# Alpha\n\nIntro.\nUse **declarative** **agents** here.\n", "declarative** **agents")


@case("leftover: a phrase split by underscores stops the run")
def leftover_underscores(ctx):
    # Proves underscore emphasis marks do not hide the phrase.
    leftover_case(ctx, "# Alpha\n\nIntro.\nUse __declarative__ __agents__ here.\n", "declarative__ __agents")


@case("leftover: a compound inside code does not stop the run")
def leftover_in_code(ctx):
    # Proves the check looks outside code only, as the rewrite does.
    body = "# Alpha\n\nAvoid `non-declarative agents` here.\n\n```\nnon-declarative agents\n\n```\n"
    fx, text, _ = term_run(ctx, body)
    ctx.check(text.endswith(body), "the body should be generated unchanged:\n" + text)


# ------------------------------------------------------------------ more places for a file that is not carried

CARRY = "paths the generator does not carry"


@case("visible file in a skill folder stops the run")
def visible_file(ctx):
    # Proves a stray file beside SKILL.md is refused when it is not hidden either.
    rel = "skills/finance/alpha-skill/extra.txt"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, CARRY, "    " + rel)


@case("file directly in a category folder stops the run")
def category_file(ctx):
    # Proves a file at skills/<category>/<file> is refused and named, not dropped.
    rel = "skills/finance/notes.md"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, CARRY, "    " + rel)


@case("hidden file directly in a category folder stops the run")
def category_hidden_file(ctx):
    # Proves a dot-file at skills/<category>/ is refused and named too.
    rel = "skills/finance/.env"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, CARRY, "    " + rel)


@case("file directly in skills stops the run")
def top_file(ctx):
    # Proves a file at skills/<file> is refused and named.
    rel = "skills/notes.md"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, CARRY, "    " + rel)


@case("hidden category folder stops the run")
def hidden_category(ctx):
    # Proves a hidden folder at skills/ is refused with the files it holds.
    rel = "skills/.tooling/cache/notes.md"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, CARRY, "    " + rel)


@case("hidden skill folder stops the run")
def hidden_skill_folder(ctx):
    # Proves a hidden folder in a category is refused with the files it holds.
    rel = "skills/finance/.drafts/notes.md"
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, CARRY, "    " + rel)


@case("folder without a skill file stops the run")
def folder_without_skill(ctx):
    # Proves a folder at skills/<category>/<name>/ with no SKILL.md is refused and named.
    fx = Fixture(ctx, {"skills/finance/gamma-skill/notes.md": "x\n"})
    ctx.stops(fx, STOP, "that hold no SKILL.md", "    skills/finance/gamma-skill/")


# ------------------------------------------------------------------ the two count stops

# "The count does not close" has no case: since a FOLDER named .DS_Store is refused with
# its paths, no source layout reaches that stop (it stays as a guard against a future listing bug).

@case("exclusion that names no source skill stops the run")
def stale_exclusion(ctx):
    # Proves an EXCLUDE name that the source no longer holds cannot stay in silence.
    fx = Fixture(ctx, drop=("skills/meta-skills/skill-file-reviewer/SKILL.md",))
    want = STOP + " EXCLUDE names skills that are not in the source: skill-file-reviewer"
    text = ctx.stops(fx, want)
    ctx.check(text.startswith(STOP), "the message should start with %r, it is:\n%s" % (STOP, text.strip()))


@case("quick: a description naming another vendor's product stops the run")
def quick_foreign(ctx):
    # A Quick user must not be told a skill works with a product Quick does not have.
    fx = Fixture(ctx, extra={"skills/meetings/gamma-skill/SKILL.md":
                             skill("gamma-skill", "Drafts a Copilot summary. Use when asked.")})
    ctx.stops(fx, "gamma-skill: description names 'Copilot'")


@case("quick: an allowlisted product name is accepted")
def quick_foreign_ok(ctx):
    # The allowlist is the only way past the stop, and it must work.
    fx = Fixture(ctx, extra={"skills/it/sharepoint-review-sweeper/SKILL.md":
                             skill("sharepoint-review-sweeper", "Reviews SharePoint pages. Use when asked.")})
    code, text = fx.run()
    ctx.check(code == 0, "an allowlisted skill should generate, the run said:\n%s" % text.strip())


@case("quick: a hand-tagged skill shows what it can also read")
def quick_reach(ctx):
    # QUICK_REACH reaches the README: the row of a tagged skill names the source in its own column.
    fx = Fixture(ctx, extra={"skills/productivity/inbox-triage/SKILL.md": skill("inbox-triage")})
    code, text = fx.run()
    ctx.check(code == 0, "the run should succeed, it said:\n%s" % text.strip())
    rows = [l for l in (fx.marker("skill-directory") or "").splitlines() if "/inbox-triage/SKILL.md)" in l]
    ctx.check(len(rows) == 1 and "| email |" in rows[0],
              "the inbox-triage row should hold '| email |', it is %r" % rows)


# ------------------------------------------------------------------ second runs
#
# A fresh target cannot show what a run removes, or what --check calls drift when
# a file is there that should not be. These cases generate, change something,
# then check and generate again.

def generated(ctx):
    fx = Fixture(ctx)
    ctx.ok_run(fx)
    clean(ctx, fx, "before the change")
    return fx


def clean(ctx, fx, when):
    code, text = fx.run("--check")
    ctx.check(code == 0 and text.strip().endswith("CHECK: clean"), "--check should be clean %s:\n%s" % (when, text))


def drift(ctx, fx, *lines):
    """Require --check to exit 1, report drift and print each line."""
    code, text = fx.run("--check")
    ctx.check(code == 1, "--check should exit 1, it exited %s:\n%s" % (code, text))
    ctx.check("CHECK: DRIFT, run tools/generate.py" in text, "--check should report drift:\n" + text)
    for line in lines:
        ctx.check(line + "\n" in text, "--check should print %r:\n%s" % (line, text))
    return text


@case("second run: a skill removed from the source disappears")
def second_run_removed_skill(ctx):
    # Proves a skill deleted upstream leaves skills/, dist/skills/, the manifest and the README.
    fx = generated(ctx)
    shutil.rmtree(str(fx.src / "skills" / "meetings" / "beta-skill"))
    drift(ctx, fx, "  removed: skills/meetings/beta-skill/SKILL.md", "  removed: dist/skills/beta-skill.zip")
    printed = ctx.ok_run(fx)
    ctx.check(not (fx.tgt / "skills" / "meetings").exists(), "the folder of the removed skill should be gone")
    left = sorted(p.name for p in (fx.tgt / "dist" / "skills").iterdir())
    ctx.check(left == ["alpha-skill.zip"], "only the archive of the skill that is left should stay, got %s" % left)
    names = [r["name"] for r in fx.manifest()["skills"]]
    ctx.check(names == ["alpha-skill"], "the manifest should list alpha-skill only, got %s" % names)
    ctx.check(fx.marker("n-skills") == "1", "the README skill count should be 1, it is %r" % fx.marker("n-skills"))
    ctx.check("skills   added 0  changed 0  removed 1" in printed and "archives added 0  changed 0  removed 1" in printed,
              "the run should print one removal in each tree:\n" + printed)
    clean(ctx, fx, "after the second run")


@case("second run: a stray file under skills is drift and is removed")
def second_run_stray_skill_file(ctx):
    # Proves a file no run would write, under skills/, is drift for --check and is deleted by a run.
    fx = generated(ctx)
    stray = fx.tgt / "skills" / "finance" / "old-notes.md"
    stray.write_text("left over\n", encoding="utf-8")
    text = drift(ctx, fx, "  removed: skills/finance/old-notes.md")
    ctx.check(text.count("\n") == 2, "--check should name the stray file and nothing else:\n" + text)
    ctx.ok_run(fx)
    ctx.check(not stray.exists(), "the run should delete the stray file")
    clean(ctx, fx, "after the second run")


@case("second run: a stray file under dist/skills is drift and is removed")
def second_run_stray_archive(ctx):
    # Proves an archive no run would write is drift for --check and is deleted by a run.
    fx = generated(ctx)
    stray = fx.tgt / "dist" / "skills" / "old-skill.zip"
    stray.write_bytes(b"PK")
    text = drift(ctx, fx, "  removed: dist/skills/old-skill.zip")
    ctx.check(text.count("\n") == 2, "--check should name the stray archive and nothing else:\n" + text)
    ctx.ok_run(fx)
    ctx.check(not stray.exists(), "the run should delete the stray archive")
    clean(ctx, fx, "after the second run")


def stale_folder_case(ctx, rel, top):
    fx = generated(ctx)
    (fx.tgt / rel).mkdir(parents=True)
    text = drift(ctx, fx, "  stale directory: %s/" % top)
    ctx.check(text.count("\n") == 2, "--check should name the top of the empty folder and nothing else:\n" + text)
    printed = ctx.ok_run(fx)
    ctx.check("pruned stale directory: %s/" % top in printed, "the run should say what it pruned:\n" + printed)
    ctx.check(not (fx.tgt / top).exists(), "the run should remove the empty folder")
    clean(ctx, fx, "after the second run")


@case("second run: an empty folder under skills is drift and is pruned")
def second_run_stale_skill_folder(ctx):
    # Proves a left-over folder with no file in it is seen and removed, from its top.
    stale_folder_case(ctx, "skills/old-category/old-skill", "skills/old-category")


@case("second run: an empty folder under dist/skills is drift and is pruned")
def second_run_stale_archive_folder(ctx):
    # Proves the same for the archive folder.
    stale_folder_case(ctx, "dist/skills/old-skill", "dist/skills/old-skill")


@case("second run: a changed source text reaches every output")
def second_run_changed_text(ctx):
    # Proves a correction upstream is written over the generated file, the archive, the manifest and the README.
    fx = generated(ctx)
    write_files(fx.src, {"skills/meetings/beta-skill/SKILL.md": skill("beta-skill", "Does another thing. Use when asked.")})
    drift(ctx, fx, "  changed: skills/meetings/beta-skill/SKILL.md", "  changed: dist/skills/beta-skill.zip",
          "  changed: MANIFEST.json", "  changed: README.md (a marker value differs from what a run would write)")
    ctx.ok_run(fx)
    text = fx.out("skills/meetings/beta-skill/SKILL.md")
    ctx.check("\n  Does another thing. Use when asked.\n---" in text, "the generated file should hold the new description:\n" + text)
    with zipfile.ZipFile(fx.tgt / "dist" / "skills" / "beta-skill.zip") as zf:
        ctx.check(zf.read("beta-skill/SKILL.md").decode("utf-8") == text, "the archive should hold the new text")
    ctx.check(fx.table_cell("meetings", "beta-skill") == "Does another thing.",
              "the README row should hold the new text, it is %r" % fx.table_cell("meetings", "beta-skill"))
    clean(ctx, fx, "after the second run")


def unlink(path):
    path.unlink()


@case("check: a missing skill file is drift")
def check_missing_skill(ctx):
    # Proves --check sees a generated file that was deleted.
    rel = "skills/finance/alpha-skill/SKILL.md"
    drift_case(ctx, rel, unlink, "  added: " + rel)


@case("check: a missing archive is drift")
def check_missing_archive(ctx):
    # Proves --check sees an archive that was deleted.
    rel = "dist/skills/alpha-skill.zip"
    drift_case(ctx, rel, unlink, "  added: " + rel)


# ------------------------------------------------------------------ more forms of the dirty flag

def dirty_case(ctx, extra, want):
    """Commit the source, add files that are never committed, generate, read the flag."""
    fx = Fixture(ctx, commit=True)
    write_files(fx.src, extra)
    printed = ctx.ok_run(fx)
    got = fx.manifest()["generated_from"]["dirty"] if (fx.tgt / "MANIFEST.json").is_file() else "no manifest"
    ctx.check(got is want, "the manifest should record dirty: %s, it records %r" % (want, got))
    ctx.check(("WARNING: the source has uncommitted changes under skills/" in printed) is want,
              "the warning should %s printed:\n%s" % ("be" if want else "not be", printed))
    return fx


@case("dirty: a new reference file that was never committed is recorded")
def dirty_new_reference(ctx):
    # Proves a file git does not track yet counts: it is generated from, so the commit does not hold it.
    fx = dirty_case(ctx, {"skills/finance/alpha-skill/references/new.md": "# New\n\nNever committed.\n"}, True)
    ctx.check((fx.tgt / "skills/finance/alpha-skill/references/new.md").is_file(), "the new reference file should be generated")


@case("dirty: a new skill that was never committed is recorded")
def dirty_new_skill(ctx):
    # Proves a whole skill folder git does not track yet counts as well.
    fx = dirty_case(ctx, {"skills/meetings/gamma-skill/SKILL.md": skill("gamma-skill")}, True)
    ctx.check((fx.tgt / "skills/meetings/gamma-skill/SKILL.md").is_file(), "the new skill should be generated")


@case("dirty: a change outside skills is not recorded")
def dirty_outside_skills(ctx):
    # Proves the flag is about skills/ only: nothing else in the source is generated from.
    dirty_case(ctx, {"NOTES.md": "Never committed, never generated from.\n"}, False)


@case("source without git is recorded as unknown")
def source_without_git(ctx):
    # Proves a source that is not a repository gives commit UNKNOWN and dirty null, not dirty false.
    fx = Fixture(ctx)
    ctx.ok_run(fx)
    got = fx.manifest()["generated_from"]
    ctx.check(got["commit"] == "UNKNOWN", "the commit should be UNKNOWN, it is %r" % got["commit"])
    ctx.check(got["dirty"] is None, "dirty should be null when git cannot say, it is %r" % got["dirty"])


# ------------------------------------------------------------------ more forms of the one-liner

@case("one-liner: a long first sentence is kept whole")
def one_liner_long_sentence(ctx):
    # Proves the first sentence is used whatever its length, and that it is the first sentence only.
    first = " ".join(["ledger"] * 60) + "."
    cell = one_liner_cell(ctx, first + " Then it lists the gaps. Use when closing.")
    ctx.check(cell == first, "the cell should be the 60 words of the first sentence (%s characters), it is "
              "%s characters: %r" % (len(first), len(cell or ""), cell))


@case("one-liner: a late colon still ends the line")
def one_liner_late_colon(ctx):
    # Proves the colon ends the line at any distance: there is no limit to forget.
    words = " ".join(["ledger"] * 30)
    cell = one_liner_cell(ctx, words + ": totals")
    ctx.check(cell == words + ".", "the cell should stop at the colon, it is %r" % cell)


@case("one-liner: a closing full stop is not doubled")
def one_liner_full_stop(ctx):
    # Proves a description that already ends with a full stop gets no second one.
    cell = one_liner_cell(ctx, "Sorts the inbox by sender.")
    ctx.check(cell == "Sorts the inbox by sender.", "the cell should end with one full stop, it is %r" % cell)


@case("one-liner: a colon inside brackets does not end the line")
def one_liner_bracket_colon(ctx):
    # Proves a colon inside brackets is not an end: a cut there would leave a bracket open.
    text = "Sorts the inbox (rule: by sender) into folders"
    cell = one_liner_cell(ctx, text)
    ctx.check(cell == text + ".", "the cell should be the whole text and a full stop, it is %r" % cell)


@case("one-liner: a colon with no space after it does not end the line")
def one_liner_time_colon(ctx):
    # Proves a colon inside a time or a ratio is not an end.
    text = "Books the 10:30 slot for the review"
    cell = one_liner_cell(ctx, text)
    ctx.check(cell == text + ".", "the cell should be the whole text and a full stop, it is %r" % cell)


@case("one-liner: a colon after the first sentence is not used")
def one_liner_colon_after_sentence(ctx):
    # Proves the sentence is cut first and the colon is looked for inside it only.
    cell = one_liner_cell(ctx, "Sorts the inbox. Then it lists three things: senders, dates and sizes.")
    ctx.check(cell == "Sorts the inbox.", "the cell should be the first sentence, it is %r" % cell)


# ------------------------------------------------------------------ the directory a reader uses
#
# The list of skills in the README is read by people who will upload one skill and write no code.
# A row shows the title AWS Quick shows, links it to the text of the skill, and gives a link that
# saves the zip in one click. An index of the areas of work stands above the first table.

DOWNLOAD = "https://github.com/kesslernity/awesome-aws-quick-skills/raw/main/dist/skills/%s.zip"


@case("directory: a row names the skill, links to its text and to a direct download")
def directory_row(ctx):
    # Proves the row carries the display name, a link to SKILL.md and the address that downloads the zip.
    fx = Fixture(ctx)
    ctx.ok_run(fx)
    row = fx.table_row("finance", "alpha-skill")
    if not ctx.check(row is not None, "the row of alpha-skill should link to skills/finance/alpha-skill/SKILL.md "
                     "and end with a Download link, the directory is:\n%s" % fx.marker("skill-directory")):
        return
    ctx.check(row[0] == "Alpha Skill", "the row should show the display name, it shows %r" % row[0])
    ctx.check(row[2] == DOWNLOAD % "alpha-skill", "the Download link should be the direct address, it is %r" % row[2])


@case("directory: an index of the areas stands above the first table")
def directory_index(ctx):
    # Proves a reader gets one line of links to the areas before the first table.
    fx = Fixture(ctx)
    ctx.ok_run(fx)
    lines = [l for l in (fx.marker("skill-directory") or "").splitlines() if l.strip()]
    want = "Jump to: [Finance (1)](#finance-1) · [Meetings (1)](#meetings-1)"
    ctx.check(bool(lines) and lines[0] == want, "the first line of the directory should be %r, it is %r"
              % (want, lines[0] if lines else None))


@case("directory: an index link drops punctuation as GitHub does")
def directory_anchor(ctx):
    # Proves the address of a heading with a comma, an ampersand and brackets is the one GitHub gives it.
    fx = Fixture(ctx, {"skills/engineering-pfd-to-pid/delta-skill/SKILL.md": skill("delta-skill")})
    ctx.ok_run(fx)
    want = "[Engineering, process diagrams (PFD to P&ID) (1)](#engineering-process-diagrams-pfd-to-pid-1)"
    text = fx.marker("skill-directory") or ""
    ctx.check(want in text, "the index should hold %r, its first lines are:\n%s" % (want, text[:400]))


def row_order(ctx, fx, first, second):
    """Both rows are in the meetings table and the first stands above the second."""
    ctx.ok_run(fx)
    lines = (fx.marker("skill-directory") or "").splitlines()
    at = [[i for i, l in enumerate(lines) if "skills/meetings/%s/SKILL.md" % n in l] for n in (first, second)]
    if not ctx.check(len(at[0]) == 1 and len(at[1]) == 1, "each of %s and %s should have one row, found %s"
                     % (first, second, at)):
        return
    ctx.check(at[0][0] < at[1][0], "%s should stand above %s, the rows are at lines %s" % (first, second, at))


@case("directory: rows follow the order of the names shown")
def directory_order(ctx):
    # Proves rows are sorted by the title a reader sees, not by the folder name.
    fx = Fixture(ctx, {"skills/meetings/aaa-skill/SKILL.md": skill("aaa-skill", body="# Zulu notes\n\nBody text.\n")})
    row_order(ctx, fx, "beta-skill", "aaa-skill")


@case("directory: the order of rows ignores letter case")
def directory_order_case(ctx):
    # Proves a title that starts with a small letter is not sent below every capital.
    fx = Fixture(ctx, {"skills/meetings/zzz-skill/SKILL.md": skill("zzz-skill", body="# apple pack\n\nBody text.\n")})
    row_order(ctx, fx, "zzz-skill", "beta-skill")


# ------------------------------------------------------------------ the count a reader is shown
#
# The README marker and the badge show a floor rounded down to the ten, with a plus sign.
# Under ten skills the exact number is shown with no plus sign. MANIFEST.json stays exact.

def count_case(ctx, n, shown):
    """A source of n generated skills and the excluded one. Checks the n-skills marker."""
    extra = dict(("skills/bulk/s-%02d/SKILL.md" % i, skill("s-%02d" % i)) for i in range(1, n + 1))
    fx = Fixture(ctx, extra, drop=[k for k in base_source() if "skill-file-reviewer" not in k])
    ctx.ok_run(fx)
    made = len(list((fx.tgt / "skills").rglob("SKILL.md"))) if (fx.tgt / "skills").is_dir() else 0
    ctx.check(made == n, "the fixture should generate %d skills, it generated %d" % (n, made))
    ctx.check(fx.marker("n-skills") == shown,
              "with %d skills the README should show %r, it shows %r" % (n, shown, fx.marker("n-skills")))
    return fx


@case("count: 1 skill is shown as 1")
def count_1(ctx):
    # Proves that under ten the exact number is shown, with no plus sign and no zero.
    count_case(ctx, 1, "1")


@case("count: 9 skills are shown as 9")
def count_9(ctx):
    # Proves the last number under ten is still exact.
    count_case(ctx, 9, "9")


@case("count: 10 skills are shown as 10+")
def count_10(ctx):
    # Proves the plus sign starts at ten.
    count_case(ctx, 10, "10+")


@case("count: 19 skills are shown as 10+")
def count_19(ctx):
    # Proves the count is rounded down, not to the nearest ten and not left exact.
    count_case(ctx, 19, "10+")


@case("count: 20 skills are shown as 20+")
def count_20(ctx):
    # Proves the step is ten: the next floor is reached at twenty.
    count_case(ctx, 20, "20+")


@case("count: the badge address carries %2B")
def count_badge(ctx):
    # Proves the badge shows the same floor, with the plus sign written %2B in the address.
    fx = count_case(ctx, 19, "10+")
    ctx.check(fx.marker("badge-skills") == BADGE % "10%2B", "the badge should hold 10%%2B, it is %r" % fx.marker("badge-skills"))
    fx = count_case(ctx, 9, "9")
    ctx.check(fx.marker("badge-skills") == BADGE % "9", "the badge should hold 9, it is %r" % fx.marker("badge-skills"))


@case("count: the manifest keeps the exact count")
def count_manifest(ctx):
    # Proves the rounding is for the reader only: MANIFEST.json holds 19 and the printed line says 19.
    fx = count_case(ctx, 19, "10+")
    man = fx.manifest()
    ctx.check(man["skill_count"] == 19, "skill_count should be 19, it is %r" % man["skill_count"])
    ctx.check(len(man["skills"]) == 19, "the manifest should list 19 skills, it lists %d" % len(man["skills"]))
    ctx.check(man["source_skill_count"] == 20, "source_skill_count should be 20, it is %r" % man["source_skill_count"])


# ------------------------------------------------------------------ .DS_Store: the file is junk, a folder is not

def ds_store_folder(ctx, rel):
    ctx.stops(Fixture(ctx, {rel: "x\n"}), STOP, CARRY, "    " + rel)


@case("ds_store folder at skills stops the run")
def ds_store_folder_top(ctx):
    # Proves a FOLDER named .DS_Store at skills/ is refused with its path, not skipped as junk.
    ds_store_folder(ctx, "skills/.DS_Store/notes.md")


@case("ds_store folder in a category stops the run")
def ds_store_folder_category(ctx):
    # Proves the same in a category, for a plain file and for a SKILL.md, which is named by its path.
    ds_store_folder(ctx, "skills/finance/.DS_Store/notes.md")
    rel = "skills/finance/.DS_Store/SKILL.md"
    ctx.stops(Fixture(ctx, {rel: skill("delta-skill")}), STOP, CARRY, "    " + rel)


@case("ds_store folder in a skill folder stops the run")
def ds_store_folder_skill(ctx):
    # Proves the same beside SKILL.md.
    ds_store_folder(ctx, "skills/finance/alpha-skill/.DS_Store/notes.md")


@case("ds_store folder in references stops the run")
def ds_store_folder_references(ctx):
    # Proves the same under references/.
    ds_store_folder(ctx, "skills/finance/alpha-skill/references/.DS_Store/notes.md")


@case("ds_store in the generated tree is left alone")
def ds_store_generated_tree(ctx):
    # Proves a .DS_Store that Finder writes under skills/ or dist/skills/ is no drift and is not deleted.
    fx = generated(ctx)
    junk = [fx.tgt / "skills" / ".DS_Store", fx.tgt / "skills" / "finance" / "alpha-skill" / ".DS_Store",
            fx.tgt / "dist" / "skills" / ".DS_Store"]
    for p in junk:
        p.write_bytes(b"\x00\x01")
    code, text = fx.run("--check")
    ctx.check(code == 0 and text.strip() == "CHECK: clean", "--check should be clean and name nothing:\n" + text)
    printed = ctx.ok_run(fx)
    ctx.check("skills   added 0  changed 0  removed 0" in printed and "archives added 0  changed 0  removed 0" in printed,
              "the run should remove nothing:\n" + printed)
    for p in junk:
        ctx.check(p.is_file(), "%s should still be there after a run" % p.relative_to(fx.tgt))


@case("second run: a folder that holds only ds_store is pruned")
def second_run_ds_store_only_folder(ctx):
    # Proves .DS_Store does not keep a left-over folder alive: it is drift and a run prunes it.
    fx = generated(ctx)
    write_files(fx.tgt, {"skills/old-category/.DS_Store": b"\x00\x01"})
    text = drift(ctx, fx, "  stale directory: skills/old-category/")
    ctx.check(text.count("\n") == 2, "--check should name the folder and nothing else:\n" + text)
    printed = ctx.ok_run(fx)
    ctx.check("pruned stale directory: skills/old-category/" in printed, "the run should say what it pruned:\n" + printed)
    ctx.check(not (fx.tgt / "skills" / "old-category").exists(), "the run should remove the folder")
    clean(ctx, fx, "after the second run")


@case("ds_store under overrides is ignored")
def ds_store_overrides(ctx):
    # Proves a .DS_Store in an override folder is not taken for an override that matches nothing.
    fx = Fixture(ctx)
    write_files(fx.tgt, {"overrides/alpha-skill/.DS_Store": b"\x00\x01",
                         "overrides/alpha-skill/references/.DS_Store": b"\x00\x01"})
    ctx.ok_run(fx)
    if (fx.tgt / "MANIFEST.json").is_file():
        ctx.check(fx.record("alpha-skill")["overridden"] == [], "nothing should be recorded as overridden")


# ------------------------------------------------------------------ more forms of an override that matches nothing

NO_MATCH = "Overrides that match nothing"


@case("override file with a mistyped name stops the run")
def override_mistyped_file(ctx):
    # Proves a correction saved under a wrong file name, in a correctly named folder, cannot hide.
    for name in ("descripton.txt", "patch.jsn"):
        fx = Fixture(ctx)
        write_files(fx.tgt, {"overrides/alpha-skill/" + name: "A corrected description.\n"})
        ctx.stops(fx, STOP, NO_MATCH, "overrides/alpha-skill/%s is not used" % name)


@case("override reference file the source skill does not have stops the run")
def override_unknown_reference(ctx):
    # Proves an override of a reference file is refused when the source skill has no file of that name.
    fx = Fixture(ctx)
    write_files(fx.tgt, {"overrides/alpha-skill/references/note.md": "# Notes\n\nCorrected.\n"})
    ctx.stops(fx, STOP, NO_MATCH, "overrides/alpha-skill/references/note.md is not used")


@case("overrides that match are applied")
def overrides_applied(ctx):
    # Proves the three kinds of override that do match are accepted, applied and recorded.
    fx = Fixture(ctx)
    write_files(fx.tgt, {
        "overrides/alpha-skill/description.txt": "A corrected description.\n",
        "overrides/alpha-skill/patch.json": json.dumps([{"old": "Body text.", "new": "Corrected body.", "why": "test"}]),
        "overrides/alpha-skill/references/notes.md": "# Notes\n\nCorrected reference.\n",
    })
    ctx.ok_run(fx)
    text = fx.out("skills/finance/alpha-skill/SKILL.md")
    ctx.check("\n  A corrected description.\n---" in text, "the description override should be applied:\n" + text)
    ctx.check(text.endswith("\n\nCorrected body.\n"), "the body patch should be applied:\n" + text)
    ctx.check(fx.out("skills/finance/alpha-skill/references/notes.md") == "# Notes\n\nCorrected reference.\n",
              "the reference override should be applied")
    got = fx.record("alpha-skill")["overridden"]
    ctx.check(got == ["description", "body patch 0: test", "references/notes.md"], "the manifest should record the three overrides, got %s" % got)


# ------------------------------------------------------------------ the body patch file

PATCH = "overrides/alpha-skill/patch.json"
NOT_JSON = STOP + " overrides/alpha-skill/patch.json is not valid JSON: "
NOT_EDITS = (STOP + " overrides/alpha-skill/patch.json must be a list of edits, each with three text "
             "values that are not empty: old, new and why")
GOOD_EDIT = {"old": "Body text.", "new": "Corrected body.", "why": "the source names the wrong step"}


def patch_fixture(ctx, data, body=None):
    """A fixture whose alpha-skill has a patch.json. Text and bytes are written as given, the rest as JSON."""
    extra = None
    if body is not None:
        extra = {"skills/finance/alpha-skill/SKILL.md": skill("alpha-skill", LONG_DESC, body)}
    fx = Fixture(ctx, extra)
    write_files(fx.tgt, {PATCH: data if isinstance(data, (str, bytes)) else json.dumps(data)})
    return fx


def patch_refused(ctx, data, message):
    """The run must stop with that message, with no traceback, and write nothing."""
    text = ctx.stops(patch_fixture(ctx, data), message)
    ctx.check("Traceback" not in text, "a bad patch file should get a message, not a traceback:\n" + text.strip())


def edit_without(key):
    return dict((k, v) for k, v in GOOD_EDIT.items() if k != key)


@case("patch file that is not JSON stops the run")
def patch_not_json(ctx):
    # Proves a patch file cut short, and one that is not UTF-8, are refused with a message that names the file.
    patch_refused(ctx, '[{"old": "Body text.", "new": "Corrected body.", ', NOT_JSON)
    patch_refused(ctx, b'[{"old": "Body text.", "new": "Caf\xe9.", "why": "test"}]', NOT_JSON)


@case("patch entry with no why stops the run")
def patch_no_why(ctx):
    # Proves an edit that does not say why is refused: the manifest could not record it.
    patch_refused(ctx, [edit_without("why")], NOT_EDITS)


@case("patch entry whose why is not text stops the run")
def patch_why_not_text(ctx):
    # Proves a value that is there but is a number, not a text, is refused.
    patch_refused(ctx, [dict(GOOD_EDIT, why=7)], NOT_EDITS)


@case("patch entry whose old is an empty text stops the run")
def patch_empty_old(ctx):
    # Proves an empty old is refused as a malformed file, before it is counted against the body.
    patch_refused(ctx, [dict(GOOD_EDIT, old="")], NOT_EDITS)


@case("patch file that is not a list stops the run")
def patch_not_a_list(ctx):
    # Proves a JSON object in place of the list is refused: one edit with no list around it, and an empty object.
    patch_refused(ctx, GOOD_EDIT, NOT_EDITS)
    patch_refused(ctx, {}, NOT_EDITS)
    patch_refused(ctx, ["Body text."], NOT_EDITS)


@case("patch that matches once is applied and recorded with its why")
def patch_applied(ctx):
    # Control: proves a well-formed patch, alone, is applied, recorded with its why, and leaves --check clean.
    fx = patch_fixture(ctx, [GOOD_EDIT])
    ctx.ok_run(fx)
    path = fx.tgt / "skills/finance/alpha-skill/SKILL.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    ctx.check(text.endswith("\n# Alpha Skill\n\nCorrected body.\n"), "the body patch should be applied:\n" + text)
    ctx.check("Body text." not in text, "the old text should be gone:\n" + text)
    got = fx.record("alpha-skill")["overridden"] if (fx.tgt / "MANIFEST.json").is_file() else None
    ctx.check(got == ["body patch 0: the source names the wrong step"],
              "the manifest should record the patch under the skill with its why, got %s" % got)
    if (fx.tgt / "MANIFEST.json").is_file():
        ctx.check(fx.record("beta-skill")["overridden"] == [], "a skill with no override should record none")
    code, printed = fx.run("--check")
    ctx.check(code == 0 and printed.strip().endswith("CHECK: clean"),
              "--check straight after the run should be clean:\n" + printed)


def patch_count_case(ctx, body, old, times):
    fx = patch_fixture(ctx, [dict(GOOD_EDIT, old=old)], body)
    ctx.stops(fx, "alpha-skill: patch 0 matches %d times, it must match exactly once." % times)


@case("patch that matches zero times stops the run")
def patch_matches_zero(ctx):
    # Proves a patch whose old text is no longer in the body is refused: the source moved on.
    patch_count_case(ctx, None, "Text the body does not hold.", 0)


@case("patch that matches twice stops the run")
def patch_matches_twice(ctx):
    # Proves a patch whose old text is in the body twice is refused: it does not say which one.
    patch_count_case(ctx, "# Alpha Skill\n\nSame line.\n\nSame line.\n", "Same line.", 2)


# ------------------------------------------------------------------ override text is shipped as written

OV_REF = "overrides/alpha-skill/references/notes.md"
OV_DESC = "overrides/alpha-skill/description.txt"


@case("override reference file with the phrase outside code stops the run")
def override_reference_leftover(ctx):
    # Proves an override reference file is not rewritten and is still read by the leftover check.
    fx = Fixture(ctx)
    write_files(fx.tgt, {OV_REF: "# Notes\n\nUse the declarative agent here.\n"})
    ctx.stops(fx, STOP, LEFT, "alpha-skill: references/notes.md line 3: 'declarative agent'")


@case("override description with the phrase outside code stops the run")
def override_description_leftover(ctx):
    # Proves an override description is not rewritten and is still read by the leftover check.
    fx = Fixture(ctx)
    write_files(fx.tgt, {OV_DESC: "Reviews a declarative agent before release. Use when shipping.\n"})
    ctx.stops(fx, STOP, LEFT, "alpha-skill: description: 'declarative agent'")


@case("override text with the phrase in code is shipped as written")
def override_shipped_as_written(ctx):
    # Proves the text of an override reaches the output unchanged, and that only the source text counts as rewritten.
    reference = "# Notes\n\nSet `declarative agent` here.\n\n```yaml\nkind: declarative agent\n```\n"
    fx = Fixture(ctx, {"skills/finance/alpha-skill/SKILL.md":
                       skill("alpha-skill", "Reviews declarative agents before release. Use when shipping."),
                       "skills/finance/alpha-skill/references/notes.md": "# Notes\n\nOpen the declarative agent file.\n"})
    write_files(fx.tgt, {OV_DESC: "Sets the `declarative agent` kind. Use when asked.\n", OV_REF: reference})
    ctx.ok_run(fx)
    path = fx.tgt / "skills/finance/alpha-skill/SKILL.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    ctx.check("\n  Sets the `declarative agent` kind. Use when asked.\n---" in text,
              "the override description should ship as written:\n" + text)
    got = reference_text(fx)
    ctx.check(got == reference, "the override reference file should ship as written:\n" + got)
    if (fx.tgt / "MANIFEST.json").is_file():
        rec = fx.record("alpha-skill")
        ctx.check(rec["overridden"] == ["description", "references/notes.md"],
                  "the manifest should record the two overrides, got %s" % rec["overridden"])
        ctx.check(rec["terms_rewritten"] == ["declarative agents"],
                  "only the source description counts as rewritten (the source reference file was replaced "
                  "before it was read), got %s" % rec["terms_rewritten"])


# ------------------------------------------------------------------ the description cap

def description_of(length):
    """A description of exactly that many characters, in whole words with single spaces."""
    text = ("ledger " * 200)[:length - 1] + "x"
    assert len(text) == length and " ".join(text.split()) == text
    return text


@case("description of 1025 characters stops the run")
def description_over_cap(ctx):
    # Proves a description one character over the cap of the Agent Skills specification is refused.
    fx = Fixture(ctx, {"skills/finance/alpha-skill/SKILL.md": skill("alpha-skill", description_of(1025))})
    ctx.stops(fx, "alpha-skill: description is 1025 characters, the cap is 1024")


@case("description of exactly 1024 characters is generated")
def description_at_cap(ctx):
    # Proves the cap itself is allowed: 1024 characters ship, with a headroom of 0.
    fx = Fixture(ctx, {"skills/finance/alpha-skill/SKILL.md": skill("alpha-skill", description_of(1024))})
    ctx.ok_run(fx)
    if (fx.tgt / "MANIFEST.json").is_file():
        rec = fx.record("alpha-skill")
        ctx.check(rec["description_chars"] == 1024 and rec["headroom"] == 0,
                  "the manifest should record 1024 characters and headroom 0, it records %s and %s"
                  % (rec["description_chars"], rec["headroom"]))
        front = yaml.safe_load(fx.out("skills/finance/alpha-skill/SKILL.md").split("\n---", 1)[0][4:])
        ctx.check(front["description"] == description_of(1024), "the folded description should read back whole")


@case("override description of 1025 characters stops the run")
def description_override_over_cap(ctx):
    # Proves the cap is checked on the text that ships: an override that is too long is refused too.
    fx = Fixture(ctx)
    write_files(fx.tgt, {"overrides/alpha-skill/description.txt": description_of(1025) + "\n"})
    ctx.stops(fx, "alpha-skill: description is 1025 characters, the cap is 1024")


# ------------------------------------------------------------------ the name in the front matter

def name_case(ctx, front_name):
    rel = "skills/finance/alpha-skill/SKILL.md"
    fx = Fixture(ctx, {rel: skill("alpha-skill", front="name: %s\ndescription: Does one thing." % front_name)})
    ctx.stops(fx, "%s: front matter name %r != folder 'alpha-skill'" % (fx.src / rel, front_name))


@case("front matter name that differs from the folder stops the run")
def name_differs(ctx):
    # Proves a SKILL.md whose name is not its folder name is refused, not generated under the folder name.
    name_case(ctx, "alpha-skil")


@case("front matter name that differs by letter case stops the run")
def name_differs_by_case(ctx):
    # Proves the comparison is exact: a difference of letter case is a difference.
    name_case(ctx, "Alpha-Skill")


# ------------------------------------------------------------------ a top folder that is itself a link

@case("source skills folder that is a link stops the run")
def link_skills_itself(ctx):
    # Proves a skills/ that is a link to a folder outside the source is refused, not walked into.
    fx = Fixture(ctx)
    (fx.root / "outside").mkdir()
    (fx.src / "skills").rename(fx.root / "outside" / "skills")
    os.symlink(str(fx.root / "outside" / "skills"), str(fx.src / "skills"))
    ctx.stops(fx, STOP, LINKS, "    %s\n" % (fx.src / "skills"))


@case("overrides folder that is a link stops the run")
def link_overrides_itself(ctx):
    # Proves an overrides/ that is a link is refused before any file in it is read.
    fx = Fixture(ctx)
    write_files(fx.root, {"outside/overrides/alpha-skill/description.txt": "A description from somewhere else.\n"})
    os.symlink(str(fx.root / "outside" / "overrides"), str(fx.tgt / "overrides"))
    ctx.stops(fx, STOP, LINKS, "    %s\n" % (fx.tgt / "overrides"))


@case("linked category folder stops the run")
def link_category(ctx):
    # Proves a category that is a link is refused by its own name, with nothing under it listed.
    fx = Fixture(ctx)
    write_files(fx.root, {"outside/extra/gamma-skill/SKILL.md": skill("gamma-skill")})
    link = fx.src / "skills" / "extra"
    os.symlink(str(fx.root / "outside" / "extra"), str(link))
    text = ctx.stops(fx, STOP, LINKS, "    %s\n" % link)
    ctx.check(str(link) + "/" not in text, "nothing under the linked folder should be listed")


# ------------------------------------------------------------------ --check when only the dirty flag differs

def provenance_only(ctx, fx, note):
    code, text = fx.run("--check")
    ctx.check(code == 0 and text.strip().endswith("CHECK: clean"),
              "--check should be clean when only provenance differs:\n" + text)
    ctx.check(note in text, "--check should print %r:\n%s" % (note, text))
    ctx.check("changed:" not in text, "--check should name no changed file:\n" + text)


@case("check: a source that turned dirty alone is clean")
def check_dirty_only(ctx):
    # Proves an uncommitted edit that changes no output is a note: same commit, dirty False then True.
    fx = Fixture(ctx, commit=True)
    ctx.ok_run(fx)
    ctx.check(fx.manifest()["generated_from"]["dirty"] is False, "the first run should record dirty: false")
    write_files(fx.src, {"skills/finance/alpha-skill/README.md": "Install notes, edited and not committed.\n"})
    provenance_only(ctx, fx, "note: source dirty is True, MANIFEST.json records False. Not a drift by itself.")


@case("check: a dirty source that was committed alone is clean")
def check_committed_only(ctx):
    # Proves the other direction: generated from a dirty source, then committed. Commit and flag both differ.
    fx = Fixture(ctx, commit=True)
    path = fx.src / "skills/finance/alpha-skill/SKILL.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nAn uncommitted line.\n", encoding="utf-8")
    ctx.ok_run(fx)
    ctx.check(fx.manifest()["generated_from"]["dirty"] is True, "the first run should record dirty: true")
    fx.commit_all()
    provenance_only(ctx, fx, "note: source dirty is False, MANIFEST.json records True. Not a drift by itself.")


# ------------------------------------------------------------------ a display name that needs escaping

def display_case(ctx, heading):
    fx = Fixture(ctx, {"skills/finance/alpha-skill/SKILL.md":
                       skill("alpha-skill", body="# %s\n\nBody text.\n" % heading)})
    ctx.stops(fx, "alpha-skill: display name %r needs escaping" % heading)


@case("display name with a double quote stops the run")
def display_quote(ctx):
    # Proves a heading with a double quote is refused: it would break the quoted display_name line.
    display_case(ctx, 'The "Fast" Close')


@case("display name with a backslash stops the run")
def display_backslash(ctx):
    # Proves a heading with a backslash is refused: YAML would read it as an escape.
    display_case(ctx, "Close C:\\Reports")


# ------------------------------------------------------------------ files that are not UTF-8

@case("reference file that is not UTF-8 is carried byte for byte")
def binary_reference(ctx):
    # Proves an image under references/ reaches the tree and the archive unchanged and is named as binary.
    data = b"\x89PNG\r\n\x1a\n\x00\xff\xfe declarative agent \r\n"
    rel = "skills/finance/alpha-skill/references/chart.png"
    fx = Fixture(ctx, {rel: data})
    ctx.ok_run(fx)
    ctx.check((fx.tgt / rel).is_file() and (fx.tgt / rel).read_bytes() == data,
              "the generated file should hold the same bytes as the source")
    zpath = fx.tgt / "dist" / "skills" / "alpha-skill.zip"
    if zpath.is_file():
        with zipfile.ZipFile(zpath) as zf:
            ctx.check("alpha-skill/references/chart.png" in zf.namelist()
                      and zf.read("alpha-skill/references/chart.png") == data,
                      "the archive should hold the same bytes as the source")
    if (fx.tgt / "MANIFEST.json").is_file():
        rec = fx.record("alpha-skill")
        ctx.check(rec["binary_reference_files"] == ["references/chart.png"],
                  "the manifest should name the file as binary, it has %s" % rec["binary_reference_files"])
        ctx.check(rec["reference_files"] == ["references/chart.png", "references/notes.md"],
                  "the manifest should list both reference files, it has %s" % rec["reference_files"])
        ctx.check(fx.record("beta-skill")["binary_reference_files"] == [], "a skill with no binary file should list none")


@case("skill file that is not UTF-8 stops the run")
def skill_not_utf8(ctx):
    # Proves a SKILL.md in another encoding is refused, not guessed at.
    rel = "skills/finance/alpha-skill/SKILL.md"
    fx = Fixture(ctx, {rel: skill("alpha-skill").encode("utf-8") + b"\nCaf\xe9.\n"})
    ctx.stops(fx, "%s: not UTF-8 text" % (fx.src / rel))



# ------------------------------------------------------------------ mutations

# (label, exact text in generate.py, replacement, the cases that must notice)
TERM_BODY_CASES = ("term: lower case",)
MUTATIONS = [
    ("display name no longer from the heading",
     "display = first_heading(body, skill_md)", "display = name", ("happy path",)),
    ("description no longer folded",
     'f"description: >-\\n{body}\\n---")', 'f"description: |-\\n{body}\\n---")', ("happy path",)),
    ("reference files no longer carried",
     "refs.append(ref)", "pass", ("happy path",)),
    ("archive entries deflated",
     "info.compress_type = zipfile.ZIP_STORED", "info.compress_type = zipfile.ZIP_DEFLATED", ("happy path",)),
    ("archive timestamp no longer pinned to 1980",
     "ZIP_TIME = (1980, 1, 1, 0, 0, 0)", "ZIP_TIME = (2026, 1, 1, 0, 0, 0)", ("happy path",)),
    ("manifest lists one skill only",
     '"skills": [staged[n]["record"] for n in sorted(staged)],',
     '"skills": [staged[n]["record"] for n in sorted(staged)[:1]],', ("happy path",)),
    ("README markers consumed on the first run",
     "text = pat.sub(lambda m: m.group(1) + value + m.group(2), text)",
     "text = pat.sub(lambda m: value, text)", ("happy path",)),
    ("exclusion list ignored",
     "if name in EXCLUDE:", "if False:", ("excluded skill is left out and counted",)),
    ("source count taken from the generated skills",
     '"source_skill_count": source_total,', '"source_skill_count": len(staged),',
     ("excluded skill is left out and counted",)),
    ("sub-folder of references no longer refused",
     "unexpected += paths_under(ref, src)", "pass", ("references sub-folder stops the run",)),
    ("other folders in a skill no longer refused",
     "unexpected += paths_under(entry, src)", "pass", ("scripts file stops the run",)),
    ("hidden reference file carried",
     'elif ref.is_file() and not ref.name.startswith("."):', "elif ref.is_file():",
     ("hidden file in references stops the run",)),
    ("stray file in a skill folder no longer refused",
     "unexpected.append(entry.relative_to(src).as_posix())", "pass",
     ("hidden file in a skill folder stops the run",)),
    (".DS_Store no longer ignored",
     'JUNK = ".DS_Store"', 'JUNK = ".DS_Store.off"', ("ds_store is ignored",)),
    ("skipped READMEs no longer counted",
     "readme_skipped += 1", "pass", ("source readme is skipped and counted",)),
    ("depth rule removed",
     "    if misplaced:", "    if False:", ("skill file at the wrong depth stops the run",)),
    ("links no longer refused",
     "    refuse_links(src)   ", "    pass                ",
     ("link to a file outside the source stops the run", "link to a file inside the source stops the run",
      "linked folder stops the run", "link under overrides stops the run")),
    ("linked files no longer listed",
     "for entry in dirnames + filenames:", "for entry in dirnames:",
     ("link to a file outside the source stops the run", "link to a file inside the source stops the run")),
    ("linked folders no longer listed",
     "for entry in dirnames + filenames:", "for entry in filenames:", ("linked folder stops the run",)),
    ("links under overrides no longer looked for",
     'found += [f"{ROOT}/{r}" for r in find_links(OVERRIDES, ROOT)]', "found += []",
     ("link under overrides stops the run",)),
    ("body no longer rewritten",
     "body, b_fired = retarget(body)", "b_fired = []", ("term: lower case",)),
    ("rewrite no longer ignores case",
     '(agents?)(?![\\w-])" % (SAME_PARA, SAME_PARA),\n    re.IGNORECASE)',
     '(agents?)(?![\\w-])" % (SAME_PARA, SAME_PARA),\n    0)', ("term: capital",)),
    ("capital first letter dropped",
     'head, word = "", noun[0].upper() + noun[1:]', 'head, word = "", noun', ("term: capital",)),
    ("article stays a",
     'head, word = ("An" if article == "A" else "an"), noun',
     'head, word = ("A" if article == "A" else "a"), noun', ("term: with an article",)),
    ("plural no longer matched",
     '(agents?)(?![\\w-])" %', '(agent)(?![\\w-])" %', ("term: plural",)),
    ("line break joined",
     'return "\\n" + indent + word', "return lead + word", ("term: split across one line break",)),
    ("space left before the kept line break",
     'return "\\n" + indent + word', 'return lead + "\\n" + indent + word',
     ("term: split across one line break",)),
    ("phrase matched across a blank line",
     'SAME_PARA = r"(?!\\n[^\\S\\n]*\\n)\\s"', 'SAME_PARA = r"\\s"', ("term: not across a blank line",)),
    ("inline code spans no longer protected",
     'for m in INLINE_CODE.finditer("".join(chars)):', "for m in ():",
     ("term: not inside an inline code span",)),
    ("fences no longer protected",
     "fence, fence_start = m.group(1), pos", "pass",
     ("term: not inside a fence", "term: not inside an indented fence", "term: not inside a tilde fence")),
    ("indented fence no longer a fence",
     'FENCE_OPEN = re.compile(r"^[ \\t]*(`{3,}|~{3,})")', 'FENCE_OPEN = re.compile(r"^(`{3,}|~{3,})")',
     ("term: not inside an indented fence",)),
    ("tilde fence no longer a fence",
     'FENCE_OPEN = re.compile(r"^[ \\t]*(`{3,}|~{3,})")', 'FENCE_OPEN = re.compile(r"^[ \\t]*(`{3,})")',
     ("term: not inside a tilde fence",)),
    ("one-line span opens a fence",
     'if m and not (m.group(1)[0] == "`" and "`" in line[m.end():]):', "if m:",
     ("term: a one-line triple-backtick span opens no fence",)),
    ("description no longer rewritten",
     'desc, d_fired = retarget(" ".join(fm["description"].split()))',
     'desc, d_fired = " ".join(fm["description"].split()), []', ("term: the description is covered",)),
    ("reference files no longer rewritten",
     "text, r_fired = retarget(text)", "r_fired = []", ("term: a reference file is covered",)),
    ("display name taken before the rewrite",
     "display = first_heading(body, skill_md)", "display = first_heading(raw.split('---', 2)[2], skill_md)",
     ("term: the display name heading is covered",)),
    ("leftover check removed",
     "    if leftovers:", "    if False:",
     ("leftover: a compound stops the run", "leftover: a phrase wrapped in a blockquote stops the run")),
    ("leftover check blind to compounds",
     'r"(?<![^\\W_])declarative(?:', 'r"(?<![^\\W_]|-)declarative(?:', ("leftover: a compound stops the run",)),
    ("leftover check blind to blockquote marks",
     "[\\s>*_])+agents?", "[\\s*_])+agents?", ("leftover: a phrase wrapped in a blockquote stops the run",)),
    ("check ignores the skill tree",
     "drift = bool(added or removed or changed or z_added", "drift = bool(z_added",
     ("check: a changed skill file is drift",)),
    ("check ignores changed archives",
     "or z_removed or z_changed", "or z_removed", ("check: a changed archive is drift",)),
    ("check ignores the manifest",
     "or stale or manifest_differs or readme_differs)", "or stale or readme_differs)",
     ("check: a changed manifest is drift",)),
    ("check ignores the README",
     "or stale or manifest_differs or readme_differs)", "or stale or manifest_differs)",
     ("check: a changed readme marker is drift",)),
    ("check treats a new source commit as drift",
     'manifest["generated_from"]["commit"] = old_commit', "pass",
     ("check: a new source commit alone is clean",)),
    ("dirty source never recorded",
     "dirty = None if status is None else bool(status.strip())",
     "dirty = None if status is None else False", ("dirty source is recorded",)),
    ("front matter values no longer required to be text",
     "if not isinstance(value, str) or not value.strip():", "if False:",
     ("name that is not text stops the run", "description that is not text stops the run")),
    ("unmatched override folder accepted",
     "if folder.name not in generated:", "if False:",
     ("override folder that matches no skill stops the run",)),
    ("letter case renames no longer applied to the skill tree",
     "fix_case(OUT, wanted)", "[]",
     ("category renamed by letter case converges", "skill folder renamed by letter case converges")),
    ("sentence ends at any full stop",
     'SENTENCE_END = re.compile(r"\\.(?= [A-Z])")', 'SENTENCE_END = re.compile(r"\\.(?= )")',
     ("one-liner: ends at the first sentence",)),
    ("Use when no longer cut",
     'description.split(" Use when")[0]', 'description.split(" Use when?")[0]',
     ("one-liner: cut before Use when",)),
    ("pointer no longer dropped from the description",
     "desc, d_dropped = drop_pointers(desc)", "d_dropped = 0",
     ("exclusion: a pointer to the excluded skill is dropped from the description",
      "exclusion: the manifest counts the pointers dropped")),
    ("pointer no longer dropped from the body",
     "body, b_dropped = drop_pointers(body)", "b_dropped = 0",
     ("exclusion: a pointer in the body is dropped", "exclusion: the manifest counts the pointers dropped")),
    ("pointer no longer dropped from a reference file",
     "text, r_dropped = drop_pointers(text)", "r_dropped = 0",
     ("exclusion: a pointer in a reference file is dropped, with backticks",)),
    ("pointer in backticks no longer matched",
     'rf",\\s+use\\s+`?(?:{_EXCLUDED})`?\\s+instead"', 'rf",\\s+use\\s+(?:{_EXCLUDED})\\s+instead"',
     ("exclusion: a pointer in a reference file is dropped, with backticks",)),
    ("pointers dropped not counted",
     '"excluded_pointers_dropped": dropped,', '"excluded_pointers_dropped": 0,',
     ("exclusion: the manifest counts the pointers dropped",)),
    ("mention of an excluded skill no longer stops the run",
     "    if named:\n", "    if False:\n",
     ("exclusion: another mention of the excluded skill stops the run",)),
    ("stop for a mention of an excluded skill no longer starts with STOP",
     'sys.exit("STOP, nothing written. A skill that is left out', 'sys.exit("A skill that is left out',
     ("exclusion: another mention of the excluded skill stops the run",)),
    ("excluded name matched inside a longer name",
     'rf"(?<![a-z0-9-])(?:{_EXCLUDED})(?![a-z0-9-])"', 'rf"(?:{_EXCLUDED})"',
     ("exclusion: a longer name that holds the excluded name is not a mention",)),
    ("colon no longer ends the line",
     'elif ch == ":" and depth == 0 and text[i + 1:i + 2] == " ":', "elif False:",
     ("one-liner: stops at the first colon", "one-liner: a late colon still ends the line")),
    ("a long line is cut again",
     'return text if text.endswith(".") else text + "."',
     'return text[:200] if text.endswith(".") else text[:200] + "."',
     ("one-liner: a long description is kept whole", "one-liner: a long first sentence is kept whole")),
    ("first sentence no longer cut",
     "if stop and stop.start() > 0:", "if False:",
     ("one-liner: ends at the first sentence", "one-liner: a long first sentence is kept whole",
      "one-liner: a colon after the first sentence is not used")),
    ("colon inside brackets ends the line",
     'elif ch == ":" and depth == 0 and text[i + 1:i + 2] == " ":', 'elif ch == ":" and text[i + 1:i + 2] == " ":',
     ("one-liner: a colon inside brackets does not end the line",)),
    ("colon with no space after it ends the line",
     'elif ch == ":" and depth == 0 and text[i + 1:i + 2] == " ":', 'elif ch == ":" and depth == 0:',
     ("one-liner: a colon with no space after it does not end the line",)),
    ("download link relative again",
     """f"[Download]({DOWNLOAD_BASE}{r['name']}.zip) |")""", """f"[Download](dist/skills/{r['name']}.zip) |")""",
     ("directory: a row names the skill, links to its text and to a direct download",)),
    ("row shows the folder name",
     "[{table_text(r['display_name'])}]", "[{table_text(r['name'])}]",
     ("directory: a row names the skill, links to its text and to a direct download",)),
    ("title links to the folder",
     """{r['name']}/SKILL.md) | \"""", """{r['name']}/) | \"""",
     ("directory: a row names the skill, links to its text and to a direct download",)),
    ("index of the areas removed",
     """lines = ["", "Jump to: " + " · ".join(f"[{titles[c]}](#{anchor(titles[c])})" for c in cats)]""", "lines = []",
     ("directory: an index of the areas stands above the first table",
      "directory: an index link drops punctuation as GitHub does")),
    ("index link keeps punctuation",
     'if ch.isalnum() or ch in " -_"', "if True",
     ("directory: an index link drops punctuation as GitHub does",)),
    ("rows sorted by folder name",
     'key=lambda r: r["display_name"].lower()', 'key=lambda r: r["name"]',
     ("directory: rows follow the order of the names shown",)),
    ("letter case decides the order of rows",
     'key=lambda r: r["display_name"].lower()', 'key=lambda r: r["display_name"]',
     ("directory: the order of rows ignores letter case",)),
    ("pipe no longer escaped",
     '.replace("|", "\\\\|")', "", ("one-liner: a pipe is escaped in the table",)),
    # ---- one mutation per form. M1 to M8 are the changes an independent agent made
    # that the cases above did not notice.
    ("M1 article form: line break joined",
     'return lead + head + "\\n" + indent + word', 'return lead + head + " " + word',
     ("term: with an article, split across one line break", "term: the article on the line before the phrase",
      "term: a reference file, with an article and a line break")),
    ("article no longer read across a line break",
     '(?:(a)((?:%s)+))?(declarative)(?:%s)+(agents?)(?![\\w-])" % (SAME_PARA, SAME_PARA),',
     '(?:(a)([ \\t]+))?(declarative)(?:%s)+(agents?)(?![\\w-])" % (SAME_PARA,),',
     ("term: the article on the line before the phrase",)),
    ("empty line left where the phrase opened its line",
     "if not text[line_start:start].strip():", "if False:",
     ("term: split across one line break at the start of a line",)),
    ("indentation after the kept line break dropped",
     'indent = next_line[:len(next_line) - len(next_line.lstrip(" \\t"))]', 'indent = ""',
     ("term: the indentation after a kept line break is kept",)),
    ("phrase matched inside a longer word, in front",
     "([ \\t]*)(?<![\\w-])(?:(a)", "([ \\t]*)(?<!-)(?:(a)", ("term: not inside a longer word",)),
    ("phrase matched inside a longer word, behind",
     '(agents?)(?![\\w-])" %', '(agents?)(?!-)" %', ("term: not inside a longer word",)),
    ("M2 fence closes on any run of three",
     "len(m.group(1)) >= len(fence)", "len(m.group(1)) >= 3",
     ("term: not inside a fence that holds a shorter fence",)),
    ("fence closes on the other fence character",
     "closing = m and m.group(1)[0] == fence[0] and len(m.group(1))", "closing = m and len(m.group(1))",
     ("term: a fence does not close on the other fence character",)),
    ("fence closes on a line with text after the run",
     " \\\n                and not line[m.end():].strip()", "",
     ("term: a fence does not close on a line with text after the run",)),
    ("open fence no longer runs to the end",
     "    if fence is not None:", "    if False:", ("term: a fence left open runs to the end",)),
    ("M3 code span opened by one backtick only",
     'INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)', 'INLINE_CODE = re.compile(r"(?<!`)(`)(?!`)',
     ("term: not inside a two-backtick code span", "term: not inside a three-backtick code span")),
    ("code span opened by two backticks at most",
     'INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)', 'INLINE_CODE = re.compile(r"(?<!`)(`{1,2})(?!`)',
     ("term: not inside a three-backtick code span",)),
    ("code span opened by two backticks at least",
     'INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)', 'INLINE_CODE = re.compile(r"(?<!`)(`{2,})(?!`)',
     ("term: not inside an inline code span",)),
    ("code span crosses a blank line",
     "((?:(?!\\n[ \\t]*\\n).)+?)", "(.+?)", ("term: a code span does not cross a blank line",)),
    ("inline code spans no longer protected, every place",
     'for m in INLINE_CODE.finditer("".join(chars)):', "for m in ():",
     ("term: not inside a two-backtick code span", "term: not inside a three-backtick code span",
      "term: code in a reference file is left alone", "leftover: a compound inside code does not stop the run")),
    ("fences no longer protected, every place",
     "fence, fence_start = m.group(1), pos", "pass",
     ("term: not inside a fence that holds a shorter fence", "term: a fence does not close on the other fence character",
      "term: a fence does not close on a line with text after the run", "term: a fence left open runs to the end",
      "term: code in a reference file is left alone", "leftover: a compound inside code does not stop the run")),
    ("description no longer rewritten, plain form",
     'desc, d_fired = retarget(" ".join(fm["description"].split()))',
     'desc, d_fired = " ".join(fm["description"].split()), []', ("term: the description without an article",)),
    ("reference files no longer rewritten, article form",
     "text, r_fired = retarget(text)", "r_fired = []",
     ("term: a reference file, with an article and a line break",)),
    ("article stays a, in the heading",
     'head, word = ("An" if article == "A" else "an"), noun',
     'head, word = ("A" if article == "A" else "a"), noun', ("term: the display name heading with an article",)),
    ("display name taken before the rewrite, article form",
     "display = first_heading(body, skill_md)", "display = first_heading(raw.split('---', 2)[2], skill_md)",
     ("term: the display name heading with an article",)),
    ("M4 leftover check never given a reference file",
     "                texts[rel] = text", "                pass",
     ("leftover: a compound in a reference file stops the run",)),
    ("leftover check never given the description",
     'texts = {"description": desc, "SKILL.md": body}', 'texts = {"SKILL.md": body}',
     ("leftover: a compound in the description stops the run",)),
    ("leftover check never given the body",
     'texts = {"description": desc, "SKILL.md": body}', 'texts = {"description": desc}',
     ("leftover: a compound stops the run", "leftover: a phrase wrapped in a blockquote stops the run",
      "leftover: a compound with the hyphen after it stops the run", "leftover: a phrase split by asterisks stops the run",
      "leftover: a phrase split by underscores stops the run")),
    ("leftover check removed, every form",
     "    if leftovers:", "    if False:",
     ("leftover: a compound in a reference file stops the run", "leftover: a compound in the description stops the run",
      "leftover: a compound with the hyphen after it stops the run", "leftover: a phrase split by asterisks stops the run",
      "leftover: a phrase split by underscores stops the run")),
    ("compound with a hyphen in front rewritten",
     "([ \\t]*)(?<![\\w-])(?:(a)", "([ \\t]*)(?<!\\w)(?:(a)", ("leftover: a compound stops the run",)),
    ("compound with a hyphen behind rewritten",
     '(agents?)(?![\\w-])" %', '(agents?)(?!\\w)" %', ("leftover: a compound with the hyphen after it stops the run",)),
    ("leftover check blind to asterisks",
     "[\\s>*_])+agents?", "[\\s>_])+agents?", ("leftover: a phrase split by asterisks stops the run",)),
    ("leftover check blind to underscores between the words",
     "[\\s>*_])+agents?", "[\\s>*])+agents?", ("leftover: a phrase split by underscores stops the run",)),
    ("leftover check reads an underscore as a letter",
     'r"(?<![^\\W_])declarative(?:', 'r"(?<!\\w)declarative(?:', ("leftover: a phrase split by underscores stops the run",)),
    ("leftover check reads inside code",
     "            if not in_code(spans, m.start(), m.end())]", "            if True]",
     ("leftover: a compound inside code does not stop the run",)),
    ("stray file in a skill folder no longer refused, visible form",
     "unexpected.append(entry.relative_to(src).as_posix())", "pass",
     ("visible file in a skill folder stops the run",)),
    ("hidden reference file dropped without a message",
     "unexpected.append(ref.relative_to(src).as_posix())", "pass",
     ("hidden file in references stops the run",)),
    ("M8 file directly in a category folder dropped without a message",
     "unexpected.append(folder.relative_to(src).as_posix())", "pass",
     ("file directly in a category folder stops the run", "hidden file directly in a category folder stops the run")),
    ("file directly in skills dropped without a message",
     "unexpected.append(cat.relative_to(src).as_posix())", "pass", ("file directly in skills stops the run",)),
    ("hidden category folder dropped without a message",
     "unexpected += paths_under(cat, src)", "pass", ("hidden category folder stops the run",)),
    ("hidden skill folder dropped without a message",
     "unexpected += paths_under(folder, src)", "pass", ("hidden skill folder stops the run",)),
    ("folder without a skill file dropped without a message",
     'no_skill.append(folder.relative_to(src).as_posix() + "/")', "pass",
     ("folder without a skill file stops the run",)),
    ("exclusion that names no source skill accepted",
     "    if stale_exclusions:", "    if False:", ("exclusion that names no source skill stops the run",)),
    ("quick: foreign product name accepted",
     "if foreign and name not in QUICK_FOREIGN_OK:", "if False:",
     ("quick: a description naming another vendor's product stops the run",)),
    ("quick: allowlist ignored",
     "if foreign and name not in QUICK_FOREIGN_OK:", "if foreign:",
     ("quick: an allowlisted product name is accepted",)),
    ("quick: reach tags dropped",
     '"quick_reach": QUICK_REACH.get(name, []),', '"quick_reach": [],',
     ("quick: a hand-tagged skill shows what it can also read",)),
    ("M5 nothing is ever counted as removed",
     "removed = sorted(set(current) - set(wanted))", "removed = []",
     ("second run: a skill removed from the source disappears",
      "second run: a stray file under skills is drift and is removed",
      "second run: a stray file under dist/skills is drift and is removed")),
    ("removed files are counted and never deleted",
     "    for rel in removed:\n        (base / rel).unlink()", "    for rel in ():\n        (base / rel).unlink()",
     ("second run: a skill removed from the source disappears",
      "second run: a stray file under skills is drift and is removed",
      "second run: a stray file under dist/skills is drift and is removed")),
    ("check ignores a file to remove under skills",
     "drift = bool(added or removed or changed", "drift = bool(added or changed",
     ("second run: a stray file under skills is drift and is removed",)),
    ("check ignores a file to remove under dist/skills",
     "changed or z_added or z_removed", "changed or z_added",
     ("second run: a stray file under dist/skills is drift and is removed",)),
    ("check ignores a missing skill file",
     "drift = bool(added or removed", "drift = bool(removed", ("check: a missing skill file is drift",)),
    ("check ignores a missing archive",
     "changed or z_added or z_removed", "changed or z_removed", ("check: a missing archive is drift",)),
    ("check no longer looks for empty folders under skills",
     'stale = [f"skills/{d}/" for d in stale_dirs(OUT, wanted)] + \\', "stale = [] + \\",
     ("second run: an empty folder under skills is drift and is pruned",)),
    ("check no longer looks for empty folders under dist/skills",
     '[f"dist/skills/{d}/" for d in stale_dirs(DIST, wanted_zip)]', "[]",
     ("second run: an empty folder under dist/skills is drift and is pruned",)),
    ("check prints empty folders and does not count them",
     "or stale or manifest_differs", "or manifest_differs",
     ("second run: an empty folder under skills is drift and is pruned",
      "second run: an empty folder under dist/skills is drift and is pruned")),
    ("empty folders never pruned",
     "pruned = stale_dirs(base, wanted)", "pruned = []",
     ("second run: a skill removed from the source disappears",
      "second run: an empty folder under skills is drift and is pruned",
      "second run: an empty folder under dist/skills is drift and is pruned")),
    ("changed files never rewritten",
     "changed = sorted(k for k in set(wanted) & set(current) if wanted[k] != current[k])", "changed = []",
     ("second run: a changed source text reaches every output",)),
    ("M6 files git does not track are not dirty",
     'status = git("status", "--porcelain", "--", "skills")',
     'status = git("status", "--porcelain", "-uno", "--", "skills")',
     ("dirty: a new reference file that was never committed is recorded",
      "dirty: a new skill that was never committed is recorded")),
    ("dirty flag reads the whole source repository",
     'status = git("status", "--porcelain", "--", "skills")', 'status = git("status", "--porcelain")',
     ("dirty: a change outside skills is not recorded",)),
    ("source without git recorded as clean",
     "dirty = None if status is None else bool(status.strip())", 'dirty = bool((status or "").strip())',
     ("source without git is recorded as unknown",)),
    ("closing full stop doubled",
     'return text if text.endswith(".") else text + "."', 'return text + "."',
     ("one-liner: a closing full stop is not doubled",)),
    ("R6 count shown exact with a plus sign",
     "floor = len(staged) // 10 * 10", "floor = len(staged)",
     ("count: 1 skill is shown as 1", "count: 9 skills are shown as 9", "count: 19 skills are shown as 10+",
      "count: the badge address carries %2B")),
    ("count shown exact with no plus sign",
     'shown = f"{floor}+" if floor else str(len(staged))', "shown = str(len(staged))",
     ("count: 10 skills are shown as 10+", "count: 19 skills are shown as 10+", "count: 20 skills are shown as 20+",
      "count: the badge address carries %2B")),
    ("count under ten shown as 0+",
     'shown = f"{floor}+" if floor else str(len(staged))', 'shown = f"{floor}+"',
     ("count: 1 skill is shown as 1", "count: 9 skills are shown as 9", "happy path")),
    ("count rounded to the nearest ten",
     "floor = len(staged) // 10 * 10", "floor = (len(staged) + 5) // 10 * 10",
     ("count: 9 skills are shown as 9", "count: 19 skills are shown as 10+")),
    ("count rounded up to the ten",
     "floor = len(staged) // 10 * 10", "floor = (len(staged) + 9) // 10 * 10",
     ("count: 1 skill is shown as 1", "count: 9 skills are shown as 9", "count: 19 skills are shown as 10+")),
    ("count rounded down to the twenty",
     "floor = len(staged) // 10 * 10", "floor = len(staged) // 20 * 20",
     ("count: 10 skills are shown as 10+", "count: 19 skills are shown as 10+")),
    ("count floor one ten too low",
     "floor = len(staged) // 10 * 10", "floor = (len(staged) - 1) // 10 * 10",
     ("count: 10 skills are shown as 10+", "count: 20 skills are shown as 20+")),
    ("README marker shows the exact count",
     '"n-skills": shown,', '"n-skills": str(len(staged)),',
     ("count: 10 skills are shown as 10+", "count: 19 skills are shown as 10+", "count: 20 skills are shown as 20+")),
    ("badge address keeps a bare plus sign",
     "{shown.replace('+', '%2B')}", "{shown}", ("count: the badge address carries %2B",)),
    ("badge shows the exact count",
     "{shown.replace('+', '%2B')}", "{len(staged)}", ("count: the badge address carries %2B",)),
    ("manifest count rounded like the README",
     '"skill_count": len(staged),', '"skill_count": len(staged) // 10 * 10,',
     ("count: the manifest keeps the exact count",)),
    ("ds_store folder at skills skipped as junk",
     "if cat.name == JUNK and cat.is_file():", "if cat.name == JUNK:",
     ("ds_store folder at skills stops the run",)),
    ("ds_store folder in a category skipped as junk",
     "if folder.name == JUNK and folder.is_file():", "if folder.name == JUNK:",
     ("ds_store folder in a category stops the run",)),
    ("ds_store folder in a skill folder skipped as junk",
     'if (entry.name == JUNK and entry.is_file()) or entry.name == "SKILL.md":',
     'if entry.name == JUNK or entry.name == "SKILL.md":',
     ("ds_store folder in a skill folder stops the run",)),
    ("ds_store folder in references skipped as junk",
     "if ref.name == JUNK and ref.is_file():", "if ref.name == JUNK:",
     ("ds_store folder in references stops the run",)),
    ("M4 ds_store in the generated tree read as a file to remove",
     "if p.is_file() and p.name != JUNK:", "if p.is_file():",
     ("ds_store in the generated tree is left alone",)),
    ("ds_store keeps a left-over folder alive",
     'if all(f.name == JUNK for f in d.rglob("*") if not f.is_dir()):',
     'if all(False for f in d.rglob("*") if not f.is_dir()):',
     ("second run: a folder that holds only ds_store is pruned",)),
    ("ds_store under overrides taken for an override",
     "if p.is_dir() or p.name == JUNK:", "if p.is_dir():", ("ds_store under overrides is ignored",)),
    ("exclusion stop no longer starts with STOP",
     'sys.exit("STOP, nothing written. EXCLUDE names', 'sys.exit("EXCLUDE names',
     ("exclusion that names no source skill stops the run",)),
    ("M1 every file in an override folder accepted",
     'if rel in ("description.txt", "patch.json"):', "if True:",
     ("override file with a mistyped name stops the run",
      "override reference file the source skill does not have stops the run")),
    ("override of a reference file the skill does not have accepted",
     'if rel.startswith("references/") and rel in reference_names[folder.name]:',
     'if rel.startswith("references/"):',
     ("override reference file the source skill does not have stops the run",)),
    ("override check removed",
     "    check_overrides(set(staged), {n: set(s[\"files\"]) for n, s in staged.items()})", "    pass",
     ("override folder that matches no skill stops the run", "override file with a mistyped name stops the run",
      "override reference file the source skill does not have stops the run")),
    ("override files that match refused",
     'if rel in ("description.txt", "patch.json"):', "if False:", ("overrides that match are applied",)),
    ("description override never read",
     "        if ov_desc.is_file():", "        if False:",
     ("overrides that match are applied", "override description of 1025 characters stops the run")),
    ("reference override never read",
     "            if ov_ref.is_file():", "            if False:", ("overrides that match are applied",)),
    ("M2 description cap removed",
     "if not 1 <= len(desc) <= DESC_MAX:", "if not 1 <= len(desc):",
     ("description of 1025 characters stops the run", "override description of 1025 characters stops the run")),
    ("description cap one character too high",
     "DESC_MAX = 1024 ", "DESC_MAX = 1025 ",
     ("description of 1025 characters stops the run", "override description of 1025 characters stops the run",
      "description of exactly 1024 characters is generated")),
    ("description cap refuses the cap itself",
     "if not 1 <= len(desc) <= DESC_MAX:", "if not 1 <= len(desc) < DESC_MAX:",
     ("description of exactly 1024 characters is generated",)),
    ("M3 front matter name no longer compared with the folder",
     'if fm["name"] != name:', "if False:",
     ("front matter name that differs from the folder stops the run",
      "front matter name that differs by letter case stops the run")),
    ("front matter name compared without letter case",
     'if fm["name"] != name:', 'if fm["name"].lower() != name.lower():',
     ("front matter name that differs by letter case stops the run",)),
    ("M5 a top folder that is a link is walked into",
     "    if base.is_symlink():\n        return [base", "    if False:\n        return [base",
     ("source skills folder that is a link stops the run", "overrides folder that is a link stops the run")),
    ("linked folders no longer listed, category form",
     "for entry in dirnames + filenames:", "for entry in filenames:", ("linked category folder stops the run",)),
    ("M6 check treats a changed dirty flag as drift",
     'manifest["generated_from"]["dirty"] = old_dirty', "pass",
     ("check: a source that turned dirty alone is clean", "check: a dirty source that was committed alone is clean")),
    ("check never notes a changed dirty flag",
     'if "dirty" in old_from and old_dirty != dirty:', "if False:",
     ("check: a source that turned dirty alone is clean", "check: a dirty source that was committed alone is clean")),
    ("check treats a new commit as drift, dirty source form",
     'manifest["generated_from"]["commit"] = old_commit', "pass",
     ("check: a dirty source that was committed alone is clean",)),
    ("M7 display name that needs escaping written as is",
     "if '\"' in display_name or \"\\\\\" in display_name:", "if False:",
     ("display name with a double quote stops the run", "display name with a backslash stops the run")),
    ("display name with a double quote written as is",
     "if '\"' in display_name or \"\\\\\" in display_name:", "if \"\\\\\" in display_name:",
     ("display name with a double quote stops the run",)),
    ("display name with a backslash written as is",
     "if '\"' in display_name or \"\\\\\" in display_name:", "if '\"' in display_name:",
     ("display name with a backslash stops the run",)),
    ("M8 bytes that are not UTF-8 read as text",
     "    except UnicodeDecodeError:\n        return None",
     "    except UnicodeDecodeError:\n        return data.decode(\"latin-1\")",
     ("reference file that is not UTF-8 is carried byte for byte", "skill file that is not UTF-8 stops the run")),
    ("binary reference file not named in the manifest",
     "binary.append(rel)", "pass", ("reference file that is not UTF-8 is carried byte for byte",)),
    ("binary reference file written re-encoded",
     "                files[rel] = data\n", "                files[rel] = data.decode(\"latin-1\").encode(\"utf-8\")\n",
     ("reference file that is not UTF-8 is carried byte for byte",)),
    ("R7 patch file that is not JSON read as no edits",
     'sys.exit(f"STOP, nothing written. overrides/{name}/patch.json is not valid JSON: {e}")', "edits = []",
     ("patch file that is not JSON stops the run",)),
    ("patch file that is not JSON no longer caught",
     "except (ValueError, UnicodeDecodeError) as e:", "except KeyError as e:",
     ("patch file that is not JSON stops the run",)),
    ("stop for a patch file that is not JSON no longer starts with STOP",
     'sys.exit(f"STOP, nothing written. overrides/{name}/patch.json is not valid JSON', 'sys.exit(f"overrides/{name}/patch.json is not valid JSON',
     ("patch file that is not JSON stops the run",)),
    ("patch entry no longer needs a why",
     'for k in ("old", "new", "why"))', 'for k in ("old", "new"))',
     ("patch entry with no why stops the run",)),
    ("patch values no longer required to be text",
     "isinstance(e.get(k), str) and e.get(k) for k in", "e.get(k) for k in",
     ("patch entry whose why is not text stops the run",)),
    ("patch values may be empty",
     "isinstance(e.get(k), str) and e.get(k) for k in", "isinstance(e.get(k), str) for k in",
     ("patch entry whose old is an empty text stops the run",)),
    ("patch file that is not a list accepted",
     "if not isinstance(edits, list) or not all(", "if not all(",
     ("patch file that is not a list stops the run",)),
    ("stop for a malformed patch file no longer starts with STOP",
     'sys.exit(f"STOP, nothing written. overrides/{name}/patch.json must be a list', 'sys.exit(f"overrides/{name}/patch.json must be a list',
     ("patch entry with no why stops the run", "patch entry whose why is not text stops the run",
      "patch entry whose old is an empty text stops the run", "patch file that is not a list stops the run")),
    ("malformed patch check removed",
     "if not isinstance(edits, list) or not all(", "if False and not all(",
     ("patch entry whose why is not text stops the run", "patch entry whose old is an empty text stops the run")),
    ("list of edits refused",
     "if not isinstance(edits, list) or not all(", "if isinstance(edits, list) or not all(",
     ("patch that matches once is applied and recorded with its why",)),
    ("body patch recorded and not applied",
     'body = body.replace(edit["old"], edit["new"], 1)', "pass",
     ("patch that matches once is applied and recorded with its why",)),
    ("body patch recorded without its why",
     "overridden.append(f\"body patch {i}: {edit['why']}\")", 'overridden.append(f"body patch {i}")',
     ("patch that matches once is applied and recorded with its why",)),
    ("patch that matches nothing accepted",
     'if body.count(edit["old"]) != 1:', 'if body.count(edit["old"]) > 1:',
     ("patch that matches zero times stops the run",)),
    ("patch that matches twice applied to the first match",
     'if body.count(edit["old"]) != 1:', 'if body.count(edit["old"]) == 0:',
     ("patch that matches twice stops the run",)),
    ("override reference file passed through the rewrite",
     "                text = decode_text(data)\n                overridden.append(rel)\n",
     "                text = retarget(decode_text(data))[0]\n                overridden.append(rel)\n",
     ("override reference file with the phrase outside code stops the run",)),
    ("override reference file shipped without the leftover check",
     "                text = decode_text(data)\n                overridden.append(rel)\n",
     "                text = decode_text(data)\n                overridden.append(rel)\n"
     "                files[rel] = text.encode(\"utf-8\")\n                continue\n",
     ("override reference file with the phrase outside code stops the run",)),
    ("override description passed through the rewrite",
     'desc = " ".join(ov_desc.read_text(encoding="utf-8").split())',
     'desc = retarget(" ".join(ov_desc.read_text(encoding="utf-8").split()))[0]',
     ("override description with the phrase outside code stops the run",)),
    ("override description rewritten inside code",
     'desc = " ".join(ov_desc.read_text(encoding="utf-8").split())',
     'desc = " ".join(ov_desc.read_text(encoding="utf-8").split()).replace("declarative ", "")',
     ("override text with the phrase in code is shipped as written",)),
    ("override reference file rewritten inside code",
     "                text = decode_text(data)\n                overridden.append(rel)\n",
     "                text = decode_text(data).replace(\"declarative \", \"\")\n                overridden.append(rel)\n",
     ("override text with the phrase in code is shipped as written",)),
    ("rewrites of a replaced source reference file still counted",
     "            if ov_ref.is_file():\n                data = ov_ref.read_bytes()\n",
     "            if ov_ref.is_file():\n                b_fired = b_fired + retarget(decode_text(ref.read_bytes()) or \"\")[1]\n"
     "                data = ov_ref.read_bytes()\n",
     ("override text with the phrase in code is shipped as written",)),
]


# ------------------------------------------------------------------ running

# A mutated generator that ends in a traceback normally proves nothing. These are
# the exceptions: the rule removed is the only thing between a wrong value and a
# crash, so the traceback is the effect of the change and the case still fails
# on its own assertion (the refusal message is missing).
CRASH_IS_THE_EFFECT = ("front matter values no longer required to be text",
                       # a patch file that is not JSON, with nothing left to catch it
                       "patch file that is not JSON no longer caught",
                       # an edit with no why reaches the line that records the why
                       "patch entry no longer needs a why")

# The cases that need a volume that ignores letter case, and the reason they
# were skipped in this run (empty when they ran). Filled by main().
# Worker threads for the mutation passes. The first pass, with every case, runs alone.
WORKERS = min(12, 2 * (os.cpu_count() or 2))

CASE_BLIND = ("category renamed by letter case converges",
              "skill folder renamed by letter case converges")
SKIPPED = set()


def volume_ignores_case(tmp):
    """True when the volume that holds tmp treats a and A as one name."""
    probe = pathlib.Path(tempfile.mkdtemp(prefix="probe-", dir=str(tmp)))
    (probe / "a").write_text("x", encoding="utf-8")
    return (probe / "A").exists()


def run_cases(tmp, generator_text, only=None):
    """Run the cases against one generator text. Returns the Ctx of the pass."""
    # a folder of its own for each pass, so no fixture of an earlier pass (a mutated
    # generator, a symbolic link) is ever seen by a later one
    ctx = Ctx(pathlib.Path(tempfile.mkdtemp(prefix="pass-", dir=str(tmp))), generator_text)
    for name, fn in CASES.items():
        if name in SKIPPED or (only is not None and name not in only):
            continue
        ctx.current = name
        try:
            fn(ctx)
        except Exception as exc:                # a crash is a failure of that case, not of the whole run
            ctx.check(False, "raised %s: %s" % (type(exc).__name__, exc))
    return ctx


def registry_problems(ran):
    """The names that asserted something must be exactly the names in REGISTRY."""
    problems = []
    for name in sorted(set(n for n in REGISTRY if REGISTRY.count(n) > 1)):
        problems.append("registry: %r is written twice in REGISTRY" % name)
    for name in sorted(set(DUPLICATES)):
        problems.append("registry: two cases are named %r, so one of them never runs" % name)
    for name in sorted(set(REGISTRY) - set(CASES)):
        problems.append("registry: %r is in REGISTRY but no such case is defined" % name)
    for name in sorted(set(REGISTRY) & set(CASES) - ran - SKIPPED):
        problems.append("registry: %r is in REGISTRY but asserted nothing in this run" % name)
    for name in sorted(set(CASES) - set(REGISTRY)):
        problems.append("registry: the case %r is not in REGISTRY, add it there" % name)
    return problems


def mutation_proof(tmp, original):
    """Apply each mutation to the generator text and run its cases against the result.

    A mutation is caught only when every case named beside it fails, and the
    mutated generator did not end in a Python traceback. Returns (problems,
    number caught, number skipped, lines to print).
    """
    problems, caught, skipped, lines = [], 0, 0, []
    # The mutation passes are independent (each has a Ctx and a folder of its own) and nearly
    # all of their time is spent waiting for the generator process, so they run on worker
    # threads. The results are read back in the order of MUTATIONS, so the output is stable.
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS)
    passes = {}
    for label, old, new, names in MUTATIONS:
        live = set(n for n in names if n not in SKIPPED)
        if live and original.count(old) == 1 and all(n in CASES for n in live) and label not in passes:
            passes[label] = pool.submit(run_cases, tmp, original.replace(old, new), live)
    for name in sorted(set(l for l, _, _, _ in MUTATIONS if [m[0] for m in MUTATIONS].count(l) > 1)):
        problems.append("mutation label %r is used twice" % name)
    for label, old, new, names in MUTATIONS:
        if names and all(n in SKIPPED for n in names):
            skipped += 1
            lines.append("  skipped      %s" % label)
            continue
        names = tuple(n for n in names if n not in SKIPPED)
        found = original.count(old)
        unknown = [n for n in names if n not in CASES]
        if found != 1 or unknown or not names:
            why = ("its text is found %d times in generate.py, it must be found once" % found
                   if found != 1 else "it names no known case: %s" % (unknown or "none"))
            problems.append("mutation %r is out of date: %s" % (label, why))
            lines.append("  OUT OF DATE  %s" % label)
            continue
        ctx = passes[label].result()
        blind = [n for n in names if n not in ctx.failed]
        if ctx.crashes and label not in CRASH_IS_THE_EFFECT:
            problems.append("mutation %r makes the generator crash, so nothing was proved (%s)"
                            % (label, ctx.crashes[0]))
            lines.append("  CRASHED      %s" % label)
        elif blind:
            problems.append("mutation %r went unnoticed by %s" % (label, ", ".join(blind)))
            lines.append("  NOT CAUGHT   %s" % label)
        else:
            caught += 1
            lines.append("  caught       %s" % label)
    pool.shutdown()
    named = set(n for m in MUTATIONS for n in m[3])
    for name in REGISTRY:
        if name not in named:
            problems.append("mutations: no mutation names the case %r, so nothing shows that it "
                            "passes only when its rule fires" % name)
    return problems, caught, skipped, lines


def main():
    started = time.time()
    original = GENERATOR.read_text(encoding="utf-8")
    # resolved, because the generator resolves its source path and prints it that way
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="generate-selftest-")).resolve()
    # git must not climb out of a fixture into a repository that happens to hold
    # the temporary folder: a source without git has to stay without git
    GIT_ENV["GIT_CEILING_DIRECTORIES"] = str(tmp)
    try:
        if not volume_ignores_case(tmp):
            SKIPPED.update(CASE_BLIND)
        first = run_cases(tmp, original)
        problems, ran = first.problems, set(first.ran)
        problems += registry_problems(ran)
        found, caught, skipped, lines = mutation_proof(tmp, original)
        problems += found
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)
    print("mutations:")
    for line in lines:
        print(line)
    for p in problems:
        print("PROBLEM  " + p)
    print("%.0f seconds" % (time.time() - started))
    note = ""
    if SKIPPED:
        note = (", %d cases and %d mutation%s skipped: this volume distinguishes letter case, "
                "so the letter case rename rule cannot fire here"
                % (len(SKIPPED), skipped, "" if skipped == 1 else "s"))
    print("%d of %d registered cases ran, %d of %d mutations caught, %d problems%s"
          % (len(ran & set(REGISTRY)), len(REGISTRY) - len(SKIPPED), caught,
             len(MUTATIONS) - skipped, len(problems), note))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
