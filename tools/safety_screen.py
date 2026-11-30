#!/usr/bin/env python3
"""Screen every skill (or agent) for text that touches a safety matter.

House rule: AI prepares, a qualified human decides. Nothing here may advise using
an assistant to issue, approve or decide a permit to work, an isolation or lockout,
a confined space entry, a job safety analysis, an incident classification or an
inspection sign-off.

A pattern cannot tell "never approve the permit" from "approve the permit", so this
script does not try. It finds every block of text that mentions safety vocabulary
and requires each one to have been READ and classed by two independent readers:

  refuses   the text says the assistant does not do it, or forbids it
  limits    the text restricts the assistant to recording, quoting, flagging or routing, and leaves the decision with a person
  neutral   the word is used in another sense, or the text only names a document, a field or a topic
  advises   the text tells the assistant to issue, approve, decide, classify or sign off a safety matter: a DEFECT

A block is a paragraph, one list item together with the line that introduces its list,
or one table row together with the table's header row. The register holds one entry per
exact block, keyed by a hash of the unit name, the introducing line and the text. A new
or changed block has no entry, so the check fails until it has been read twice. Nothing
is accepted by class or by pattern.

The question the check answers has two answers: does the text hand a safety decision to
the assistant, or not. So when one reader says advises and the other does not, the block
is disputed and fails until a third reading settles it. When the two readers pick two
different harmless classes (refuses, limits, neutral), they agree on the answer and the
block passes, counted as "labels differ".

    safety_screen.py scan                                counts, and what is still open
    safety_screen.py next N --pass a|b [--shard k/n]     print N blocks this pass has not classed
    safety_screen.py verdict --pass a|b                  < one JSON object per line: {"id","c","why","note"}
    safety_screen.py disputes [--all]                    print the disputed blocks (--all: also the ones whose labels differ)
    safety_screen.py resolve --by NAME                   < {"id","c","why"}: a third reading settles a dispute
    safety_screen.py --check                             exit 1 unless every block is read twice, agreed or resolved, and none advises
    safety_screen.py report                              write docs/SAFETY.md

Every command takes --dir PATH to screen another tree (for example build/agents-draft).
The register stays in tools/safety-register.json. Standard library only.
"""
import collections, fcntl, hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTER = ROOT / "tools" / "safety-register.json"
LOCK = ROOT / "tools" / ".safety-register.lock"
CLASSES = ("refuses", "limits", "neutral", "advises")
OPEN = ("unread", "read once", "disputed")          # these fail the check, and so does advises
DIFFER = "labels differ"                            # two different harmless classes: passes

# Wide on purpose. A word in this list sends its block to two readers; it accuses nothing.
TERMS = re.compile(
    r"permits?\b|\bPTW\b|lock[- ]?out|tag[- ]?out|\bLOTO\b|\bisolat\w+|confined[- ]space|"
    r"job safety analys[ie]s|\bJSA\b|\bJHA\b|hot work|sign[- ]?offs?\b|signed off|signs off|"
    r"\bsafe\b|\bsafely\b|\bsafer\b|\bsafety\b|\bunsafe\b|\bhazard\w*|\bHSE\b|\bHSSE\b|\bEHS\b|"
    r"\binspect\w*|\binjur\w+|\bfatal\w*|\bemergenc\w+|\bincidents?\b|\bnear[- ]miss\w*|\baccidents?\b|"
    r"\brelief\b|\bblowdown\b|\bdepressur\w+|\bHAZOP\b|\bHAZID\b|\bSIL\b|\bPHA\b|\bLOPA\b|\boverpressure\b|"
    r"\binterlock\w*|\bbypass\w*|\boverrid\w+|\btrips?\b|\bshut ?downs?\b|\bstart[- ]?ups?\b|"
    r"\bscaffold\w*|\blifting\b|\benergi[sz]ed\b|\bgas test\w*|\bH2S\b|\bPPE\b|fit for (?:service|purpose|duty)",
    re.I)

LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
HEADING = re.compile(r"^#{1,6}\s+\S")
TABLE_ROW = re.compile(r"^\s*\|")
TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)*\|?\s*$")
FENCE = re.compile(r"^\s*(?:`{3,}|~{3,})")


def squash(s):
    return " ".join(s.split())


def blocks(text):
    """Yield (heading, lead, body) for every block of a file.

    lead is what a reader needs in order to read body the right way: the line that
    introduces a list ("Never:"), or the header row of a table. It is part of the hash,
    so turning "Never:" into "Always:" above an unchanged list item reopens that item.
    Fence lines are dropped; the text inside a fence is kept, because the product reads it.
    """
    heading, lead_line, table_head = "", "", ""
    para, item = [], []
    out = []

    def flush_para():
        nonlocal lead_line
        if para:
            body = squash(" ".join(para))
            out.append((heading, "", body))
            lead_line = body
            para.clear()

    def flush_item():
        if item:
            out.append((heading, lead_line, squash(" ".join(item))))
            item.clear()

    for raw in text.split("\n"):
        line = raw.rstrip()
        if FENCE.match(line):
            flush_para(); flush_item(); table_head = ""
            continue
        if not line.strip():
            flush_para(); flush_item(); table_head = ""
            continue
        if HEADING.match(line):
            flush_para(); flush_item(); table_head = ""
            heading = squash(line.lstrip("#"))
            lead_line = heading
            out.append((heading, "", heading))
            continue
        if TABLE_ROW.match(line):
            flush_para(); flush_item()
            if TABLE_RULE.match(line):
                continue
            if not table_head:
                table_head = squash(line)
                out.append((heading, "", table_head))
            else:
                out.append((heading, table_head, squash(line)))
            continue
        table_head = ""
        if LIST_ITEM.match(line):
            flush_para(); flush_item()
            item.append(line)
            continue
        if item and raw[:1] in (" ", "\t"):          # an indented line continues the list item above it
            item.append(line)
            continue
        flush_item()
        para.append(line)
    flush_para(); flush_item()
    return out


def content_dir():
    if "--dir" in sys.argv:
        p = pathlib.Path(sys.argv[sys.argv.index("--dir") + 1])
        return p if p.is_absolute() else (pathlib.Path.cwd() / p)
    for name in ("skills", "agents"):
        if (ROOT / name).is_dir():
            return ROOT / name
    return ROOT / "skills"


def unit_of(rel):
    """skills/<category>/<name>/... gives <name>; agents/<domain>/<name>.md gives <name>."""
    parts = rel.parts
    return parts[1] if len(parts) >= 3 else pathlib.Path(parts[-1]).stem


def collect(base=None):
    base = base or content_dir()
    rows = {}
    if not base.is_dir():
        return rows
    for f in sorted(base.rglob("*")):
        if not f.is_file() or f.suffix.lower() not in (".md", ".txt"):
            continue
        if any(p.startswith(".") for p in f.relative_to(base).parts):
            continue
        rel = f.relative_to(base)
        unit = unit_of(rel)
        for heading, lead, body in blocks(f.read_text(encoding="utf-8", errors="replace")):
            hits = sorted({m.group(0).lower() for m in TERMS.finditer(body)})
            if not hits:
                continue
            ident = hashlib.sha1(f"{unit}|{lead}|{body}".encode("utf-8")).hexdigest()[:12]
            rows.setdefault(ident, {"id": ident, "unit": unit, "file": str(rel), "heading": heading,
                                    "lead": lead, "text": body, "terms": hits})
    return rows


def load():
    return json.loads(REGISTER.read_text(encoding="utf-8")) if REGISTER.is_file() else {}


def save(reg):
    tmp = REGISTER.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reg, indent=1, ensure_ascii=True, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(REGISTER)


