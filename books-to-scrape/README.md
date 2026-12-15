# Books to Scrape – a book finder for good-value reads, in pounds or euros

The second project of the individual assignment: collect book data from [books.toscrape.com](https://books.toscrape.com/), store it in a database, and present it through an interface.

I did not want just a catalogue of books, so I turned the interface into a small tool that **helps choose what to buy and read**. It shows prices in pounds or euros with today's exchange rate, ranks the books that give the most stars for the money, and can pick a good book at random.

![The Streamlit interface in euros, with a Surprise me pick and the best value column](screenshots/app.png)

*The interface in euros, with the price filter moved, a "Surprise me" pick and the "★ per 10 €" best value column.*

## Purpose

The project has four parts, one per file:

- **`scraper.py`** collects the data of all **1000 books** on the site, from its 50 categories: title, category, price, rating, availability, cover link and page link.
- **`database.py`** saves the books in a **SQLite database** (`books.db`) and reads them back.
- **`exchange.py`** gets today's pound → euro exchange rate from the [Frankfurter API](https://frankfurter.dev/) (European Central Bank data).
- **`app.py`** is a web page made with **Streamlit** to explore the books:
  - **prices in £ or €**, with a switch; the exchange rate and its date are shown on the page
  - search by title
  - filter by category, price and minimum rating
  - a sortable table with a link to each book's page
  - a **best value** score for every book: stars for every 10 £ (or 10 €) spent, e.g. 5 stars at £20 = 2.5
  - a **Best value** top 10 among the books found
  - a **🎲 Surprise me** button that picks a random book among the ones found, preferring 4–5 stars (an idea taken from the "Quote of the day" of my TVmaze project)
  - three summary numbers (books found, categories, average price)
  - a button to download the results as CSV
  - a chart of the 10 biggest categories in the whole database

## Data collection

| What | Where it comes from | How |
| --- | --- | --- |
| List of the 50 categories | Side menu of the home page `https://books.toscrape.com/` | CSS selector `div.side_categories ul li ul li a` |
| Books of each category | Category pages, e.g. `.../catalogue/category/books/travel_2/index.html` | Every book is an `<article class="product_pod">` block; the scraper follows the "next" button when a category has more than one page (20 books per page) |
| Title | `<h3><a title="...">` | Full title from the `title` attribute (the visible text is shortened) |
| Price | `<p class="price_color">` | `"£45.17"` → number `45.17` |
| Rating | The class of `<p class="star-rating Two">` | Word → number (`"Two"` → `2`) |
| Availability | `<p class="availability">` | Text, e.g. "In stock" |
| Category | `<h1>` of the category page | Text, e.g. "Travel" |
| Cover and page links | `<img src>` and `<a href>` | Relative links turned into full addresses with `urljoin` |

**Tools:** `requests` downloads each page and `BeautifulSoup` finds the data in the HTML.

**About the site:** books.toscrape.com is a demo website made for scraping practice. It says itself that *"Prices and ratings here were randomly assigned and have no real meaning"*. It has no `robots.txt` and needs no login or API key.

**Polite scraping:** the scraper waits 0.5 seconds before each page. One full run reads 81 pages (1 home page + 80 category pages, because the bigger categories have more than one page) and takes about a minute and a half.

**Errors:** if the site does not answer within 10 seconds, the scraper waits and tries again, up to 3 times (5 s, then 10 s). If a page still fails, it stops with an error and **does not save incomplete data**.

**Exchange rate:** the interface asks the [Frankfurter API](https://frankfurter.dev/) for the pound → euro rate (`GET https://api.frankfurter.dev/v1/latest?base=GBP&symbols=EUR`). It is free, needs no key and uses the reference rates of the European Central Bank, updated every working day. The answer is JSON, e.g. `{"base": "GBP", "date": "2026-12-15", "rates": {"EUR": 1.195}}`. If the API does not answer within 5 seconds, the app shows prices in pounds only, with a short message.

**Why not in the browser:** the TVmaze project worked in a web page because TVmaze allows other sites to read it (`Access-Control-Allow-Origin: *`, called CORS). books.toscrape.com does not send this header, so a browser blocks the request. The scraping therefore runs as a Python program on the computer.

## Data persistence

| What | Where | Why |
| --- | --- | --- |
| The 1000 books (one row per book) | Table `books` in the SQLite file `books.db`, created in the project folder | So the interface can search, filter and sort the books instantly, without downloading the site again each time |

Columns of the `books` table: `id`, `title`, `category`, `price` (number), `rating` (1–5), `availability`, `image_url`, `book_url` (unique), `scraped_at` (date and time of collection).

- **Why SQLite:** it is a real database that lives in a single file, built into Python. It needs no server, no user and no password, so there is no secret to protect.
- **No duplicates:** `book_url` is `UNIQUE`. If the scraper runs again, each book is **updated** (`INSERT ... ON CONFLICT ... DO UPDATE`), not added twice.
- **Safe queries:** values are always passed with `?` placeholders, never pasted into the SQL text. This prevents SQL injection; the search `x' OR 1=1 --` returns 0 books.
- **Not in the repository:** `books.db` is a generated file, so it is excluded in `.gitignore`. Anyone can recreate it in about a minute and a half with `python scraper.py` (see *Setup*).
- **Prices stay in pounds in the database.** Euros are calculated when the page shows them, and the best value score is calculated from the price shown. Nothing about them needs to be stored.
- **The exchange rate is not stored in the database:** a saved rate would get old. The app keeps it **in memory for one hour** (`st.cache_data`), so it does not ask the API at every click, and forgets it when the app stops.
- **CSV download:** the file is created only when the user clicks the button, and it is saved wherever the browser saves downloads. Its column names say the currency (`price_eur`, `stars_per_10_eur`).
- **Nothing else is stored:** no user data and no settings. The "Surprise me" pick is not saved either. Streamlit's anonymous usage statistics are turned off in `.streamlit/config.toml`.

## User interaction

1. **Collect the data** (first time, or to refresh it): `python scraper.py`. The terminal shows the progress (`[12/50] Mystery: 32 books`) and at the end `Saved in books.db: 1000 books in the database`.
2. **Open the interface:** `streamlit run app.py`. The browser opens at `http://localhost:8501`.
3. **Choose the currency** at the top of the left sidebar: **£ GBP** or **€ EUR**. All prices, the price slider, the average price and the best value score change.
4. **Filter** in the left sidebar:
   - type part of a title
   - choose a category (or "All")
   - move the price slider
   - move the minimum rating slider
5. **Read the results:**
   - the numbers at the top and the table update immediately
   - click a column header to sort, e.g. **★ per 10 £** to see the best value first
   - click **Open** to see the book on books.toscrape.com
6. **🎲 Surprise me:** click it to get a random book among the ones found (4–5 stars when possible). Click again for another one.
7. **Download** the filtered results with **Download these results (CSV)**.
8. Scroll down for the **Best value** top 10 among the books found, and for the chart of the 10 biggest categories (the chart always shows the whole database, not the filtered results).
9. If the database is empty, the page says to run `python scraper.py` first. If the exchange rate is not available, the page says so and works in pounds.

To stop the interface, press `Ctrl+C` in the terminal.

## Setup

**Requirements:**
- **Python 3.11 or newer**, because pandas 3 and Streamlit need it. Tested with Python 3.11.2 on macOS.
- An internet connection for the scraping and for the exchange rate.
- No API key, account or password.

**Dependencies** (in `requirements.txt`, with exact versions):

| Library | Version | Used for |
| --- | --- | --- |
| requests | 2.34.2 | Downloading the pages and the exchange rate |
| beautifulsoup4 | 4.15.0 | Finding the data in the HTML |
| streamlit | 1.68.0 | The web interface |
| pandas | 3.1.2 | Tables of data for the interface |

**Install and run** (in a terminal):

```bash
git clone https://github.com/cristianaciabattini/data-projects.git
cd data-projects/books-to-scrape

python3 -m venv .venv              # create a virtual environment for this project
source .venv/bin/activate          # activate it (Windows: .venv\Scripts\activate)
pip install -r requirements.txt    # install the libraries

python scraper.py                  # collect the books and create books.db (about 1.5 minutes)
streamlit run app.py               # open the interface in the browser
```

The virtual environment (`.venv/`) keeps the libraries inside this project, without changing the rest of the computer. Next time, only `source .venv/bin/activate` and `streamlit run app.py` are needed.

**Configuration (optional):**
- `PAUSE_SECONDS` in `scraper.py`: the pause between pages (default 0.5 s).
- `ATTEMPTS` in `scraper.py`: how many times to try a page that does not answer (default 3).
- `.streamlit/config.toml`: Streamlit settings. The app is reachable only from this computer (`address = "localhost"`) and usage statistics are turned off.

**Files:**

| File | Role |
| --- | --- |
| `scraper.py` | Collects the books from the site; run it to create or update the database |
| `database.py` | Creates the table, saves the books, runs the searches for the interface |
| `exchange.py` | Gets the pound → euro exchange rate from the Frankfurter API |
| `app.py` | Streamlit interface |
| `requirements.txt` | Libraries and versions |
| `.streamlit/config.toml` | Streamlit settings |
| `.gitignore` | Excludes `.venv/`, `__pycache__/`, `books.db` and `.streamlit/secrets.toml` |
| `screenshots/` | Screenshot used in this README |
| `LEARNING_LOG.md` | My notes during the project: what I learned, decisions, problems |
| `AUDIT.md` | Publication audit: what was checked, issues found, fixes, limitations |

## Learning

This was my first project in Python and my first database. Before choosing, I compared the options with their pros and cons: language, libraries, database and interface. I chose the simplest ones that still meet every requirement.

What I understood:

- **Scraping starts by looking at the HTML.** Before writing any code, we opened a page and looked at where each piece of data is. The rating, for example, is not a number but a word hidden in a class name (`star-rating Two`).
- **Data must be cleaned** before saving: `"£45.17"` becomes the number `45.17`, otherwise it cannot be sorted or filtered.
- **Not everything can run in the browser.** TVmaze allows web pages to read it, books.toscrape.com does not (CORS), so this project is a program on the computer.
- **A database is more than a file:** with SQL I can ask questions such as "books under £20 with 5 stars" or "how many books per category". The `UNIQUE` rule and the update instead of insert mean I can run the scraper again without creating duplicates.
- **The `?` placeholders** protect the database from SQL injection, like `esc()` protected the HTML in the TVmaze project.
- **A generated file does not belong in Git:** `books.db` is excluded, and the README explains how to recreate it. The same goes for the virtual environment.
- **Scraping and an API can work together:** the books come from scraping, the exchange rate from an API. The database keeps pounds, and the app converts them when it shows them.
- **Every language has its special characters.** In HTML it was `<` and `>` (`esc()` in the TVmaze project). In SQL `LIKE` it is `%` and `_`: searching `_` first returned all 1000 books, so the search now treats them as normal characters. In Markdown it is `#`, `*` or `$`: the title "#GIRLBOSS" would have become a big heading in the "Surprise me" box, so these symbols are escaped too.

**Making it mine:** the first version was a basic catalogue, probably like many others. I chose three additions that make it a tool to decide what to buy: prices in euros, a "best value" score and a "Surprise me" button, which recalls the "Quote of the day" of my TVmaze site. While testing, I learned that the best value ranking is the same in pounds and in euros, because changing currency multiplies every price by the same number; only the numbers change.

**A challenge:** while testing, the second run of the scraper stopped halfway with `Read timed out`: the site did not answer one page in time. The database was not damaged, because the books are saved only at the end, after all of them have been collected. To handle it, the scraper now tries a page up to 3 times, waiting longer each time, and stops with a clear error only if all attempts fail. To check that it works without waiting for the site to fail, we asked for a page from an address that never answers: it tried again twice and then stopped, as expected. After that, a full second run confirmed that the books are updated and not duplicated (still 1000 rows, same ids).

## Limitations and assistance

**Limitations**

- **The data is not real:** books.toscrape.com is a demo site and its prices and ratings were assigned at random.
- **Odd category names:** the site has categories called "Default" (152 books) and "Add a comment" (67 books). They are copied as they are.
- **Only the data on the category pages:** the description, UPC code and number of copies are on each book's own page. Reading those would need 1000 more requests and they are not used by the interface.
- **Availability:** all 1000 books are "In stock" on the site, so there is no availability filter.
- **Covers are not shown:** they are covers of real books, protected by copyright. Only their link is saved in the database.
- **Depends on the site being online:** `books.db` is not in the repository, so trying the project means running the scraper first. If books.toscrape.com is offline, the database cannot be created.
- **Fragile by nature:** if the site changes its HTML, the scraper must be updated.
- **Exchange rate:** it depends on the Frankfurter API; without it the app works in pounds only. The European Central Bank publishes one reference rate per working day, so it is not a live market price. Opening the app sends one request to Frankfurter (at most once an hour), which, like any website, sees the computer's IP address; nothing else is sent.
- **Best value is a simple formula:** stars ÷ price. It treats a 5-star book and a 1-star book as equally "good value" if the second costs five times less, and the ratings of this site are random anyway.
- **"Surprise me" is random:** the same book can come out twice in a row.
- **Updates are manual:** the data changes only when `python scraper.py` is run again.
- **Local only:** the interface runs on the user's computer (`localhost`), is not published online and cannot be opened from other devices on the same network.
- Tested only on macOS with Python 3.11 and Google Chrome.

**Assistance**

- **The code was written by Claude** (Anthropic). Claude proposed the options with their pros and cons. I made every choice (Python, SQLite, Streamlit, what the interface shows and what it leaves out), tested each step and approved every commit. Claude explained the code to me step by step, and I kept a learning log.
- Claude also helped write this README and the audit. I took the screenshot in my own browser; Claude removed its metadata and resized it.
- Data: [books.toscrape.com](https://books.toscrape.com/), a public demo site made for scraping practice; exchange rate from the [Frankfurter API](https://frankfurter.dev/) (European Central Bank reference rates).
- The three personal additions (euros, best value, Surprise me) were chosen by me from a list of ideas proposed by Claude.
- Libraries: requests, Beautiful Soup, SQLite (built into Python), pandas and Streamlit. No other external code or tutorials were used.
