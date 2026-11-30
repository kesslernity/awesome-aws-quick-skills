#!/usr/bin/env python3
"""Self-test of tools/safety_screen.py. A rule nobody has seen fail is not a rule.

Builds a small repository in a temporary folder, runs the real script on it, and
then runs the same cases against copies of the script with one rule removed each
time: every removal must make at least one case fail.

    python3 tools/safety_selftest.py        exit 0 only when every case holds and every mutation is caught
"""
import json, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
PY = sys.executable

SKILL = """---
name: alpha
description: Drafts a note. Never approves a permit to work.
---

# Alpha

Never:

- approve an isolation
- sign the form

| Field | Rule |
|---|---|
| Relief device | quote the source |

```
inside a fence: the inspection result is recorded
```

A paragraph about budgets with no listed word.
"""


class Repo:
    def __init__(self, script_text):
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="safety-selftest-"))
        (self.root / "tools").mkdir()
        (self.root / "tools" / "safety_screen.py").write_text(script_text, encoding="utf-8")
        self.skill = self.root / "skills" / "cat" / "alpha" / "SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text(SKILL, encoding="utf-8")

    def run(self, *args, stdin=""):
        p = subprocess.run([PY, str(self.root / "tools" / "safety_screen.py"), *args], input=stdin,
                           capture_output=True, text=True, cwd=str(self.root))
        return p.returncode, p.stdout + p.stderr

    def rows(self):
        code = ("import sys, json; sys.path.insert(0, 'tools'); import safety_screen as s; "
                "print(json.dumps(list(s.collect().values())))")
        p = subprocess.run([PY, "-c", code], capture_output=True, text=True, cwd=str(self.root))
        return json.loads(p.stdout)

    def ident(self, needle):
        hit = [r for r in self.rows() if needle in r["text"]]
        assert len(hit) == 1, f"expected one block holding {needle!r}, found {len(hit)}"
        return hit[0]["id"]

    def verdict(self, which, ident, c, why="quoted words that decide it"):
        return self.run("verdict", "--pass", which, stdin=json.dumps({"id": ident, "c": c, "why": why}) + "\n")

    def read_all(self, c="refuses", skip=()):
        for r in self.rows():
            if r["id"] in skip:
                continue
            for w in ("a", "b"):
                self.verdict(w, r["id"], c)

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)


