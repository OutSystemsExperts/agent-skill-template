#!/usr/bin/env python
"""Check this repository against AGENT-CHECKLIST.md. Standard library only. Prints ASCII only.

Run from anywhere:  python check_skill.py
Exit code 0 when no rule fails, 1 otherwise. A WARN needs a person to look; it does not fail.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {".git", "dist", "__pycache__", "node_modules", ".venv"}
TEXT_EXT = {".md", ".txt", ".py", ".ps1", ".json", ".yaml", ".yml", ".sh", ".csv", ".toml", ".cfg", ".ini", ""}
OWN_FILES = {"check_skill.py", "build_zip.py"}

SECRET = re.compile(
    r"(?i)\b(api[_-]?key|secret|token|passw(?:or)?d|pwd|client[_-]?secret|connection[_-]?string)"
    r"\b[\"']?\s*[:=]\s*[\"']?(?!\[REMOVED-)([^\s\"',;<>{}()]{8,})")
PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
LOCAL_PATH = re.compile(r"(?i)\b[A-Z]:\\Users\\[^\\\s<>]+\\|/Users/[^/\s<>]+/|/home/[^/\s<>]+/")
RISKY = re.compile(r"(?i)\b(publish|deploy|delete|grant|drop|overwrite)")
ASKS = re.compile(r"(?i)\b(ask|clear yes|confirm|may i)\b")
MAINTAINER = re.compile(r"(?i)\b(unittest|pytest|run the tests|release steps|changelog)\b")


class Report:
    def __init__(self):
        self.lines = []
        self.failed = 0
        self.warned = 0

    def add(self, level, rule, message):
        if level == "FAIL":
            self.failed += 1
        if level == "WARN":
            self.warned += 1
        self.lines.append("%-4s rule %-2s  %s" % (level, rule, message))

    def passed(self, rule, before, message):
        """Add a PASS line when the rule added no FAIL since `before`."""
        if self.failed == before:
            self.add("PASS", rule, message)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def rel(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def all_files(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            yield os.path.join(folder, name)


def front_matter(text):
    match = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not match:
        return None, {}
    keys = re.findall(r"^([A-Za-z_-]+):", match.group(1), re.M)
    values = dict(re.findall(r"^([A-Za-z_-]+):[ \t]*(.*)$", match.group(1), re.M))
    return keys, values


def skill_folders(root):
    base = os.path.join(root, "skills")
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))


def check_plugin(root, report):
    path = os.path.join(root, ".claude-plugin", "plugin.json")
    if not os.path.isfile(path):
        report.add("FAIL", 1, ".claude-plugin/plugin.json is missing.")
        return {}
    try:
        manifest = json.loads(read(path))
    except ValueError as error:
        report.add("FAIL", 1, ".claude-plugin/plugin.json is not valid JSON: " + str(error))
        return {}
    report.add("PASS", 1, ".claude-plugin/plugin.json exists.")
    before = report.failed
    name = manifest.get("name", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name or ""):
        report.add("FAIL", 3, "plugin name must be kebab-case: " + repr(name))
    elif name.startswith(("claude-", "anthropic-")):
        report.add("FAIL", 3, "plugin name must not start with claude- or anthropic-.")
    elif name != os.path.basename(root):
        report.add("WARN", 3, "plugin name %r is not the folder name %r. Check it is the repository's name."
                   % (name, os.path.basename(root)))
    report.passed(3, before, "plugin name is kebab-case: " + name)
    before = report.failed
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", ""))):
        report.add("FAIL", 15, "plugin.json needs a version like 0.1.0. Found: " + repr(manifest.get("version")))
    report.passed(15, before, "version is " + str(manifest.get("version")) + ". Raise it before every build.")
    before = report.failed
    if "mcpServers" in manifest or os.path.isfile(os.path.join(root, ".mcp.json")):
        report.add("FAIL", 9, "the plugin brings its own MCP server. Name the server as a prerequisite instead.")
    report.passed(9, before, "the plugin brings no MCP server of its own.")
    return manifest


def check_skill(root, skill, report):
    folder = os.path.join(root, "skills", skill)
    path = os.path.join(folder, "SKILL.md")
    where = "skills/" + skill + "/SKILL.md"
    if not os.path.isfile(path):
        report.add("FAIL", 2, where + " is missing.")
        return
    text = read(path)
    keys, values = front_matter(text)
    if keys is None:
        report.add("FAIL", 4, where + " has no front matter.")
        return
    before = report.failed
    if values.get("name", "").strip() != skill:
        report.add("FAIL", 2, where + ": name %r is not the folder name %r." % (values.get("name", ""), skill))
    report.passed(2, before, where + ": name matches the folder.")
    before = report.failed
    if sorted(keys) != ["description", "name"]:
        report.add("FAIL", 4, where + ": front matter must hold name and description only. Found: " + ", ".join(keys))
    report.passed(4, before, where + ": front matter holds name and description only.")
    before = report.failed
    description = values.get("description", "")
    if "use when" not in description.lower():
        report.add("FAIL", 5, where + ": the description does not say \"Use when\".")
    if len(description) > 1536:
        report.add("WARN", 5, where + ": the description has %d characters. Claude cuts it at 1536." % len(description))
    report.passed(5, before, where + ": the description says when to use the skill.")
    before = report.failed
    lines = text.count("\n") + 1
    if lines > 500:
        report.add("FAIL", 6, where + " has %d lines. Keep it under 500." % lines)
    for sub, rule in (("references", 6), ("scripts", 12)):
        sub_dir = os.path.join(folder, sub)
        if os.path.isdir(sub_dir):
            for name in sorted(os.listdir(sub_dir)):
                if os.path.isfile(os.path.join(sub_dir, name)) and name not in text:
                    report.add("FAIL", rule, where + " does not mention " + sub + "/" + name + ".")
    report.passed(6, before, where + ": %d lines, and every reference and script file is named in it." % lines)
    if MAINTAINER.search(text):
        report.add("WARN", 7, where + " mentions tests or releases. Notes for maintainers go in README.md.")
    if RISKY.search(text) and not ASKS.search(text):
        report.add("WARN", 8, where + " has a step that changes something and no question before it.")


def check_content(root, report):
    before = report.failed
    for path in all_files(root):
        name = rel(root, path)
        if os.path.splitext(path)[1].lower() not in TEXT_EXT or os.path.getsize(path) > 2 * 1024 * 1024:
            continue
        if name in OWN_FILES or name.startswith("tests/"):
            continue
        text = read(path)
        example = "/examples/" in "/" + name
        is_script = "/scripts/" in name
        for number, line in enumerate(text.splitlines(), 1):
            spot = "%s:%d" % (name, number)
            if PRIVATE_KEY.search(line) or SECRET.search(line):
                report.add("WARN" if example else "FAIL", 10,
                           spot + " looks like a key or password." + (" Check it is made up." if example else ""))
            if LOCAL_PATH.search(line) and not is_script:
                report.add("WARN" if example else "FAIL", 10, spot + " holds a path on someone's own computer.")
            if name.endswith(".md") and "python3" in line and "py -3" not in line:
                report.add("FAIL", 13, spot + " hard-codes python3. Say: whichever of python, py -3 or python3 runs.")
            if is_script and re.search(r"[\"']python3[\"' ]", line):
                report.add("FAIL", 13, spot + " hard-codes python3 in a command.")
        if is_script:
            try:
                text.encode("ascii")
            except UnicodeEncodeError:
                report.add("WARN", 14, name + " holds non-ASCII characters. Check it prints plain ASCII only.")
    report.passed(10, before, "no key, password or personal path outside the examples; no hard-coded python3.")


def run_checks(root=ROOT):
    report = Report()
    check_plugin(root, report)
    skills = skill_folders(root)
    if not skills:
        report.add("FAIL", 2, "skills/ holds no skill folder.")
    for skill in skills:
        check_skill(root, skill, report)
    check_content(root, report)
    report.add("SKIP", "", "rules 11, 20 and 21 need a person. Rules 16 to 19 are checked by build_zip.py.")
    return report


def main():
    report = run_checks()
    for line in report.lines:
        print(line.encode("ascii", "backslashreplace").decode("ascii"))
    print("RESULT: %s  (%d failed, %d warnings)" % ("FAIL" if report.failed else "PASS", report.failed, report.warned))
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
