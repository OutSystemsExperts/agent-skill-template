#!/usr/bin/env python
"""Check the repository, then build the zip for upload in Claude Desktop. Standard library only.

  python build_zip.py                  the plugin zip: dist/<plugin name>.zip
  python build_zip.py --skill <name>   one skill without the plugin: dist/<name>-skill.zip

It runs check_skill.py first and builds nothing when a rule fails. Prints ASCII only.
"""
import argparse
import json
import os
import sys
import zipfile

import check_skill

ROOT = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}


def fail(message):
    print("ERROR: " + message)
    sys.exit(1)


def add_folder(archive, folder, base):
    for current, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for file_name in sorted(files):
            if file_name in SKIP_FILES or file_name.endswith(".pyc"):
                continue
            full = os.path.join(current, file_name)
            archive.write(full, os.path.relpath(full, base).replace(os.sep, "/"))


def build(target, folders, base):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for folder in folders:
            add_folder(archive, folder, base)
    with zipfile.ZipFile(target) as archive:
        return archive.namelist()


def check_zip(names, single):
    if any("\\" in n for n in names):
        fail("a file name in the zip uses a backslash.")
    if single:
        if "SKILL.md" not in names:
            fail("the zip has no SKILL.md at its top.")
    else:
        if ".claude-plugin/plugin.json" not in names:
            fail("the zip has no .claude-plugin/plugin.json at its top.")
        if not any(n.startswith("skills/") and n.endswith("/SKILL.md") for n in names):
            fail("the zip has no skills/<name>/SKILL.md.")


def main():
    parser = argparse.ArgumentParser(description="Check the repository and build the zip.")
    parser.add_argument("--skill", help="build one skill without the plugin")
    args = parser.parse_args()

    report = check_skill.run_checks(ROOT)
    for line in report.lines:
        if not line.startswith("PASS"):
            print(line.encode("ascii", "backslashreplace").decode("ascii"))
    if report.failed:
        fail("%d rule(s) failed. Nothing was built. Fix them and run again." % report.failed)
    print("CHECK: PASS  (%d warnings)" % report.warned)

    with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as handle:
        manifest = json.load(handle)
    skills = check_skill.skill_folders(ROOT)
    if args.skill:
        if args.skill not in skills:
            fail("no skill named " + args.skill + ". Found: " + ", ".join(skills))
        folder = os.path.join(ROOT, "skills", args.skill)
        target = os.path.join(ROOT, "dist", args.skill + "-skill.zip")
        names = build(target, [folder], folder)
        print("BUILT: dist/" + args.skill + "-skill.zip  (one skill, no plugin file)")
        print("NOTE: Claude Desktop sets the version of a single-skill upload itself.")
    else:
        target = os.path.join(ROOT, "dist", manifest["name"] + ".zip")
        names = build(target, [os.path.join(ROOT, ".claude-plugin"), os.path.join(ROOT, "skills")], ROOT)
        print("BUILT: dist/" + manifest["name"] + ".zip")
        print("PLUGIN: " + manifest["name"] + "  VERSION: " + manifest["version"])
        print("SKILLS: " + ", ".join(skills))
    check_zip(names, bool(args.skill))
    print("FILES: " + str(len(names)))
    for entry in names:
        print("  " + entry)


if __name__ == "__main__":
    main()