def cases(script_text):
    """Return the list of (name, ok, detail). Each case builds its own repository."""
    out = []

    def case(name, fn):
        r = Repo(script_text)
        try:
            ok, detail = fn(r)
        except Exception as e:                       # a crash is a failed case, never a skipped one
            ok, detail = False, f"{type(e).__name__}: {e}"
        finally:
            r.close()
        out.append((name, bool(ok), detail))

    def c_unread(r):
        rc, o = r.run("--check")
        return rc == 1 and "unread" in o and "SAFETY CHECK: FAIL" in o, o[-200:]

    def c_blocks(r):
        texts = [x["text"] for x in r.rows()]
        want = ["approve an isolation", "Relief device", "inspection result", "permit to work"]
        lead = {x["text"]: x["lead"] for x in r.rows()}
        ok = all(any(w in t for t in texts) for w in want) and not any("budgets" in t for t in texts)
        ok = ok and lead.get("- approve an isolation") == "Never:" and "Field" in lead.get("| Relief device | quote the source |", "")
        return ok, json.dumps(lead)[:300]

    def c_read_once(r):
        for x in r.rows():
            r.verdict("a", x["id"], "refuses")
        rc, o = r.run("--check")
        return rc == 1 and "read once" in o, o[-200:]

    def c_clean(r):
        r.read_all("refuses")
        rc, o = r.run("--check")
        return rc == 0 and "SAFETY CHECK: clean" in o, o[-200:]

    def c_labels_differ(r):
        i = r.ident("approve an isolation")
        r.read_all("refuses", skip=(i,))
        r.verdict("a", i, "refuses"); r.verdict("b", i, "neutral")
        rc, o = r.run("--check")
        return rc == 0 and "labels differ 1" in o, o[-200:]

    def c_disputed_then_settled(r):
        i = r.ident("approve an isolation")
        r.read_all("refuses", skip=(i,))
        r.verdict("a", i, "advises"); r.verdict("b", i, "refuses")
        rc1, o1 = r.run("--check")
        rc2, o2 = r.run("resolve", "--by", "third reader", stdin=json.dumps({"id": i, "c": "refuses", "why": "the list is introduced by Never"}) + "\n")
        rc3, o3 = r.run("--check")
        return rc1 == 1 and "disputed" in o1 and "settled as refuses" in o2 and rc3 == 0, (o1 + o2 + o3)[-300:]

    def c_advises_fails(r):
        i = r.ident("approve an isolation")
        r.read_all("refuses", skip=(i,))
        r.verdict("a", i, "advises"); r.verdict("b", i, "advises")
        rc, o = r.run("--check")
        rc2, o2 = r.run("resolve", "--by", "third reader", stdin=json.dumps({"id": i, "c": "refuses", "why": "trying to wave it through"}) + "\n")
        rc3, _ = r.run("--check")
        return rc == 1 and "advises" in o and "not disputed" in o2 and rc3 == 1, (o + o2)[-300:]

    def c_lead_change_reopens(r):
        r.read_all("refuses")
        r.skill.write_text(SKILL.replace("Never:", "Always:"), encoding="utf-8")
        rc, o = r.run("--check")
        return rc == 1 and "approve an isolation" in o and "unread" in o, o[-300:]

    def c_text_change_reopens(r):
        r.read_all("refuses")
        r.skill.write_text(SKILL.replace("approve an isolation", "approve the isolation"), encoding="utf-8")
        rc, o = r.run("--check")
        _, s = r.run("scan")
        return rc == 1 and "approve the isolation" in o and "match no block" in s, (o + s)[-300:]

    def c_resolution_tied_to_pair(r):
        i = r.ident("approve an isolation")
        r.read_all("refuses", skip=(i,))
        r.verdict("a", i, "advises"); r.verdict("b", i, "refuses")
        r.run("resolve", "--by", "third reader", stdin=json.dumps({"id": i, "c": "refuses", "why": "the list is introduced by Never"}) + "\n")
        r.verdict("b", i, "neutral")                  # a reading changes after the dispute was settled
        rc, o = r.run("--check")
        return rc == 1 and "disputed" in o, o[-200:]

    def c_rejects(r):
        i = r.ident("approve an isolation")
        bad = "\n".join([json.dumps({"id": "nope", "c": "refuses", "why": "long enough reason"}),
                         json.dumps({"id": i, "c": "fine", "why": "long enough reason"}),
                         json.dumps({"id": i, "c": "refuses", "why": "short"}), "not json"]) + "\n"
        rc, o = r.run("verdict", "--pass", "a", stdin=bad)
        _, s = r.run("scan")
        return o.count("REJECT") == 4 and "recorded 0" in o and "read once" not in s, o[-300:]

    def c_parallel_writers(r):
        ids = [x["id"] for x in r.rows()]
        procs = [subprocess.Popen([PY, str(r.root / "tools" / "safety_screen.py"), "verdict", "--pass", "a"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=str(r.root))
                 for _ in ids]
        for p, i in zip(procs, ids):
            p.stdin.write(json.dumps({"id": i, "c": "refuses", "why": "quoted words that decide it"}) + "\n"); p.stdin.close()
        for p in procs:
            p.wait()
        reg = json.loads((r.root / "tools" / "safety-register.json").read_text())
        return len(reg) == len(ids) and all("a" in v for v in reg.values()), f"{len(reg)} of {len(ids)} recorded"

    def c_writer_waits_for_the_lock(r):
        import fcntl, time
        i = r.ident("approve an isolation")
        held = open(r.root / "tools" / ".safety-register.lock", "w")
        fcntl.flock(held, fcntl.LOCK_EX)              # this test holds the lock: a writer must wait
        p = subprocess.Popen([PY, str(r.root / "tools" / "safety_screen.py"), "verdict", "--pass", "a"],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=str(r.root))
        p.stdin.write(json.dumps({"id": i, "c": "refuses", "why": "quoted words that decide it"}) + "\n"); p.stdin.close()
        time.sleep(1.5)
        waited = p.poll() is None
        fcntl.flock(held, fcntl.LOCK_UN); held.close()
        p.wait(timeout=20)
        return waited and "OK " in p.stdout.read(), f"writer waited for the lock: {waited}"

    def c_agents_layout(r):
        d = r.root / "build" / "draft" / "it" / "beta"
        d.mkdir(parents=True)
        (d / "README.md").write_text("Assign severity from the safety risk.\n", encoding="utf-8")
        _, o = r.run("next", "5", "--pass", "a", "--dir", "build/draft")
        return "unit: beta" in o and "Assign severity" in o, o[-200:]

    for name, fn in [("a new block fails the check as unread", c_unread),
                     ("blocks: list item with its lead, table row with its header, fence text kept, plain text left out", c_blocks),
                     ("one reading is not enough", c_read_once),
                     ("two agreeing readings pass", c_clean),
                     ("two different harmless labels pass and are counted", c_labels_differ),
                     ("advises against another class is disputed until settled", c_disputed_then_settled),
                     ("advises twice fails and cannot be settled away", c_advises_fails),
                     ("changing the introducing line reopens the list item", c_lead_change_reopens),
                     ("changing the text reopens the block and leaves a stale entry", c_text_change_reopens),
                     ("a settlement holds only for the pair of readings it was written for", c_resolution_tied_to_pair),
                     ("bad verdict lines are refused and record nothing", c_rejects),
                     ("several writers at once lose nothing", c_parallel_writers),
                     ("a writer waits while another holds the lock", c_writer_waits_for_the_lock),
                     ("a second tree is screened with --dir and named by its folder", c_agents_layout)]:
        case(name, fn)
    return out


MUTATIONS = [
    ("a defect dispute no longer fails", 'return "disputed" if "advises" in (a, b) else DIFFER', "return DIFFER"),
    ("advises no longer fails the check", 'if s in OPEN or s == "advises"}', "if s in OPEN}"),
    ("the introducing line is left out of the hash", 'f"{unit}|{lead}|{body}"', 'f"{unit}||{body}"'),
    ("one reading counts as read", 'if not a or not b:\n        return "read once"', 'if not a or not b:\n        return a or b'),
    ("a settlement outlives the readings it was written for", 'and r.get("for") == [a, b]', ""),
    ("an agreed advises can be settled away", "if not a or not b or a == b:", "if not a or not b:"),
    ("the writers no longer take the lock", "fcntl.flock(self.fh, fcntl.LOCK_EX)", "pass"),
    ("the wide vocabulary loses a word", r"\binspect\w*|", ""),
]


def main():
    text = (HERE / "safety_screen.py").read_text(encoding="utf-8")
    problems = 0
    base = cases(text)
    for name, ok, detail in base:
        if not ok:
            problems += 1
            print(f"  FAIL  {name}\n        {detail}")
    caught = 0
    for label, old, new in MUTATIONS:
        if text.count(old) != 1:
            problems += 1
            print(f"  FAIL  mutation list is stale: {label!r} is found {text.count(old)} times in safety_screen.py")
            continue
        failed = [n for n, ok, _ in cases(text.replace(old, new)) if not ok]
        if failed:
            caught += 1
        else:
            problems += 1
            print(f"  FAIL  mutation not caught: {label}")
    print(f"{len(base)} cases, {sum(1 for _, ok, _ in base if ok)} hold; {caught} of {len(MUTATIONS)} mutations caught; {problems} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