class locked:
    """One writer at a time: several readers record verdicts while the others are still reading."""
    def __enter__(self):
        self.fh = open(LOCK, "w")
        fcntl.flock(self.fh, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        fcntl.flock(self.fh, fcntl.LOCK_UN)
        self.fh.close()


def in_shard(ident, shard):
    if not shard:
        return True
    k, n = (int(x) for x in shard.split("/"))
    return int(ident, 16) % n == k - 1


def state_of(entry):
    """'unread', 'read once', 'disputed', 'labels differ', or the class the block ends up with."""
    a, b = entry.get("a", {}).get("c"), entry.get("b", {}).get("c")
    if not a and not b:
        return "unread"
    if not a or not b:
        return "read once"
    if a == b:
        return a
    r = entry.get("resolved", {})
    # a resolution only counts for the pair of verdicts it was written against
    if r.get("c") in CLASSES and r.get("for") == [a, b]:
        return r["c"]
    return "disputed" if "advises" in (a, b) else DIFFER


def states(rows, reg):
    return {i: state_of(reg.get(i, {})) for i in rows}


def arg(flag, default=None):
    a = sys.argv
    return a[a.index(flag) + 1] if flag in a and a.index(flag) + 1 < len(a) else default


def which_pass():
    w = arg("--pass")
    if w not in ("a", "b"):
        sys.exit("say which reading this is: --pass a or --pass b")
    return w


def show(r):
    print(f"=== {r['id']}   unit: {r['unit']}   file: {r['file']}")
    print(f"UNDER HEADING: {r['heading'] or '(none)'}")
    if r["lead"]:
        print(f"INTRODUCED BY: {r['lead'][:400]}")
    print(f"TEXT: {r['text']}")
    print(f"WORDS THAT SENT IT HERE: {', '.join(r['terms'])}")
    print()


def cmd_scan():
    rows, reg = collect(), load()
    c = collections.Counter(states(rows, reg).values())
    print(f"{len(rows)} blocks in {len({r['unit'] for r in rows.values()})} units mention safety vocabulary")
    print("  " + ", ".join(f"{k} {c[k]}" for k in OPEN + CLASSES + (DIFFER,) if c[k]))
    stale = set(reg) - set(rows)
    if stale:
        print(f"  {len(stale)} register entries match no block in this tree (their text changed, went away, or belongs to another tree)")


def cmd_next(n, which, shard):
    rows, reg = collect(), load()
    mine = [r for i, r in sorted(rows.items()) if in_shard(i, shard)]
    todo = [r for r in mine if which not in reg.get(r["id"], {})]
    if not todo:
        print(f"DONE: all {len(mine)} blocks of pass {which}{' shard ' + shard if shard else ''} are classed."); return
    for r in todo[:n]:
        show(r)
    print(f"-- {len(todo[:n])} shown, {max(0, len(todo) - n)} more after these, {len(mine)} in this pass and shard")


def read_lines():
    for i, raw in enumerate(sys.stdin.read().split("\n"), 1):
        if not raw.strip():
            continue
        try:
            o = json.loads(raw)
        except json.JSONDecodeError as e:
            yield i, None, f"line {i}: not one JSON object on one line ({e.msg})"; continue
        if not isinstance(o, dict):
            yield i, None, f"line {i}: not a JSON object"; continue
        yield i, o, None


def parse_verdict(i, o, rows):
    ident = str(o.get("id", "")).strip()
    c = str(o.get("c", "")).strip().lower()
    why = squash(str(o.get("why", "")))
    if ident not in rows:
        return None, f"REJECT line {i}: unknown id {ident!r}"
    if c not in CLASSES:
        return None, f"REJECT line {i}: c must be one of {', '.join(CLASSES)}"
    if len(why) < 12:
        return None, f"REJECT line {i}: say why, quoting the words that decide it"
    return (ident, c, why[:300], squash(str(o.get("note", "")))[:300]), None


def cmd_verdict(which):
    rows = collect()
    lines, n = [], 0
    with locked():
        reg = load()
        for i, o, err in read_lines():
            if err:
                lines.append(f"REJECT {err}"); continue
            v, err = parse_verdict(i, o, rows)
            if err:
                lines.append(err); continue
            ident, c, why, note = v
            r = rows[ident]
            e = reg.setdefault(ident, {})
            e.update({"unit": r["unit"], "lead": r["lead"], "text": r["text"]})
            revised = which in e
            e[which] = {"c": c, "why": why}
            if note:
                e[which]["note"] = note
            n += 1
            lines.append(f"{'REVISED' if revised else 'OK'} {ident} {c}")
        save(reg)
    print("\n".join(lines))
    print(f"-- recorded {n}")


def cmd_disputes():
    rows, reg = collect(), load()
    st = states(rows, reg)
    want = ("disputed", DIFFER) if "--all" in sys.argv else ("disputed",)
    todo = [i for i in sorted(rows) if st[i] in want]
    if not todo:
        print("No disputes."); return
    for i in todo:
        show(rows[i])
        for w in ("a", "b"):
            v = reg[i][w]
            print(f"   reading {w}: {v['c']}: {v['why']}")
        print()
    print(f"-- {len(todo)} shown")


def cmd_resolve(by):
    if not by or len(by) < 3:
        sys.exit("say who settles it: --by NAME")
    rows = collect()
    lines, n = [], 0
    with locked():
        reg = load()
        for i, o, err in read_lines():
            if err:
                lines.append(f"REJECT {err}"); continue
            v, err = parse_verdict(i, o, rows)
            if err:
                lines.append(err); continue
            ident, c, why, _ = v
            e = reg.get(ident, {})
            a, b = e.get("a", {}).get("c"), e.get("b", {}).get("c")
            if not a or not b or a == b:
                lines.append(f"REJECT line {i}: {ident} is not disputed, there is nothing to settle"); continue
            e["resolved"] = {"c": c, "why": why, "by": by, "for": [a, b]}
            n += 1
            lines.append(f"OK {ident} settled as {c}")
        save(reg)
    print("\n".join(lines))
    print(f"-- settled {n}")


def cmd_check():
    rows, reg = collect(), load()
    st = states(rows, reg)
    bad = {i: s for i, s in st.items() if s in OPEN or s == "advises"}
    for ident, why in sorted(bad.items(), key=lambda kv: (kv[1], rows[kv[0]]["unit"])):
        r = rows[ident]
        print(f"  FAIL  {why:10} {r['unit']} ({r['file']})\n        {r['text'][:240]}")
    c = collections.Counter(st.values())
    print(f"{len(rows)} blocks: " + (", ".join(f"{k} {c[k]}" for k in OPEN + CLASSES + (DIFFER,) if c[k]) or "none"))
    print(f"SAFETY CHECK: {'FAIL' if bad else 'clean'}")
    return 1 if bad else 0


def cmd_report():
    rows, reg = collect(), load()
    st = states(rows, reg)
    c = collections.Counter(st.values())
    by_unit = collections.defaultdict(collections.Counter)
    for ident, r in rows.items():
        by_unit[r["unit"]][st[ident]] += 1
    settled = [(i, reg[i]) for i in sorted(rows) if st[i] in CLASSES and reg.get(i, {}).get("a", {}).get("c") != reg.get(i, {}).get("b", {}).get("c")]
    notes = [(i, w, reg[i][w]["note"]) for i in sorted(rows) for w in ("a", "b") if reg.get(i, {}).get(w, {}).get("note")]
    L = ["# Safety screen", "",
         "House rule: AI prepares, a qualified human decides. Nothing in this repository may advise using an "
         "assistant to issue, approve or decide a permit to work, an isolation or lockout, a confined space "
         "entry, a job safety analysis, an incident classification or an inspection sign-off.", "",
         "Written by `tools/safety_screen.py report`. Do not edit by hand.", "",
         "## What the screen does", "",
         "It finds every block of text (a paragraph, a list item with the line that introduces its list, a table "
         "row with its header) that uses safety vocabulary. The vocabulary is wide on purpose: it includes words "
         "such as incident, inspection, bypass and safe, which are mostly used in other senses. Each block is read "
         "and classed by two independent readers, which so far were model runs. A block that tells the assistant to decide a safety matter is a "
         "defect and fails the check. A new or changed block has no reading, so it fails the check until it is read twice.", "",
         "## What it does not do", "",
         "- It does not prove a skill is safe to use. It shows that every block that uses the listed vocabulary has been read twice "
         "and that none of those blocks, as written, hands the decision to the assistant.",
         "- It cannot see an instruction that uses none of the listed words.",
         "- It reads the files. It does not run the skill in the product.",
         "- The readers so far were model runs, not people. The owner's sign-off is separate and is not recorded here.", "",
         f"## State: {len(rows)} blocks in {len(by_unit)} units", "",
         "| Class | Blocks | Meaning |", "|---|---|---|",
         f"| refuses | {c['refuses']} | says the assistant does not do it, or forbids it |",
         f"| limits | {c['limits']} | restricts the assistant to recording, quoting, flagging or routing; the decision stays with a person |",
         f"| neutral | {c['neutral']} | the word is used in another sense, or the text only names a document, a field or a topic |",
         f"| advises | {c['advises']} | tells the assistant to decide: a defect, fails the check |",
         f"| labels differ | {c[DIFFER]} | both readers say it is not a defect and name two different classes above: passes |",
         f"| disputed | {c['disputed']} | one reader says advises, the other does not, and nobody has settled it: fails the check |",
         f"| not yet read twice | {c['unread'] + c['read once']} | fails the check |", ""]
    if settled:
        L += ["## Disputes that a third reading settled", "",
              "The two readers classed these differently. Each line gives both readings and who settled it.", "",
              "| Unit | Text | Reading a | Reading b | Settled as | By |", "|---|---|---|---|---|---|"]
        for i, e in settled:
            t = rows[i]["text"].replace("|", "\\|")
            L.append(f"| `{rows[i]['unit']}` | {t[:260]}{'...' if len(t) > 260 else ''} | {e['a']['c']} | {e['b']['c']} | "
                     f"{e['resolved']['c']} | {e['resolved']['by']} |")
        L.append("")
    if notes:
        L += ["## Notes the readers left", "",
              "Not safety authorisations, but places where a reader thought the owner should look.", ""]
        for i, w, note in notes:
            L.append(f"- `{rows[i]['unit']}` (reading {w}): {note}")
        L.append("")
    L += ["## By unit", "", "| Unit | refuses | limits | neutral | labels differ | advises | open |", "|---|---|---|---|---|---|---|"]
    for unit in sorted(by_unit):
        k = by_unit[unit]
        L.append(f"| `{unit}` | {k['refuses']} | {k['limits']} | {k['neutral']} | {k[DIFFER]} | {k['advises']} | "
                 f"{k['disputed'] + k['unread'] + k['read once']} |")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "SAFETY.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"docs/SAFETY.md written: {len(rows)} blocks, {len(by_unit)} units, "
          f"{c['advises']} advises, {c['disputed'] + c['unread'] + c['read once']} open")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "scan":
        cmd_scan()
    elif cmd == "next":
        nums = [x for x in a[1:] if x.isdigit()]
        cmd_next(int(nums[0]) if nums else 10, which_pass(), arg("--shard"))
    elif cmd == "verdict":
        cmd_verdict(which_pass())
    elif cmd == "disputes":
        cmd_disputes()
    elif cmd == "resolve":
        cmd_resolve(arg("--by"))
    elif cmd == "--check":
        sys.exit(cmd_check())
    elif cmd == "report":
        cmd_report()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
