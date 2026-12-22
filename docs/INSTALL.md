# Install a skill in AWS Quick

Steps are from the AWS Quick User Guide page "Teach agents with skills", read live on 30 November 2026. We followed both routes that day, in the web browser, on a free trial account: **From file** with the zip of `cfo-reviewer`, and **From folder** with a hand-written skill that has no `references/` folder. The route used for `meeting-minutes-writer` was not recorded. So we cannot yet say that `references/` comes across when a skill is imported from its folder. AWS Quick changes often: if a button here is not where the page says, trust the product and tell us.

You need permission to use skills. An administrator can restrict skills through custom permissions. If you do not see the Skills page, that is the first thing to ask about.

## From the archive

1. Download the skill's zip: use the **Download** link on its line in the [README](../README.md#skills-by-area-of-work). The file is `dist/skills/<name>.zip` of this repository. The archive holds one folder, named after the skill, with `SKILL.md` at its root. If your computer unpacks the zip by itself, keep the folder and use the route "From the folder" below.
2. In AWS Quick, open the **Skills** page. In the web browser on 30 November 2026 it was the **Skills** tab under **Customize**.
3. Choose **Create**, and then choose **From file**.
4. Select the `.zip` file.
5. Read the skill: it is the set of instructions the assistant will follow. If there is a line you cannot explain, do not save it. Otherwise, save it.

## From the folder

1. Clone this repository, or download it and unzip it, or use the folder your computer made from one skill's zip.
2. On the **Skills** page, choose **Create**, and then choose **From folder**.
3. Select the skill's own folder: `skills/<category>/<name>/` in the repository, or the folder your computer made from the zip. It is the folder that holds `SKILL.md`, not the category above it.
4. Read the skill: it is the set of instructions the assistant will follow. If there is a line you cannot explain, do not save it. Otherwise, save it.

## From the single file

**From file** also takes a `.md` file. Use this only for a skill that has no `references/` folder, because a single file cannot carry one. `MANIFEST.json` lists the reference files of every skill; an empty list means the single file is the whole skill.

## Before you rely on it

1. Open the skill's detail panel and check three things: the name is shown, the description is shown, and the instructions start at the first heading, not at a line of dashes. If the name is blank, the front matter did not parse. Tell us.
2. Choose **Try it** to start a conversation with the skill loaded.
3. A skill you own has a draft and a published version. Choose **Publish** when the draft is the one you want to run. Publishing does not share the skill with anyone.

## If the skill cannot be published

On 30 November 2026, in the web browser, we imported a skill whose `SKILL.md` had no `description`, with **Create**, then **From folder**. At **Publish** the product refused, with this message: "Cannot publish. A description is required to publish. Add one in the skill's SKILL.md." We did not record whether the skill stayed in the Skills list as a draft. Every skill here has a description, and `tools/verify.py` fails one that does not.

## If the skill does not appear

The user guide page has no step for this. An older AWS source does: the format reference in AWS's official skill catalog (`skills/aws-quick/agent-to-quick-skill/references/quick-skill-format.md`, header dated 8 September 2026, written for the desktop application). It says to restart Quick desktop after an upload, and adds: "The skill will not activate until you do. Upload processing can take up to five minutes; if Quick does not recognise the skill, restart again." It also gives a check: ask `Tell me about <skill name>`.

So, on the desktop application, before you decide a skill failed to install:

1. Wait five minutes.
2. Restart the desktop application.
3. Ask for the skill by name again.

On 30 November 2026 we imported skills in the web browser, on a free trial account, and they loaded in a browser chat the same day. There is nothing to restart there, and we did not record how long after each import the skill was first asked for. We have not tested the desktop application, so we cannot say whether the restart is still needed on it. The two sources are set side by side in [FORMAT.md](FORMAT.md). If you needed the restart, or did not, tell us.

## Using a skill

- By name: mention the skill in your message.
- Automatically: AWS Quick loads a skill when your request matches its description. Our runs used this route: for example, "CFO review for this file" loaded `cfo-reviewer`.
- In our runs the answer did not say which skill ran. On 30 November 2026, in the web browser, the only line above the answer of our first probe read "Checked context". Above the answer of a probe that ran a web search it read "Searched the web, Checked context". Neither line names a skill.
- **Try it**, from the detail panel.

## Good to know before you upload

Each point is read from AWS's documentation or from AWS's own skill catalog, with the date it was read. None rests on our runs. The runs of 30 November 2026 are consistent with the first one: `cfo-reviewer` loaded in the web browser on the request "CFO review for this file", which does not give its exact name. `meeting-minutes-writer` loaded on a typed request whose words were not recorded. Asking by exact name has not been tried. Sources are in [FORMAT.md](FORMAT.md).

**AWS Quick finds a skill by its name and description, and reads the instructions only when your request matches or you name the skill.** So when you do not name the skill, its name and description are all the agent has to match your request against. A description that does not say when to use the skill leaves it little beyond the name. Every description here says when.

**The opening block has four rules, and AWS's format reference says breaking one raises no error.** Line 1 is exactly `---`. A line that is exactly `---` closes the block. One key per line, starting in the first column. No `#` in front of a key. `tools/verify.py` checks all four. None of the four has been broken in the product here.

**Three keys are treated as required by AWS's packaging checker:** `name`, `display_name` and `description`. The name is lowercase letters, digits and single hyphens, and it must match the folder name.

**An agent can use all your skills until you give it a list.** Add specific skills to an agent and it is limited to those. Remove them and it can use all of them again.

**A skill points to its tools and does not contain them.** AWS's guide says tools are defined separately, as connectors or built-in capabilities. It does not say what the person you share a skill with needs, so check that they have the same connectors. No skill in this repository is written to need a connector: each one takes a file the user attaches or text the user pastes, and some can also read a source the agent can already reach. That is read from the skill texts, and only two skills have been run. One, `sharepoint-review-sweeper`, is about a SharePoint library and takes an export of its listing.

**Some skill names here are also names in AWS's official catalog.** The README lists them. What AWS Quick does when both are installed has not been tested. `tools/verify.py` warns on each. The list of official names it compares against is `tools/official-skill-names.txt`, taken on 30 November 2026 from the catalog at commit `2d31578` (dated 25 November 2026).

## Limits that apply

A skill can be at most 6 MB and one user can hold 1,000 skills (AWS Quick User Guide, "Usage limits", read 30 November 2026). The README names the largest skill here and gives its size: kilobytes, not megabytes.

## What these skills need

As written, nothing beyond AWS Quick itself: no skill here is written to need a connector. Each takes a file you attach or text you paste, and some can also read a source the agent can already reach. That is read from the skill texts, not seen in the product: only two of the skills have been run there so far (see [TESTING.md](TESTING.md)). A skill that says to read `references/<file>.md` needs the folder or the zip, not the single file.

## Check a folder yourself

```bash
python3 tools/verify.py PATH    # any folder that holds skill folders, at any depth
```

The checker needs PyYAML. A pass means the files meet the rules the checker knows. The sources of the format rules are in [FORMAT.md](FORMAT.md), and the full list of checks is `tools/verify.py` itself. It does not mean AWS Quick ran them.
