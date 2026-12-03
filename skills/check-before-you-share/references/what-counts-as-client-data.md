# What counts as client data

The scan reports these kinds. All data in the examples is made up.

| Kind | What it is | Why it matters |
| --- | --- | --- |
| `client-name` | A name from the names file the person gave | A client's name must not appear in shared skills, decks or samples |
| `email` | Any email address | It identifies a person. `example.com` addresses are safe, and are still listed so the person can decide |
| `secret` | A key, token, password or connection string assigned to a value | It gives access. Treat every hit as real until the owner says it is not |
| `private-key` | The first line of a private key block | It gives access |
| `token` | A long signed token (three parts separated by dots) | It may still be valid |
| `tenant` | An OutSystems environment address | It names a client's environment |
| `ip-address` | An IPv4 address | It can name a client's server. Version numbers with four parts also match; check each one |

## What the scan does not find

- A client name that is not in the names file.
- Text inside images, screenshots and PDFs.
- A person's name, a project code name or an internal system name.
- Anything inside a file larger than 5 MB, or a file type it does not read. These files are listed as skipped.

## What to do with a hit

1. Decide if it is real. A made-up value in a test file is fine if it is clearly made up.
2. Remove it or replace it with made-up data.
3. If a real key or password was shared before, tell its owner. Removing it from the file does not make it safe again.
