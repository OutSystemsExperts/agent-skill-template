---
name: check-before-you-share
description: Scans a folder or a file for client data before it is shared - client names, email addresses, keys and passwords, tenant addresses, IP addresses. Use when someone says "check this before I share it", "is there client data in here", "can I publish this skill" or "clean this folder". For a security review of code, use a security review skill instead.
---

# Check before you share

Find client data in a folder or file before the person shares it, and report every hit. Remove hits only when the person says yes.

## What you need

- Python 3.8 or later. No packages to install.
- The path of the folder or file to check.
- Optional: a text file with one client name per line. Without it, the scan cannot find client names.

## Steps

1. Ask which folder or file to check, if the person did not say.
2. Ask for the client names to look for. Write them to a text file outside the folder being checked, one per line. If the person gives none, say that names will not be found.
3. Run the scan script. It is in this skill's own `scripts` folder, not in the person's project:

   ```
   python <this skill's folder>/scripts/scan.py <path> --names <names file>
   ```

   Use whichever of `python`, `py -3` or `python3` runs on this machine. Leave out `--names` when there is no names file.
4. Report the result as the script printed it: the number of hits, then each hit with its file, line and kind. Do not add hits of your own to the count. If you notice something the script missed, say it separately.
5. Read `references/what-counts-as-client-data.md` when the person asks why something is a hit, or whether a hit matters.
6. If the person wants the hits removed, ask first:

   > May I write a cleaned copy to `<new folder>`? The original stays as it is.

   Only after a clear yes, run:

   ```
   python <this skill's folder>/scripts/scan.py <path> --names <names file> --clean-to <new folder>
   ```

   Then scan the cleaned copy again and report what is left.

## Rules

- Never change or delete the original files. A cleaned copy goes to a new folder.
- Never print a full key or password in your answer. The script masks them; keep them masked.
- Office files (`.docx`, `.pptx`, `.xlsx`) are scanned but not cleaned. Say so, and list them.
- Say what the scan cannot do: it finds patterns and the names it was given. It does not read images, PDFs or screenshots, and it does not replace a person reading the files.

## Done when

The person has the list of hits, knows which files were not scanned or not cleaned, and has decided what to do with each one.

## References

- `references/what-counts-as-client-data.md` - what each kind of hit means and when it matters.
- `examples/sample-folder/` - a made-up folder to try the skill on. `examples/expected-output.txt` shows the result.
