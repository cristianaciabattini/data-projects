"""Interface: browse the books saved in books.db. Start it with "streamlit run app.py"."""

import re

import streamlit as st

import database
import exchange


def plain_markdown(text):
    """Put a \\ before Markdown symbols, so a title like "#GIRLBOSS" is shown as text, not as a heading."""
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|>~<$:])", r"\\\1", str(text))

st.set_page_config(page_title="Books to Scrape", page_icon="📚", layout="wide")
st.title("📚 Books to Scrape")
st.caption("Data from books.toscrape.com, a demo site made for scraping practice: "
           "prices and ratings are not real.")

# No data yet? Explain what to do and stop here.
if database.count_books() == 0:
    st.warning("The database is empty. Run `python scraper.py` first, then reload this page.")
    st.stop()


# ---------- Exchange rate (asked once, then remembered for 1 hour) ----------
@st.cache_data(ttl=3600)
def load_rate():
    return exchange.get_gbp_to_eur()


rate_info = load_rate()

# ---------- Filters (left sidebar) ----------
st.sidebar.header("Filters")
if rate_info:
    currency = st.sidebar.radio("Currency", ["£ GBP", "€ EUR"], horizontal=True)
else:
    currency = "£ GBP"
    st.sidebar.info("Exchange rate not available right now: prices are shown in pounds only.")

# rate = how many units of the chosen currency one pound is worth (1 for pounds)
if currency == "€ EUR":
    rate, symbol = rate_info[0], "€"
else:
    rate, symbol = 1.0, "£"

title = st.sidebar.text_input("Search in the title")
category = st.sidebar.selectbox("Category", ["All"] + database.get_categories())
lowest, highest = database.get_price_range()
# The slider works in the chosen currency; the database stores pounds, so we convert back.
low_shown, high_shown = round(lowest * rate, 2), round(highest * rate, 2)
min_shown, max_shown = st.sidebar.slider(
    f"Price ({symbol})", min_value=low_shown, max_value=high_shown, value=(low_shown, high_shown)
)
min_rating = st.sidebar.slider("Minimum rating (stars)", min_value=1, max_value=5, value=1)

books = database.search_books(
    title=title,
    category=None if category == "All" else category,
    min_price=min_shown / rate - 0.005,      # small margin so rounding never hides the cheapest
    max_price=max_shown / rate + 0.005,      # or the most expensive book
    min_rating=min_rating,
)
books["price"] = (books["price"] * rate).round(2)   # prices in the chosen currency

# Best value: how many stars you get for every 10 £ (or 10 €) you spend.
# e.g. 5 stars at 20 £ -> 5 * 10 / 20 = 2.5 stars per 10 £
books["value"] = (books["rating"] * 10 / books["price"]).round(2)
books = books[["title", "category", "price", "rating", "value", "book_url"]]   # column order

if rate_info:
    st.caption(f"Exchange rate: 1 £ = {rate_info[0]} € (European Central Bank, {rate_info[1]}, "
               f"via the Frankfurter API).")

# ---------- Numbers ----------
col1, col2, col3 = st.columns(3)
col1.metric("Books found", len(books))
col2.metric("Categories", books["category"].nunique())
col3.metric("Average price", f"{symbol}{books['price'].mean():.2f}" if len(books) else "–")

# ---------- Surprise me: a random book among the ones found ----------
if st.button("🎲 Surprise me"):
    good = books[books["rating"] >= 4]              # prefer books with 4 or 5 stars
    pool = good if len(good) else books             # if there are none, use all the books found
    if len(pool) == 0:
        st.info("No books match the filters: change them and try again.")
    else:
        pick = pool.sample(1).iloc[0]               # one random row
        stars = "★" * int(pick["rating"]) + "☆" * (5 - int(pick["rating"]))
        with st.container(border=True):
            st.markdown(f"#### 🎲 {plain_markdown(pick['title'])}")
            st.markdown(f"{plain_markdown(pick['category'])} · **{symbol}{pick['price']:.2f}** · {stars} · "
                        f"{pick['value']:.2f} ★ per 10 {symbol}")
            st.link_button("Open the book page", pick["book_url"])

# ---------- Table ----------
# How each column is shown (used by the main table and by the Best value table)
columns = {
    "title": st.column_config.TextColumn("Title", width="large"),
    "category": "Category",
    "price": st.column_config.NumberColumn(f"Price ({symbol})", format=f"{symbol}%.2f"),
    "rating": st.column_config.NumberColumn("Rating", format="%d ★"),
    "value": st.column_config.NumberColumn(f"★ per 10 {symbol}", format="%.2f",
                                           help=f"Stars for every 10 {symbol} spent: higher = better value"),
    "book_url": st.column_config.LinkColumn("Page", display_text="Open"),
}
st.dataframe(books, hide_index=True, width="stretch", column_config=columns)

# ---------- Download the results ----------
code = "eur" if symbol == "€" else "gbp"
st.download_button(
    "⬇️ Download these results (CSV)",
    # the column names say the currency, e.g. "price_eur" and "stars_per_10_eur"
    data=books.rename(columns={"price": f"price_{code}", "value": f"stars_per_10_{code}"})
              .to_csv(index=False).encode("utf-8"),
    file_name="books.csv",
    mime="text/csv",
)

# ---------- Best value ----------
st.subheader("💰 Best value")
st.caption(f"The 10 books that give the most stars for every 10 {symbol}, among the books found above. "
           "The ranking is the same in pounds and euros; only the numbers change.")
best = books.sort_values(["value", "price"], ascending=[False, True]).head(10)   # ties: cheaper first
st.dataframe(best, hide_index=True, width="stretch", column_config=columns)

# ---------- Chart ----------
st.subheader("The 10 biggest categories (whole database)")
st.bar_chart(database.count_by_category(), x="category", y="books",
             horizontal=True, sort="-books")   # "-books" = biggest first
