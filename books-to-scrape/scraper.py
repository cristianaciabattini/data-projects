"""Collect book data from https://books.toscrape.com (a demo site made for scraping practice)."""

import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
PAUSE_SECONDS = 0.5   # polite scraping: wait a little before each page
ATTEMPTS = 3          # if the site does not answer, try again up to 3 times

# The rating is written as a word in the HTML class: <p class="star-rating Two">
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def get_page(url):
    """Download a page and return it ready to be searched with BeautifulSoup."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            response = requests.get(url, timeout=10)  # give up after 10 seconds
            break                                     # it worked: leave the loop
        except (requests.Timeout, requests.ConnectionError):
            if attempt == ATTEMPTS:
                raise                                 # last attempt failed too: stop with the error
            wait = attempt * 5                        # wait 5 s, then 10 s
            print(f"  No answer from the site, trying again in {wait} seconds…")
            time.sleep(wait)
    response.raise_for_status()               # stop with an error if the page is missing (e.g. 404)
    response.encoding = "utf-8"               # so that "£" and accents are read correctly
    return BeautifulSoup(response.text, "html.parser")


def parse_book(article, category, page_url):
    """Take the HTML block of ONE book and return its data as a dictionary."""
    link = article.h3.a
    price_text = article.find("p", class_="price_color").get_text()       # e.g. "£45.17"
    rating_classes = article.find("p", class_="star-rating")["class"]     # e.g. ["star-rating", "Two"]
    availability = article.find("p", class_="availability").get_text(strip=True)

    return {
        "title": link["title"],
        "category": category,
        "price": float(price_text.replace("£", "")),                     # "£45.17" -> 45.17
        "rating": RATING_WORDS.get(rating_classes[1], 0),                 # "Two" -> 2
        "availability": availability,                                     # e.g. "In stock"
        "image_url": urljoin(page_url, article.img["src"]),               # relative link -> full address
        "book_url": urljoin(page_url, link["href"]),
    }


def parse_category_page(url):
    """Read one page of a category and return its books and the page itself
    (the page is needed to look for the "next" button)."""
    page = get_page(url)
    category = page.h1.get_text(strip=True)                               # e.g. "Travel"
    articles = page.find_all("article", class_="product_pod")
    return [parse_book(article, category, url) for article in articles], page


def get_categories():
    """Read the side menu of the home page and return the 50 categories as (name, url)."""
    page = get_page(BASE_URL)
    # The menu is a list inside a list: the outer item is "Books" (all books),
    # the inner items are the categories.
    links = page.select("div.side_categories ul li ul li a")
    return [(link.get_text(strip=True), urljoin(BASE_URL, link["href"])) for link in links]


def parse_category(url):
    """Read ALL the pages of a category, following the "next" button."""
    books = []
    while url:
        time.sleep(PAUSE_SECONDS)
        page_books, page = parse_category_page(url)
        books.extend(page_books)
        next_link = page.select_one("li.next a")                      # missing on the last page
        url = urljoin(url, next_link["href"]) if next_link else None
    return books


def scrape_all_books():
    """Collect every book of every category."""
    categories = get_categories()
    all_books = []
    for number, (name, url) in enumerate(categories, start=1):
        books = parse_category(url)
        all_books.extend(books)
        print(f"[{number}/{len(categories)}] {name}: {len(books)} books")
    return all_books


# Run "python scraper.py" to collect all the books and save them in books.db
if __name__ == "__main__":
    import database

    database.create_table()
    books = scrape_all_books()
    different_links = {book["book_url"] for book in books}
    print(f"\n{len(books)} books collected, {len(different_links)} different books")
    database.save_books(books)
    print(f"Saved in {database.DB_PATH.name}: {database.count_books()} books in the database")
