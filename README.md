# PS skill template

A starting point for a skill repository in the OutSystemsExperts organization. One repository is one plugin, and it builds one zip that installs in Claude Desktop.

It ships with one working skill, `check-before-you-share`, so you can see every part in use: a `SKILL.md`, a script, a reference file, an example and a safety question.

## Start a new skill

1. In GitHub, choose **Use this template** and create your repository. Use a kebab-case name that ends in `-skill`, for example `odc-release-notes-skill`. The suffix marks skill repositories in the organization.
2. In `.claude-plugin/plugin.json`, set `name` to the repository name, and write your own `description`.
3. Rename `skills/check-before-you-share/` to your skill's name, without the `-skill` suffix (`odc-release-notes`), and replace its content. The folder name and the `name` in `SKILL.md` must be the same.
4. Give your agent `PLAYBOOK.md` and ask it to build the skill with you. It follows the rules in `AGENT-CHECKLIST.md`.
5. Check the repository: `python check_skill.py`. Fix every line that starts with `FAIL`, and read every `WARN`.
6. Build the zip: `python build_zip.py`. It runs the check first, and writes `dist/<plugin name>.zip` only when no rule fails.
7. Install it in Claude Desktop and try it (below).
8. Replace this README with your own: what the skill does, its status, its owner, and where it was tried.

## Layout

```
.claude-plugin/plugin.json     plugin name, version and description
skills/<skill-name>/
    SKILL.md                   what the agent reads
    scripts/                   steps that must give the same result every time
    references/                detail the agent reads only when it needs it
    examples/                  made-up input and the expected result
PLAYBOOK.md                    the steps your agent follows to build a skill
AGENT-CHECKLIST.md             rules for the agent that builds the skill
check_skill.py                 checks the repository against the checklist
build_zip.py                   runs the check, then builds the zip
tests/                         tests for maintainers; not in the zip
README.md                      for people; not in the zip
```

A repository can hold several skills that belong together. Add one folder per skill under `skills/`.

## Install in Claude Desktop

1. Open **Settings**, then **Customize**, **Plugins**, **+ Add**, **Upload local plugin**.
2. Choose `dist/<plugin name>.zip` and press **Upload**. Claude warns that the plugin may run code; continue only for a source you trust.
3. Start a new session. A session that was already open does not see the upload.

## One skill without a plugin

If you share one skill only, you can build a simpler zip:

```
python build_zip.py --skill <skill-name>
```

It writes `dist/<skill-name>-skill.zip`, with `SKILL.md` at the top and no `plugin.json`. It uploads on the same page. Claude Desktop names it after the skill and sets its version itself, so use the plugin zip when you want to set the version or ship several skills.

## Other agents

The skill folder follows the open Agent Skills format. Gemini CLI's documentation says it reads the same `SKILL.md`, with `name` and `description`, from `.gemini/skills/` or `.agents/skills/`, and that it installs a skill from a Git repository or a local folder with `gemini skills install`. We have not tried it. The plugin zip is for Claude Desktop only.

## What the check covers

`check_skill.py` checks rules 1 to 6, 9, 10, 12, 13 and 15 of the checklist, and warns on rules 7, 8 and 14. `build_zip.py` checks rules 16 to 19. Rules 11, 20 and 21 need a person. A pass means the layout is right; it does not mean the skill works. Try it in Claude Desktop.

To update: raise `version` in `plugin.json`, build again, upload, press **Replace**, and start a new session.

## Run the tests

```
python -m unittest discover tests
```

## Status of this template

- **Status:** In Development. Version `0.1.1`.
- **Owner:** Professional Services.
- **Tried on:** the tests ran on macOS with Python 3.12. On a Windows 11 virtual machine on 3 December 2026, the check, the 18 tests and both zip builds passed, and both zips were installed in Claude Desktop, where the example skill ran. On the same day the plugin zip was uploaded to the company's Claude Desktop on Windows: the upload was accepted and, called by name, the example skill found the 5 planted hits, masked the key and asked before cleaning. In a new session that did not name the skill, Claude picked it and reported the same 5 hits.
