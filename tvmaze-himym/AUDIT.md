# Audit – TVmaze API (How I Met Your Mother site)

Publication audit of the `tvmaze-himym` project before publishing it in the public repository. Sanitized summary: no secret values or private details are included.

## How the audit was run

- **Tool:** my coding assistant (Claude), with the audit prompt from the assignment, used word for word, run from the `tvmaze-himym` folder.
- **Rules followed:** during the audits the assistant did not modify files, run the project code, commit or push, and no secret values were printed (e-mail addresses were masked).
- **Evidence inspected:** `git status` (including ignored files), `git ls-files`, the Git history of the project and of the whole repository (removed photo, commit author e-mails), a keyword search for keys, tokens, passwords, e-mail addresses and local paths, the list of external hosts, screenshot metadata, and the README sections.
- **Runs:** run 1 and run 2 on 2026-12-12; run 2 after the fixes and after pushing them.

## What was checked

- Secrets, credentials, personal or sensitive data (code, README, learning log, screenshots, commit e-mails)
- Copyrighted material (the removed cast photo, images, quotes)
- Files that should be excluded (local configuration, caches, dependency folders, generated files)
- `.gitignore` rules
- Dependencies, setup instructions and configuration
- README sections: purpose, data collection, persistence, user interaction, setup, learning, limitations, screenshots

## Before the audit

The site was built before I used Git. Before the first commit I deleted a promotional photo of the cast (copyright, recognisable actors) and then replaced the faces in the game with the character images from the TVmaze `/cast` endpoint, loaded from TVmaze's server and credited on the page. Run 1 confirmed that the photo was never committed.

## Issues found and fixes

| Run | Issue | Type | Fix |
| --- | --- | --- | --- |
| 1 | The first 4 commits of the repository (made on github.com) had my personal e-mail address as author | Confirmed | History rewritten so these commits use my GitHub *noreply* address; force-pushed; GitHub e-mail privacy options enabled. Run 2: no personal address in the history, also checked on GitHub without logging in |
| 1 | The learning log contained a note about something outside the repository that I chose not to include | Confirmed | Line removed from the file and from the history |
| 1 | `AUDIT.md` missing | Confirmed | This file |
| 1 | Root `README.md` listed this project as "coming soon" | Confirmed | Root README now links to `tvmaze-himym/` |
| 1 | Google Fonts send the visitor's IP address to Google | Possible concern | Documented in the README *Limitations* |
| 1 | Images (poster, episodes, character faces) come from TVmaze, but their copyright belongs to their owners | Possible concern | Not stored in the repository; hotlinking is allowed by TVmaze; credited and documented in the README |
| 1 | 14 short quotes from the series in the code | Possible concern | Attributed to the character and documented in the README |
| 1 | TVmaze data is CC BY-SA (ShareAlike) | Possible concern | The site shows the data live and does not redistribute a copy; noted as not legally verified |

Found and fixed before the audit, while preparing the site: a leftover reference to the deleted photo in the page background, and one place where a player name was inserted into the page without escaping (`esc()`). Each fix has its own commit.

**After run 2:** I added a screenshot of the episode guide (`screenshots/episodes.png`), the main part of the project. Checked before committing: the TVmaze images are hidden (grey boxes), it shows only TVmaze data credited in the README, and it has no metadata.

## Confirmed safe by design

- **No API keys or secrets:** the TVmaze API needs no key or account.
- **No personal data stored by the site:** players, avatars and the game record stay only in the visitor's browser (`localStorage`); nothing is sent to a server.
- **Safe display of data:** texts from the API and names typed by users are escaped before being shown in the page.
- **Screenshots:** the home page, a quote and the episode guide, with no photos and no metadata. In the episode guide screenshot the TVmaze poster and episode pictures are replaced by grey boxes.
- **Excluded files:** the root `.gitignore` excludes macOS `.DS_Store` files. The project has no dependencies, caches, build output or local configuration, so nothing else needs excluding.

## Remaining limitations

- Old commits from before the history rewrite can still be opened on GitHub by someone who knows their exact hash, until GitHub cleans them up. Removal can be requested from GitHub Support.
- The 4 rewritten commits made on github.com lost GitHub's "Verified" signature.
- The legal status of the images and quotes was not verified; they are used for a non-commercial study project with credit.
- The project code was not executed during the audits; it was tested in Chrome on macOS only.
- Finding no issues does not prove the project is safe; the checks cover the risks listed above.
- Functional limitations of the site are listed in the README.
