import requests
from bs4 import BeautifulSoup
from datetime import datetime

# ── Constants ──────────────────────────────────────────────────
BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
SOURCE_NAME = "books.toscrape.com"
MAX_PAGES = 5  # Scrape up to 5 pages (50 books) for speed

# Rating words to numbers mapping (site uses words not stars)
RATING_MAP = {
    "One": "⭐ 1/5",
    "Two": "⭐⭐ 2/5",
    "Three": "⭐⭐⭐ 3/5",
    "Four": "⭐⭐⭐⭐ 4/5",
    "Five": "⭐⭐⭐⭐⭐ 5/5"
}


def get_page(page_number):
    """Fetch and parse one catalogue page. Returns list of book dicts."""
    url = BASE_URL.format(page_number)
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"[SCRAPER] Failed to fetch page {page_number}: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    books = []

    for article in soup.select("article.product_pod"):
        # ── Extract Title ──
        title_tag = article.select_one("h3 > a")
        title = title_tag["title"] if title_tag else "Unknown"

        # ── Extract Price (remove £ symbol, convert to float) ──
        price_tag = article.select_one("p.price_color")
        price_text = price_tag.text.strip() if price_tag else "£0.00"
        try:
            price = float(price_text.replace("£", "").replace("Â", "").strip())
        except ValueError:
            price = 0.0

        # ── Extract Rating ──
        rating_tag = article.select_one("p.star-rating")
        rating_word = rating_tag["class"][1] if rating_tag else "Unknown"
        rating = RATING_MAP.get(rating_word, rating_word)

        # ── Extract Availability ──
        avail_tag = article.select_one("p.availability")
        availability = avail_tag.text.strip() if avail_tag else "Unknown"

        books.append({
            "title": title,
            "price": price,
            "price_display": f"₹{price:.2f}",
            "rating": rating,
            "availability": availability,
            "source": SOURCE_NAME,
            "scraped_at": datetime.utcnow().isoformat()
        })

    return books


def search_books(query):
    """
    Search books by keyword across multiple catalogue pages.
    Returns all books whose title contains the query (case-insensitive).
    """
    query_lower = query.lower()
    matched_books = []

    print(f"[SCRAPER] Searching for '{query}' across {MAX_PAGES} pages...")

    for page_num in range(1, MAX_PAGES + 1):
        page_books = get_page(page_num)

        if not page_books:
            break  # No more pages

        for book in page_books:
            if query_lower in book["title"].lower():
                matched_books.append(book)

        print(f"[SCRAPER] Page {page_num} done. Matches so far: {len(matched_books)}")

    print(f"[SCRAPER] Total matches found: {len(matched_books)}")
    return matched_books
