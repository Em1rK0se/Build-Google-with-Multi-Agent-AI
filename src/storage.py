import json
import os
import threading

class SharedState:
    """
    Centralized thread-safe data repository for the crawler and search engine.
    Manages synchronization and persistent storage (p.data).
    """
    def __init__(self, storage_path="data/storage/p.data"):
        self.storage_path = storage_path
        self.lock = threading.Lock()
        
        # Core data structures
        self.visited_urls = set()
        self.word_index = {} # Format: {word: [[url, origin, depth, frequency], ...]}
        
        # System telemetry
        self.stats = {
            "processed_count": 0,
            "queue_depth": 0,
            "is_throttled": False
        }
        
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        self.load_state()

    def save_state(self):
        """Serializes current index and visited set to disk."""
        with self.lock:
            payload = {
                "visited_urls": list(self.visited_urls),
                "word_index": self.word_index
            }
            try:
                with open(self.storage_path, "w", encoding="utf-8") as f:
                    json.dump(payload, f)
            except IOError as e:
                print(f"[*] Persistence Error: {e}")

    def load_state(self):
        """Restores state from disk to support session resumption."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.visited_urls = set(data.get("visited_urls", []))
                    self.word_index = data.get("word_index", {})
                    self.stats["processed_count"] = len(self.visited_urls)
                    print(f"[*] Session resumed: {len(self.visited_urls)} URLs loaded.")
            except (json.JSONDecodeError, IOError):
                print("[*] Initialization: No valid state found. Starting fresh.")

    def update_metrics(self, **kwargs):
        """Updates system telemetry in a thread-safe manner."""
        with self.lock:
            for key, value in kwargs.items():
                if key in self.stats:
                    self.stats[key] = value