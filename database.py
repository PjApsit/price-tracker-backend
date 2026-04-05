from supabase import create_client, Client
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# ── Connect to Supabase ────────────────────────────────────────
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

TABLE = "price_history"


def save_records(results: list):
    """
    Save a list of scraped book results into Supabase.
    Each result = one row in price_history table.
    """
    if not results:
        return

    rows = []
    for book in results:
        rows.append({
            "product_name": book["title"],
            "price":        book["price"],
            "source":       book["source"],
            "rating":       book["rating"],
            "availability": book.get("availability", ""),
            "searched_at":  book["scraped_at"]
        })

    try:
        response = supabase.table(TABLE).insert(rows).execute()
        print(f"[DB] Saved {len(rows)} records to Supabase.")
        return response
    except Exception as e:
        print(f"[DB] Error saving records: {e}")


def get_history(product_name: str):
    """
    Return all stored price records for a given product name (partial match).
    Used for price history chart on the frontend.
    """
    try:
        from datetime import datetime, timedelta
        cutoff = (datetime.utcnow() - timedelta(days=7)).isoformat()

        response = (
            supabase.table(TABLE)
            .select("product_name, price, source, rating, searched_at")
            .ilike("product_name", f"%{product_name}%")
            .gte("searched_at", cutoff)        # ← only records newer than cutoff
            .order("searched_at", desc=False)
            .limit(100)
            .execute()
        )
        return response.data
    except Exception as e:
        print(f"[DB] Error fetching history: {e}")
        return []


def get_recent_searches():
    """
    Return the 20 most recently saved records (any product).
    Shown on the homepage as 'Recent Activity'.
    """
    try:
        response = (
            supabase.table(TABLE)
            .select("product_name, price, source, searched_at")
            .order("searched_at", desc=True)
            .limit(20)
            .execute()
        )
        return response.data
    except Exception as e:
        print(f"[DB] Error fetching recent searches: {e}")
        return []
