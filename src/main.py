import threading
from flask import Flask, request, jsonify
from storage import SharedState
from crawler import WebCrawler
from search import SearchEngine

app = Flask(__name__)

# Initialize Core Components
state = SharedState()
crawler = WebCrawler(state, max_threads=5, delay=0.5)
search_engine = SearchEngine(state)

@app.route('/index', methods=['POST'])
def api_index():
    """Initiates a web crawl in a background thread."""
    data = request.get_json()
    origin = data.get('origin')
    k = data.get('k', 1)

    if not origin:
        return jsonify({"error": "Origin URL is required"}), 400

    # Start crawling as a non-blocking background task
    thread = threading.Thread(target=crawler.crawl, args=(origin, k))
    thread.daemon = True
    thread.start()

    return jsonify({
        "message": f"Indexing started for {origin} with depth {k}",
        "status": "active"
    })

@app.route('/search', methods=['GET'])
def api_search():
    """Handles concurrent search queries while indexing is active."""
    query = request.args.get('query', '')
    sort_by = request.args.get('sortBy', 'relevance')
    
    results = search_engine.search(query, sort_by=sort_by)
    
    return jsonify({
        "query": query,
        "count": len(results),
        "results": results # List of triples: (relevant_url, origin, depth)
    })

@app.route('/status', methods=['GET'])
def api_status():
    """Returns real-time system metrics for observability."""
    return jsonify(state.stats)

if __name__ == "__main__":
    print("--- Google In A Day Engine V2 (Multi-Agent Architecture) ---")
    print("[*] API Server: http://localhost:3600")
    print("[*] State: Local storage enabled (p.data)")
    
    # Run Flask server on Port 3600 as per requirements
    app.run(port=3600, debug=False, use_reloader=False)

    # python src/main.py