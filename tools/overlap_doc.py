#!/usr/bin/env python3
"""Write docs/OVERLAP.md from tools/overlap-data.json.

The data file records how each skill here relates to AWS's official skills catalog at one
commit: which official skill is nearest, and one sentence copied from each of the two files.
This script only lays that out. It states no opinion and ranks nothing.

    python3 tools/overlap_doc.py            write docs/OVERLAP.md
    python3 tools/overlap_doc.py --check    exit 1 when docs/OVERLAP.md is not what a write would produce
"""
import collections, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "tools" / "overlap-data.json"
OUT = ROOT / "docs" / "OVERLAP.md"


def cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def render():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    rows = d["rows"]
    c = collections.Counter(r["relation"] for r in rows)
    here = {p.parent.name for p in (ROOT / "skills").glob("*/*/SKILL.md")}
    listed = {r["skill"] for r in rows}
    tree = f"{d['catalog']}/tree/{d['catalog_commit']}/skills"
    L = ["# How this collection relates to AWS's official skills catalog", "",
         "Written by `tools/overlap_doc.py` from `tools/overlap-data.json`. Do not edit by hand.", "",
         f"AWS publishes its own skills for AWS Quick at <{d['catalog']}>. This page compares the {len(rows)} skills "
         f"here with that catalog as it stood at commit `{d['catalog_commit']}`, read on {d['read_on']}. "
         "It ranks nothing. It says where two skills cover the same ground, so you can read both and choose.", "",
         "Not affiliated with, or endorsed by, Amazon Web Services.", "",
         "## How the comparison was made", "", d["method"], "",
         "The sentences in the official columns below are copied from AWS's catalog at that commit. They are AWS's text, "
         "published by AWS under MIT No Attribution, and this repository's CC BY-SA 4.0 licence does not cover them.", "",
         "What this does not tell you: which skill gives the better result. Neither collection was run in the product for this comparison.", "",
         "## The count", "",
         "| Relation | Skills here | Meaning |", "|---|---|---|",
         f"| same job | {c['same_job']} | an official skill takes the same kind of input and produces the same kind of document. It may also take actions that ours leaves to the user |",
         f"| same subject, different job | {c['partial']} | an official skill covers the subject; the input, the output or the scope differs. Both files were read |",
         f"| a neighbour | {c['neighbour']} | a second search named an official skill on a nearby subject; the jobs differ. Descriptions only |",
         f"| no counterpart found | {c['none']} | two readers found no official skill on the subject |", ""]
    if here != listed:
        L += [f"**Out of date:** {len(here - listed)} skills here are not in the comparison and {len(listed - here)} compared skills are no longer here. "
              "Run the comparison again before relying on this page.", ""]

    def table(title, rel, intro):
        sel = sorted((r for r in rows if r["relation"] == rel), key=lambda r: (r["category"], r["skill"]))
        if not sel:
            return
        L.extend([f"## {title}", "", intro, "", "| Skill here | Official skill | A sentence from the official file | A sentence from ours |", "|---|---|---|---|"])
        for r in sel:
            L.append(f"| [`{r['skill']}`](../skills/{r['category']}/{r['skill']}/) | [`{r['official']}`]({tree}/{r['official']}) | "
                     f"{cell(r['quote_official'])} | {cell(r['quote_ours'])} |")
        L.append("")

    table("Same job", "same_job",
          "If you already have the official skill installed, read both before adding ours. Same job does not mean the two do the "
          "same things. For example, the official onboarding skill creates calendar events once the user approves them, and the "
          "official architecture decision record skill writes its file to a folder. Our two skills return text and leave each action to the user.")
    table("Same subject, different job", "partial",
          "One sentence from each file is quoted so that you can open both and compare. The quotes are checked word for word. "
          "They do not prove the classification, which rests on the two model readings described above.")
    sel = sorted((r for r in rows if r["relation"] == "neighbour"), key=lambda r: (r["category"], r["skill"]))
    if sel:
        L += ["## A neighbour", "", "| Skill here | Nearest official skill |", "|---|---|"]
        L += [f"| [`{r['skill']}`](../skills/{r['category']}/{r['skill']}/) | [`{r['official']}`]({tree}/{r['official']}) |" for r in sel]
        L.append("")
    sel = sorted((r for r in rows if r["relation"] == "none"), key=lambda r: (r["category"], r["skill"]))
    if sel:
        by = collections.defaultdict(list)
        for r in sel:
            by[r["category"]].append(r["skill"])
        L += ["## No counterpart found", ""]
        L += [f"- **{cat}**: " + ", ".join(f"`{s}`" for s in names) for cat, names in sorted(by.items())]
        L.append("")
    return "\n".join(L)


def main():
    text = render()
    if "--check" in sys.argv:
        same = OUT.is_file() and OUT.read_text(encoding="utf-8") == text
        print("OVERLAP: clean" if same else "OVERLAP: DRIFT, run tools/overlap_doc.py")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"docs/OVERLAP.md written: {len(text)} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
