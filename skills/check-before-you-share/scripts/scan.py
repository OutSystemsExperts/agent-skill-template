#!/usr/bin/env python
"""Scan a folder or file for client data. Standard library only. Prints ASCII only."""
import argparse
import os
import re
import shutil
import sys
import zipfile

MAX_BYTES = 5 * 1024 * 1024
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "dist"}
OFFICE = {".docx", ".pptx", ".xlsx"}
BINARY = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".pdf", ".zip", ".exe", ".dll",
          ".oml", ".oap", ".mp4", ".mov", ".woff", ".woff2", ".ttf", ".7z", ".gz", ".tar"}

PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("secret", re.compile(
        r"(?i)\b(api[_-]?key|secret|token|passw(?:or)?d|pwd|client[_-]?secret|connection[_-]?string)"
        r"\b[\"']?\s*[:=]\s*[\"']?(?!\[REMOVED-)([^\s\"',;]{8,})")),
    ("token", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("tenant", re.compile(
        r"(?i)\b[a-z0-9-]+\.(?:outsystems\.(?:app|dev)|outsystemsenterprise\.com|outsystemscloud\.com)\b")),
    ("ip-address", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")),
]


def out(text=""):
    sys.stdout.write(text.encode("ascii", "backslashreplace").decode("ascii") + "\n")


def load_names(path):
    if not path:
        return []
    with open(path, encoding="utf-8", errors="replace") as handle:
        return [line.strip() for line in handle if line.strip() and not line.startswith("#")]


def name_patterns(names):
    return [("client-name", re.compile(r"(?i)(?<!\w)" + re.escape(n) + r"(?!\w)")) for n in names]


def mask(kind, match):
    text = match.group(0)
    if kind == "secret":
        value = match.group(2)
        return text[: len(text) - len(value)] + value[:4] + "****"
    if kind in ("token", "private-key"):
        return text[:12] + "****"
    return text


def find_hits(line, patterns):
    hits = []
    for kind, pattern in patterns:
        for match in pattern.finditer(line):
            hits.append((kind, match))
    return hits


def clean_line(line, patterns):
    for kind, pattern in patterns:
        if kind == "secret":
            line = pattern.sub(lambda m: m.group(0)[: len(m.group(0)) - len(m.group(2))] + "[REMOVED-secret]", line)
        else:
            line = pattern.sub("[REMOVED-" + kind + "]", line)
    return line


def office_lines(path):
    with zipfile.ZipFile(path) as archive:
        for member in sorted(archive.namelist()):
            if member.endswith(".xml"):
                raw = archive.read(member).decode("utf-8", "replace")
                yield member, re.sub(r"<[^>]+>", " ", raw)


def walk(root):
    if os.path.isfile(root):
        yield root
        return
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            yield os.path.join(folder, name)


def scan(root, patterns):
    """Return (hits, skipped). A hit is (relative path, place, kind, excerpt)."""
    hits, skipped = [], []
    base = root if os.path.isdir(root) else os.path.dirname(root)
    for path in walk(root):
        rel = os.path.relpath(path, base).replace(os.sep, "/")
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext in OFFICE:
                for member, text in office_lines(path):
                    for kind, match in find_hits(text, patterns):
                        hits.append((rel, member, kind, mask(kind, match)))
                continue
            if ext in BINARY:
                skipped.append((rel, "file type not read"))
                continue
            if os.path.getsize(path) > MAX_BYTES:
                skipped.append((rel, "larger than 5 MB"))
                continue
            with open(path, "rb") as handle:
                data = handle.read()
            if b"\x00" in data[:4096]:
                skipped.append((rel, "binary file"))
                continue
            for number, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
                for kind, match in find_hits(line, patterns):
                    hits.append((rel, str(number), kind, mask(kind, match)))
        except (OSError, zipfile.BadZipFile) as error:
            skipped.append((rel, "could not read: " + error.__class__.__name__))
    return hits, skipped


def clean_copy(root, target, patterns):
    """Copy root to target with hits replaced in text files. Return the files not cleaned."""
    if os.path.exists(target):
        raise SystemExit("ERROR: " + target + " already exists. Choose a new folder.")
    not_cleaned = []
    base = root if os.path.isdir(root) else os.path.dirname(root)
    for path in walk(root):
        rel = os.path.relpath(path, base)
        dest = os.path.join(target, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        ext = os.path.splitext(path)[1].lower()
        with open(path, "rb") as handle:
            data = handle.read()
        if ext in OFFICE or ext in BINARY or len(data) > MAX_BYTES or b"\x00" in data[:4096]:
            shutil.copyfile(path, dest)
            not_cleaned.append(rel.replace(os.sep, "/"))
            continue
        text = data.decode("utf-8", "replace")
        cleaned = "".join(clean_line(line, patterns) for line in text.splitlines(keepends=True))
        with open(dest, "w", encoding="utf-8", newline="") as handle:
            handle.write(cleaned)
    return not_cleaned


def main(argv=None):
    parser = argparse.ArgumentParser(description="Scan a folder or file for client data.")
    parser.add_argument("path")
    parser.add_argument("--names", help="text file with one client name per line")
    parser.add_argument("--clean-to", help="write a cleaned copy to this new folder")
    args = parser.parse_args(argv)
    if not os.path.exists(args.path):
        raise SystemExit("ERROR: " + args.path + " does not exist.")
    names = load_names(args.names)
    patterns = name_patterns(names) + PATTERNS
    hits, skipped = scan(args.path, patterns)
    out("HITS: %d" % len(hits))
    for rel, place, kind, excerpt in hits:
        out("%s:%s  %s  %s" % (rel, place, kind, excerpt))
    out("SKIPPED: %d" % len(skipped))
    for rel, reason in skipped:
        out("%s  %s" % (rel, reason))
    if not names:
        out("NOTE: no names file was given, so client names were not searched.")
    if args.clean_to:
        not_cleaned = clean_copy(args.path, args.clean_to, patterns)
        out("CLEANED COPY: " + args.clean_to)
        out("NOT CLEANED (copied as is): %d" % len(not_cleaned))
        for rel in not_cleaned:
            out(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
