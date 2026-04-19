# Product Requirements Document (PRD): Google In A Day V2

## 1. Executive Summary
The goal of this project is to build a high-performance, asynchronous web crawler and search engine using a multi-agent AI development workflow. The system is designed to handle concurrent indexing and retrieval while maintaining strict adherence to network "back-pressure" principles.

## 2. Technical Constraints
- **Language:** Python 3.x
- **Libraries:** Strictly native (urllib, re, json, threading, concurrent.futures). No external frameworks like Scrapy or BeautifulSoup.
- **Port:** API must serve on port 3600.

## 3. Core Features
- **Recursive Indexing:** Ability to crawl to depth `k` starting from an origin URL.
- **Concurrent Search:** Users can query the index while the crawler is actively running.
- **Persistence:** Inverted index and crawler state are saved to `p.data` for session resumption.
- **Telemetry:** Real-time observability of system status (processed count, queue depth, throttling).

## 4. Back-Pressure Mechanism
To protect both the host system and target servers, the engine implements:
1. **Thread Capping:** Max 5 concurrent workers via `ThreadPoolExecutor`.
2. **Artificial Latency:** 1.0s delay per request to simulate polite crawling.
3. **Queue Visibility:** Monitoring of pending tasks via the `/status` endpoint.

## 5. Ranking Algorithm
Results are ranked using a weighted lexical relevance score:
$Score = (TermFrequency * 10) - (CrawlDepth * 5)$
This ensures that primary sources (lower depth) are prioritized over deep-linked content.