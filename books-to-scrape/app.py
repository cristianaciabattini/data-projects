"""Interface: browse the books saved in books.db. Start it with "streamlit run app.py"."""

import streamlit as st

import database

st.set_page_config(page_title="Books to Scrape", page_icon="📚", layout="wide")
st.title("📚 Books to Scrape")
st.caption("Data from books.toscrape.com, a demo site made for scraping practice: "
           "prices and ratings are not real.")

# No data yet? Explain what to do and stop here.
if database.count_books() == 0:
    st.warning("The database is empty. Run `python scraper.py` first, then reload this page.")
    st.stop()

# ---------- Filters (left sidebar) ----------
st.sidebar.header("Filters")
title = st.sidebar.text_input("Search in the title")
category = st.sidebar.selectbox("Category", ["All"] + database.get_categories())
lowest, highest = database.get_price_range()
min_price, max_price = st.sidebar.slider(
    "Price (£)", min_value=float(lowest), max_value=float(highest), value=(float(lowest), float(highest))
)
min_rating = st.sidebar.slider("Minimum rating (stars)", min_value=1, max_value=5, value=1)

books = database.search_books(
    title=title,
    category=None if category == "All" else category,
    min_price=min_price,
    max_price=max_price,
    min_rating=min_rating,
)

# ---------- Numbers ----------
col1, col2, col3 = st.columns(3)
col1.metric("Books found", len(books))
col2.metric("Categories", books["category"].nunique())
col3.metric("Average price", f"£{books['price'].mean():.2f}" if len(books) else "–")

# ---------- Table ----------
st.dataframe(
    books,
    hide_index=True,
    width="stretch",
    column_config={
        "title": st.column_config.TextColumn("Title", width="large"),
        "category": "Category",
        "price": st.column_config.NumberColumn("Price", format="£%.2f"),
        "rating": st.column_config.NumberColumn("Rating", format="%d ★"),
        "book_url": st.column_config.LinkColumn("Page", display_text="Open"),
    },
)

# ---------- Download the results ----------
st.download_button(
    "⬇️ Download these results (CSV)",
    data=books.to_csv(index=False).encode("utf-8"),
    file_name="books.csv",
    mime="text/csv",
)

# ---------- Chart ----------
st.subheader("The 10 biggest categories (whole database)")
st.bar_chart(database.count_by_category(), x="category", y="books",
             horizontal=True, sort="-books")   # "-books" = biggest first
