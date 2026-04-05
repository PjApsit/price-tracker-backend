from flask import Flask, request, jsonify
from flask_cors import CORS
from scraper import search_books
from database import save_records, get_history, get_recent_searches
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # Allow frontend (Netlify) to call this API


# ── Health check ──────────────────────────────────────────────
@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "Cloud Price Tracker API is running ☁️"})


# ── Search + Scrape endpoint ───────────────────────────────────
# GET /api/search?q=harry+potter
@app.route("/api/search", methods=["GET"])
def search():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Please provide a search query using ?q="}), 400

    print(f"[SEARCH] Query: {query}")

    # Step 1: Scrape prices from books.toscrape.com
    results = search_books(query)

    if not results:
        return jsonify({"error": "No books found for that query.", "results": []}), 200

    # Step 2: Save each result to Supabase cloud database
    save_records(results)

    return jsonify({
        "query": query,
        "total": len(results),
        "results": results
    })


# ── Price History endpoint ─────────────────────────────────────
# GET /api/history?q=harry+potter
@app.route("/api/history", methods=["GET"])
def history():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Please provide a product name using ?q="}), 400

    records = get_history(query)

    return jsonify({
        "query": query,
        "history": records
    })


# ── Recent searches endpoint ───────────────────────────────────
# GET /api/recent
@app.route("/api/recent", methods=["GET"])
def recent():
    records = get_recent_searches()
    return jsonify({"recent": records})


# ── Run server ─────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
