# Legen-dary – a How I Met Your Mother fan site with the TVmaze API

A single web page about the TV series *How I Met Your Mother*. It is the third project of the individual assignment: a solution that connects to and uses the [TVmaze API](https://www.tvmaze.com/api).

![Episode guide built from the TVmaze API](screenshots/episodes.png)

*Episode guide built from the TVmaze API. The show poster and the episode pictures are hidden in this screenshot (grey boxes) for copyright; on the site they are loaded from TVmaze.*

![Home page](screenshots/home.png)

![Quote of the day](screenshots/quote.png)

> The screenshots contain no photos. The episode guide and the game use images loaded from TVmaze, which I did not want to copy into this repository (see *Limitations*).

## Purpose

The site has a home page with a menu of seven parts:

- **Take me to the episodes**: an episode guide built live from the TVmaze API. It shows the show's poster, rating, years, network, genres and summary, the number of seasons and episodes, and one tab per season. Each episode card has its picture, air date, runtime, rating and plot (click to read it all).
- **Play a game**: *Legen-brick-dary*, a brick-breaker game where the ball is the face of a character (Barney, Robin, Ted, Lily or Marshall) or of your own avatar. Bricks fall faster level after level.
- **Quote of the day**: a random quote from the series. After you close it, it appears on the home page as "We have only one rule".
- **Legendary?**: you type a plan or a dilemma and "the umbrella" answers whether it is legendary. The answer depends on keywords in the text, and the same question always gets the same answer.
- **Which character are you?**: a 5-question personality quiz; the result shows the character's face.
- **Slap Bet**: you add at least two names, the site draws who slaps whom, then you rate the slap from 1 to 10 on four questions.
- **Leaderboard**: saved players ranked by game score, slap points or both. Players are created with an **avatar maker** (skin, hair, glasses, mustache, earrings), drawn with simple shapes.

I built it because I love the series and wanted to combine real data from an API with small games around it.

## Data collection

| Data | Source | How it is obtained |
| --- | --- | --- |
| Show information (name, poster, rating, years, network, genres, summary) | TVmaze API, `GET /singlesearch/shows?q=How I Met Your Mother` | `fetch` when the episode guide is opened; the answer also gives the show's `id` (171) |
| All episodes (season, number, title, date, runtime, rating, plot, picture) | TVmaze API, `GET /shows/{id}/episodes` | `fetch` with the `id` from the first request; episodes are grouped by season in JavaScript |
| Character faces for the game and the quiz | TVmaze API, `GET /shows/{id}/cast` → `character.image.medium` | `fetch` when the page loads; each character is matched by first name ("Barney" → "Barney Stinson") and the picture is loaded directly from TVmaze's image server |
| Quotes, quiz questions, "Legendary?" answers, slap questions | Written in the code (`QUOTES`, `QUIZ`, `TOPICS`, `SLAP_QUESTIONS`) | The 14 quotes are lines from the series; the quiz, the answers and the slap questions were written for this site |
| Names and avatars | Typed or chosen by the user | Input boxes and buttons on the page |

The TVmaze API is free, needs **no API key** and allows requests from a browser (CORS). Texts from the API are made safe before being shown: summaries arrive as HTML and are turned into plain text (`plain()`), and every value is escaped (`esc()`) before it is put into the page.

## Data persistence

| What | Where | Why |
| --- | --- | --- |
| Saved players (`himymPlayers`): name, avatar choices, best game score, slap points | `localStorage` of the browser | So the avatars and the leaderboard are still there the next time the page is opened |
| Game record (`himymRecord`) | `localStorage` of the browser | To show "You're a legend: N" and to recognise a new record |

`localStorage` is a small storage area that the browser keeps for each website. It stays **only in this browser on this computer**: nothing is sent to a server and nothing is in the repository. It can be cleared by deleting the site data in the browser settings.

Not stored: the TVmaze data is requested fresh every time (it is public and changes rarely, so there is no need to keep a copy). The quote of the day lives only in memory while the page is open, so a new visit gives a new quote. The code also deletes an old `himymQuote` value that an earlier version of the site saved.

## User interaction

1. Open the page (see *Setup*). The home page shows the title and the menu buttons.
2. **Take me to the episodes**: wait for "Loading from TVmaze…", then choose a season tab and click an episode card to read the full plot. Click **← Back** to return.
3. **Play a game**: choose a ball (a character or your avatar, or **+ Create your avatar**). Move the paddle with the mouse, your finger or the ← → keys; click, tap or press space to launch. A brick touching the red line costs a life; after 3 lives the game ends.
4. **Quote of the day**: read the quote, click **Another one** for a new one.
5. **Legendary?**: type an idea (up to 140 characters) and click **Ask**.
6. **Which character are you?**: answer the 5 questions; the result appears at the end.
7. **Slap Bet**: add names (or click a saved player), click **Draw the slap**, then **Rate this slap** and give a vote from 1 to 10 to 4 questions (sound, technique, reaction, legacy). If the slapper is a saved player, the points go to the leaderboard.
8. **Leaderboard**: choose *Overall*, *Game only* or *Slap only*; **+ New player** opens the avatar maker.

## Setup

**Requirements:** a modern browser (tested in Google Chrome on macOS) and an internet connection for the TVmaze data and the fonts. No dependencies to install, no build step, no API key, no configuration file.

**Run it:**

1. Download or clone this repository:
   `git clone https://github.com/cristianaciabattini/data-projects.git`
2. Open the `tvmaze-himym` folder and double-click `index.html` (or drag it into the browser).

Optional, if your browser blocks requests from a page opened as a file: start a small local web server from the folder and open the address it prints.

```
cd data-projects/tvmaze-himym
python3 -m http.server 8000
```

Then open `http://localhost:8000` in the browser.

**Configuration (optional, in the code):** `SHOW_NAME` near the top of the `<script>` is the show that is searched on TVmaze. The episode guide works with another show name, but the games, quotes and quiz are about *How I Met Your Mother*.

**Files:**

| File | Role |
| --- | --- |
| `index.html` | The whole site: CSS (look), HTML (one `<section>` per screen) and JavaScript (API requests, games, storage) |
| `screenshots/` | Screenshots used in this README |
| `LEARNING_LOG.md` | My notes during the project: what I learned, decisions, problems |
| `AUDIT.md` | Publication audit: what was checked, issues found, fixes, limitations |

## Learning

With this project I learned that I can build quite a big site without writing the code myself, as long as I know exactly what I want. I described each idea to Claude, tried the result in the browser and asked for changes until it worked the way I had in mind. The hardest part was explaining clearly what I wanted.

I also understood a few basic things about how the site works:

- **How the API is used:** the site first searches the show by name and gets its number (`id`), then uses that number to ask for the episodes or the cast. No key or account is needed.
- **Where the data is saved:** players and the game record stay only in my browser (`localStorage`). Nothing is sent anywhere and nothing ends up in the repository.
- **Why texts are "escaped":** a text written by a user, or coming from the API, could contain HTML code. Before it is shown in the page it is made harmless (`esc()`). While preparing the site for publication we found one place where a player name was not protected, and fixed it.

On the Git side, this site was made **before I started using Git**. I learned that a file can be inside the repository folder without being saved in any commit, so I added it with one honest commit that says it was built before version control. After that I made one small commit for each change.

The audit taught me that every commit records the author's e-mail address, and anyone can see it on GitHub. The first commits of this repository, made on the GitHub website, contained my personal e-mail. I replaced it in the history with the private *noreply* address that GitHub provides, sent the new history with a force push, and turned on GitHub's options that keep my e-mail private.

**A challenge:** the first version used a promotional photo of the cast as background and cut the characters' faces out of it. Before publishing I realised that this photo is protected by copyright and shows the real actors, so it should not go into a public repository. Something that is fine on my own computer is not automatically fine to publish. I deleted the photo and decided to use the character pictures that TVmaze provides through its `/cast` endpoint instead. They are loaded directly from TVmaze, which its terms allow, and they are not saved in the repository. I added a credit to TVmaze next to the faces.

## Limitations and assistance

**Limitations**

- **Images:** the poster, the episode pictures and the character faces are loaded from TVmaze's image server, as TVmaze allows. They are not stored in this repository. TVmaze licenses its *data* under CC BY-SA but does not claim copyright on the images, which belong to their owners; they are used only for this non-commercial study project, with credit to TVmaze.
- **Quotes:** the 14 quotes are short lines from the series, written in the code with the character's name; the rights belong to the series' authors.
- Without an internet connection the episode guide shows an error, the faces become yellow balls with the initial, and the fonts fall back to the browser's default fonts. The games still work.
- **Google Fonts:** the two fonts are loaded from Google's servers, so opening the page sends the visitor's IP address to Google (as with any website that uses Google Fonts). Downloading the fonts into the project folder would avoid this; I kept it simple and chose to document it.
- Players and the record are saved only in this browser: another browser or computer starts empty, and clearing the site data deletes them.
- "Legendary?" is not intelligent: it looks for keywords in a fixed list.
- The face crop uses the same proportions for every picture: if TVmaze changes an image, the crop may be off-centre.
- The site is a single, long `index.html` file (about 2,100 lines), which is simple to open but harder to read. Splitting it into separate CSS and JavaScript files would be a possible improvement.
- Tested only in Google Chrome on macOS.

**Assistance**

- **The code was written by Claude** (Anthropic). All the ideas are mine: the site, the episode guide and every game. I described each idea, Claude implemented it, and I tested it in the browser and asked for changes when a detail did not work the way I wanted.
- To prepare the site for publication I also used Claude: it explained the code to me, checked TVmaze's terms, proposed the changes (cast images instead of the photo, removed background reference, escaping of the player name), suggested commit messages, made the screenshots and helped write this README and the audit. I decided what to change and approved each commit.
- Data: [TVmaze API](https://www.tvmaze.com/api) (CC BY-SA), credited on the page with a link.
- Fonts: [Google Fonts](https://fonts.google.com/) (Playfair Display and Montserrat), loaded from Google's servers.
- No other libraries, frameworks or external code. The umbrella and horn drawings are simple SVG shapes written in the code; the hand in Slap Bet is a standard emoji.
