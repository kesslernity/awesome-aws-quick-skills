# Overrides

Everything in `skills/` is generated from the source repository. An override is the exception: a file here replaces or edits the generated text for one skill, and the generator records it in `MANIFEST.json` so the deviation is visible rather than buried in a diff.

Three forms, all optional, all keyed by skill name:

| File | Effect |
|---|---|
| `overrides/<name>/description.txt` | replaces the front matter description |
| `overrides/<name>/patch.json` | a list of `{old, new, why}` edits applied to the body |
| `overrides/<name>/references/<file>.md` | replaces that reference file |

The generator stops, and writes nothing, if a folder here matches no generated skill, or if a folder holds a file other than the three above. The one exception is `.DS_Store`, the file macOS Finder writes: it is ignored and does not stop the run. A reference file override counts only when the source skill has a reference file of that name. So a typo in a folder or file name stops the next run. Without that stop, the correction would never ship and nobody would be told.

A `patch.json` is a list of edits, each with three text values that are not empty: `old`, `new` and `why`. Anything else stops the run with a message. An edit must match its `old` string **exactly once**. If upstream rewrites that passage the count changes, the generator stops, and the override gets reviewed instead of silently going stale.

An override is shipped as it is written. The vendor phrase rule is not applied to an override's text, because an override is text written for AWS Quick on purpose. The check that stops the run when the phrase is left outside code does read it.

## Why anything would be overridden

Only where the source text describes another runtime's behaviour and would be wrong in AWS Quick. Vendor nouns are not a reason. The one vendor phrase the generator knows, "declarative agent(s)", is rewritten to "agent(s)" by a rule in `tools/generate.py`, not by a list of substrings: any letter case, across a line break, on word boundaries, outside code. The rule text is written to `MANIFEST.json` under `term_map`. If the phrase is still present outside code after the rewrite (a compound such as "non-declarative agents" has no mechanical rewrite), the generator stops, and a `patch.json` here is one of the two ways to fix it. The other is to change the wording upstream.

There are no overrides today. One skill, `skill-file-reviewer`, is excluded instead of overridden, because its whole rule set is about another runtime's file format and a patch would not be enough. It comes back with an override once a rule set for AWS Quick skills has been written and run in the product. The reason is recorded in `MANIFEST.json` under `excluded`.
