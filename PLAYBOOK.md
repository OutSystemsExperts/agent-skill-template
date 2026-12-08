# Playbook: build a skill from this template

For the agent. A colleague gave you this file and wants a new skill. Work through the steps in order, in the repository that holds this file. `AGENT-CHECKLIST.md` holds the rules; this file holds the order.

## Before you start

- Work only inside this repository's folder.
- Ask the person before you push, publish a release, or create anything outside this folder.
- Never put client data, client names, keys, passwords or paths from someone's computer in any file. Use made-up data.

## Step 1: Ask the person

Ask these questions, and wait for the answers. Skip a question the person already answered.

1. What should the skill do, in one sentence?
2. What will people type when they need it? Ask for two or three real phrases.
3. What does it need from the person, and what does it produce?
4. Does any step publish, deploy, delete, overwrite or grant access?
5. Does it work for O11 only, for ODC only, or for both?
6. Does it need an MCP server or any other tool to be set up first?
7. When you ask an agent for this task today, without a skill, what does it get wrong?
8. Is there another skill or task that people could confuse with this one?
9. Who owns the skill: which person or team answers questions about it?

If the answer to question 1 needs "and" to join two different jobs, propose two skills and build the first. Two jobs are different when a person would ask for them at different times. Two parts of one pass over the same input are one job.

## Step 2: Name it

- Choose a kebab-case name that says what the skill does. Start it with `o11-` or `odc-` when it works for one platform only. Use no prefix when it works for both.
- The repository's name is the skill's name with `-skill` at the end: the skill `odc-release-notes` lives in the repository `odc-release-notes-skill`. The suffix marks skill repositories in the organization. If this folder's name does not end in `-skill`, tell the person.
- Tell the person the name and continue unless they object.

## Step 3: Set up the plugin

- In `.claude-plugin/plugin.json`, set `name` to the repository's name. That is this folder's name, unless the person says the repository is called something else. Write one sentence about the skill in `description`.
- Set `version` to `0.1.0` for the first build. Raise it before every later build.
- Rename `skills/check-before-you-share/` to `skills/<skill-name>/`.
- Delete the example's content from that folder: every file and subfolder under `scripts`, `references` and `examples`. Then delete each of those three folders that your skill will not use.
- Leave the example's `SKILL.md` where it is. You replace its whole content in step 4.
- Delete the two files in `tests/`. They test the template's own example.
- Keep `PLAYBOOK.md`, `AGENT-CHECKLIST.md`, `check_skill.py`, `build_zip.py` and `.gitignore` as they are. The next change to the skill needs them. For that change, skip steps 2 and 3.

## Step 4: Write SKILL.md

Follow rules 4 to 10 of `AGENT-CHECKLIST.md`. In short:

- Front matter: `name` and `description` only. The name is the folder's name.
- Description: what the skill does, then "Use when..." with the person's phrases from question 2, then where to go instead, from question 8. If the person named nothing for question 8, leave that part out.
- Body: what the skill needs, the steps, the rules, and when it is done.
- Make the points from question 7 explicit rules. They are why the skill exists.
- If the answer to question 4 is yes, write the question the agent must ask before that step, word for word. If it is no, write nothing about it.
- Name any MCP server from question 6 under "What you need".
- Keep it under 500 lines. Put long detail in `references/` and name each file in `SKILL.md`.

## Step 5: Add scripts, only if needed

Write a script when a step must give the same result every time, such as counting, parsing or building a file from a template. Follow rules 11 to 14 of `AGENT-CHECKLIST.md`. Name each script in `SKILL.md`, and add a test for each script in `tests/`.

When the person's answers do not say what the script does in some case, such as an empty file or a wrong value, choose the behaviour that reports the case instead of hiding it. Keep a list of these choices for your report.

Keep any trial files inside this repository's `dist` folder or the system's temporary folder, and delete them afterwards. Create `dist` if it is not there; git ignores it.

## Step 6: Add an example

Put made-up input and the expected result under `skills/<skill-name>/examples/`. Add one case for each point from question 7: one input file and one file with the expected result. Name the example files in `SKILL.md`. If the skill has a script, run it on the input and save what it really produced as the expected result. Then check at least one expected result another way, such as a separate calculation. A wrong script also produces a wrong expected result.

## Step 7: Rewrite the README

Replace `README.md` with a short one for this skill: what it does, its status (In Development), its owner from question 9, and a "Tried on" line that says it has not been tried yet. Keep three things from the template's README: the "Install in Claude Desktop" section, with `<plugin name>` replaced by your plugin's name; the check and build commands; and the "Run the tests" section, if you wrote a test. Drop the rest.

## Step 8: Check

Run the check, with whichever of `python`, `py -3` or `python3` runs:

```
python check_skill.py
```

Fix every `FAIL` and run it again until none is left. Keep the list of `WARN` lines for your report.

## Step 9: Build

```
python build_zip.py
```

It prints the zip's path and its files. Do not build the zip any other way, and do not change `check_skill.py` or `build_zip.py`.

## Step 10: Report to the person

Tell the person, in plain words:

- the skill's name, the plugin's version, and where the zip is;
- every `WARN` the check printed;
- every choice from your list in step 5, so the person can correct it;
- what you did not test. You have not run the skill in Claude Desktop;
- what they do next: install the zip in Claude Desktop, start a new session, ask for the task without naming the skill, and write in the README what happened. Then create the skill's record in PS Forge, the Professional Services list of approved skills, with the type Agentic Skill. The record stays Pending Approval until someone approves it there. That approval is the review.

Stop here. Do not commit, push or publish unless the person asks.
