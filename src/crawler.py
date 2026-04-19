import urllib.request
import urllib.parse
import re
import time
import collections
import ssl
from concurrent.futures import ThreadPoolExecutor

try:
    ssl._create_default_https_context = ssl._create_unverified_context
except AttributeError:
    pass

class WebCrawler:
    """
    Çoklu ajan iş akışıyla tasarlanmış, back-pressure destekli 
    ve derinlik öncelikli web tarayıcı motoru.
    """
    def __init__(self, shared_state, max_threads=3, delay=1.0):
        self.state = shared_state
        self.max_threads = max_threads
        self.delay = delay
        self.user_agent = 'Mozilla/5.0 (Compatible; ITUCrawler/2.0; MultiAgentWorkflow)'

    def crawl(self, origin, k):
        """Tarama sürecini thread pool kullanarak başlatır."""
        print(f"[*] Crawl started: {origin} (Max Depth: {k})")
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            self._enqueue_task(executor, origin, origin, 0, k)

    def _enqueue_task(self, executor, url, origin, depth, max_depth):
        """Görevleri kuyruğa ekler ve mükerrer taramayı önler."""
        if depth > max_depth:
            return

        with self.state.lock:
            if url in self.state.visited_urls:
                return
            self.state.visited_urls.add(url)
            self.state.stats["processed_count"] = len(self.state.visited_urls)

        executor.submit(self._process_page, executor, url, origin, depth, max_depth)

    def _process_page(self, executor, url, origin, depth, max_depth):
        """Tek bir sayfayı indirir, indeksler ve içindeki linkleri keşfeder."""
        try:
            # Back-pressure
            print(f"[*] Fetching: {url} (Depth: {depth})")
            time.sleep(self.delay)
            
            req = urllib.request.Request(url, headers={'User-Agent': self.user_agent})
            with urllib.request.urlopen(req, timeout=10) as response:
                content_type = response.info().get_content_type()
                if "text/html" not in content_type:
                    return
                html = response.read().decode('utf-8', errors='ignore')

            words = re.findall(r'\w+', html.lower())
            counts = collections.Counter(words)

            with self.state.lock:
                for word, count in counts.items():
                    if word not in self.state.word_index:
                        self.state.word_index[word] = []
                    # Format: [url, origin, depth, frequency]
                    self.state.word_index[word].append([url, origin, depth, count])
            
            self.state.save_state()
            print(f"[+] Indexed: {url} ({len(words)} words found)")

            # (Link Discovery)
            if depth < max_depth:
                links = re.findall(r'href=["\'](.*?)["\']', html)
                valid_links = []
                
                for link in links:
                    full_url = urllib.parse.urljoin(url, link).split('#')[0].rstrip('/')
                    if full_url.startswith("http"):
                        valid_links.append(full_url)
                
                # CLI
                self.state.update_metrics(queue_depth=len(valid_links))

                for next_url in valid_links:
                    self._enqueue_task(executor, next_url, origin, depth + 1, max_depth)

        except Exception as e:
            pass