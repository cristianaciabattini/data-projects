"""Collect book data from https://books.toscrape.com (a demo site made for scraping practice)."""

from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"

# The rating is written as a word in the HTML class: <p class="star-rating Two">
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def get_page(url):
    """Download a page and return it ready to be searched with BeautifulSoup."""
    response = requests.get(url, timeout=10)  # give up after 10 seconds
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
    """Read one page of a category and return the list of its books."""
    page = get_page(url)
    category = page.h1.get_text(strip=True)                               # e.g. "Travel"
    articles = page.find_all("article", class_="product_pod")
    return [parse_book(article, category, url) for article in articles]


# Quick test: run "python scraper.py" to print the books of the Travel category.
if __name__ == "__main__":
    books = parse_category_page(BASE_URL + "catalogue/category/books/travel_2/index.html")
    for book in books:
        print(f'{book["rating"]}★  £{book["price"]:6.2f}  {book["availability"]:9}  {book["title"]}')
    print(f"\n{len(books)} books found")
