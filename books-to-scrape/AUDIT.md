# Audit – Books to Scrape

Publication audit of the `books-to-scrape` project before publishing it in the public repository. Sanitized summary: no secret values or private details are included.

## How the audit was run

- **Tool:** my coding assistant (Claude), with the audit prompt from the assignment, used word for word, run from the `books-to-scrape` folder.
- **Rules followed:** during the audits the assistant did not modify files, run the project code, commit or push, and no secret values were printed.
- **Evidence inspected:** `git status` (including ignored files), `git ls-files`, the Git history (generated files, commit author e-mails), a keyword search of the tracked files for keys, tokens, passwords, e-mail addresses, local paths and IP addresses, the Python imports compared with `requirements.txt`, `.gitignore`, the Streamlit configuration, screenshot metadata, and the README sections.
- **Runs:** run 1 and run 2 on 2026-12-12; run 2 after the fixes and after pushing them.

## What was checked

- Secrets, credentials, personal or sensitive data (code, README, learning log, screenshot, commit e-mails)
- Files that should be excluded (virtual environment, Python caches, the generated database, CSV downloads, Streamlit secrets)
- `.gitignore` rules
- Dependencies, setup instructions and configuration
- README sections: purpose, data collection, persistence, user interaction, setup, learning, limitations, screenshot

## Before the audit

- The setup instructions in the README were tested step by step in a fresh clone of the repository: install, scraping (1000 books saved) and interface all worked.
- Streamlit's anonymous usage statistics, which are on by default, were turned off in `.streamlit/config.toml`.

## Issues found and fixes

| Run | Issue | Type | Fix |
| --- | --- | --- | --- |
| 1 | `AUDIT.md` missing | Confirmed | This file |
| 1 | Root `README.md` listed this project as "coming soon" | Confirmed | Root README now links to `books-to-scrape/` |
| 1 | The Streamlit app accepted connections from other devices on the same network | Possible concern | `address = "localhost"` in `.streamlit/config.toml`; checked that the app now listens only on this computer |
| 1 | `.streamlit/secrets.toml` (Streamlit's standard secrets file) was not excluded | Possible concern | Added to `.gitignore` as a precaution; the project has no secrets |
| 1 | The project depends on books.toscrape.com being online, because `books.db` is not in the repository | Possible concern | Documented in the README *Limitations* |
| 1 | The scraper uses the default `requests` User-Agent | Possible concern, no action | The site is made for scraping practice and has no `robots.txt`; adding a contact would put personal data in public code |
| 2 | No new issues | — | All fixes verified |
| Final review | Search bug: `%` and `_` worked as SQL wildcards (searching `_` returned all books) | Confirmed | The search now escapes them; results checked against exact counts |
| Final review | Wrong page count in the README (75 instead of 81), learning log sentences that described Claude's checks as mine, ambiguous chart title | Confirmed (documentation) | Corrected |

**Check after the personal additions (2026-12-15):** I added prices in euros (new file `exchange.py`, Frankfurter API), a best value score and a "Surprise me" button. The audit prompt was run again on these changes:

| Finding | Type | Action |
| --- | --- | --- |
| No keys, secrets, personal data, new dependencies or files to exclude; the only new host is `api.frankfurter.dev` (HTTPS, no key) | Clean | — |
| The README screenshot does not show the new features | Confirmed (documentation) | New screenshot taken in my own browser; metadata removed |
| Opening the app sends a request to the Frankfurter API, which sees the computer's IP address (as with any website) | Possible concern | Documented in the README *Limitations*; at most one request per hour; nothing else is sent |
| Book titles shown in Markdown could be read as formatting (e.g. "#GIRLBOSS" as a heading) | Confirmed, found while building | Markdown symbols are escaped before display |

## Confirmed safe by design

- **No API keys or secrets:** the site needs no login or key, and SQLite needs no user or password.
- **No personal data collected:** the scraper saves only public book data from a demo site; the interface stores nothing about the user.
- **Safe queries:** all SQL values are passed with `?` placeholders (tested with an SQL injection string: 0 results).
- **Generated files excluded:** `.venv/`, `__pycache__/`, `*.db` and `.streamlit/secrets.toml` are in `.gitignore`; none of them was ever committed.
- **Pinned dependencies:** every third-party library is in `requirements.txt` with its exact version.
- **Screenshot:** only book data from the demo site, no covers and no metadata.

## Remaining limitations

- The project code was not executed during the audits; it was tested before and after them on macOS with Python 3.11 and Google Chrome only.
- The formal terms of use of books.toscrape.com were not found; the site presents itself as a sandbox for scraping practice.
- Finding no issues does not prove the project is safe; the checks cover the risks listed above.
- Functional limitations of the project are listed in the README.
