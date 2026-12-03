# Checklist for the agent that builds a skill

Last updated: 2026-12-03. Follow every rule. Each one comes from a problem we saw, or from the format's documentation.

## Folder

1. `.claude-plugin/plugin.json` exists at the top of the repository.
2. Each skill is at `skills/<skill-name>/SKILL.md`. The folder name and the skill's `name` are the same.
3. The plugin's `name` in `plugin.json` is the repository's name, in kebab-case.

## SKILL.md

4. The front matter has `name` and `description`, and nothing else.
5. The description says what the skill does, then "Use when..." with words people really type, then where to go instead, if another skill or task could be confused with it. The main use comes first.
6. The body is under about 500 lines. Longer detail is in `references/`, and each reference file is linked from `SKILL.md`.
7. There is nothing for maintainers in `SKILL.md`: no test instructions, no release steps. Those go in `README.md`.
8. Any step that publishes, deploys, deletes, overwrites or grants access asks the person for a clear yes first.
9. An MCP server the skill needs is named as a prerequisite. The plugin does not bring its own.
10. There is no client data, client name, secret or local path anywhere in the repository.

## Scripts

11. Anything that must give the same result every time is a script file in the skill's `scripts` folder.
12. `SKILL.md` says where the script is, relative to the skill's own folder.
13. No script and no instruction hard-codes `python3`. Use whichever of `python`, `py -3` or `python3` runs.
14. Scripts print plain ASCII text only.

## Zip

15. Raise `version` in `plugin.json` before every build.
16. Run `check_skill.py` and fix every `FAIL`. Then build the zip with `build_zip.py`. Do not rewrite either script, and do not type a zip command by hand.
17. The zip holds the contents of the repository's top folder, not the folder itself. It needs `.claude-plugin/` and `skills/`. Leave out `.git`.
18. Inside the zip, the path is exactly `.claude-plugin/plugin.json`, and every file name uses `/`, never `\`.
19. List the files in the zip and check rules 17 and 18 before you report that it is ready. `build_zip.py` prints the list.

## Before you finish

20. Ask the person before you push, publish a release or create anything outside the repository's folder.
21. Tell the person what you built, which version it is, what the check warned about, and what was not tested.
