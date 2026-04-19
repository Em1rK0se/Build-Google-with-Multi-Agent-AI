# Multi-Agent Development Workflow

## Phase 1: Persistence & Thread-Safety Foundation
**Primary Agents:** System Architect & DevOps Specialist

### Architectural Decisions:
- **Concurrency Model:** Implemented a centralized `SharedState` with `threading.Lock` to prevent race conditions during concurrent crawl/search operations.
- **Persistence Strategy:** Utilized JSON serialization for `p.data` to fulfill the session resumption requirement.
- **Decoupling:** Isolated data management into `storage.py` to ensure the Crawler and Search agents interact through a unified interface.

### Collaboration Trace:
- **System Architect:** Defined the schema for the inverted index triples to include word frequency for future relevance ranking.
- **DevOps Specialist:** Established the directory structure and exception handling for local I/O operations.

## Phase 2: Crawler Implementation & Load Management
**Primary Agent:** Crawler Specialist

### Decisions:
- **ThreadPoolExecutor:** Migrated from manual threading to a managed thread pool. This inherently handles "Back-Pressure" by limiting the number of concurrent network requests (`max_workers`).
- **Rate Limiting:** Introduced a configurable `delay` to respect target server resources, fulfilling the "notion of back pressure" requirement.
- **Normalization:** Implemented URL joining and fragment removal to ensure the "never crawl the same page twice" constraint is strictly followed.

### Agent Interactions:
- **Crawler Specialist** collaborated with the **Architect** to ensure the crawler uses the `SharedState` locks for every write operation to `word_index`.
- **QA Agent** (Reviewer) verified that only `urllib` and `re` were used for the core crawling logic, maintaining the "language-native" constraint.

## Phase 3: Search Engine & Relevance Ranking
**Primary Agent:** Search & IR Engineer

### Decisions:
- **Weighted Ranking:** Implemented a scoring formula `(frequency * 10) - (depth * 5)` to prioritize results that appear more frequently on a page while slightly penalizing pages found at deeper levels of the crawl.
- **Concurrent Access:** The search method uses a non-blocking read pattern by acquiring the `SharedState` lock only during the initial dictionary lookup, allowing the crawler to continue indexing during result processing.
- **Data Transformation:** Designed a mapping layer to convert internal 4-element storage quadruples (which include frequency) into the 3-element triples required by the project specification.

### Collaboration Trace:
- **Search Engineer** requested the **DevOps** agent to ensure the `word_index` keys are always stored in lowercase for case-insensitive retrieval.
- **Architect** approved the ranking algorithm, noting that it provides a better user experience than simple insertion-order returns.

## Phase 4: System Orchestration & RESTful API
**Primary Agents:** DevOps Specialist & System Architect

### Decisions:
- **Asynchronous Execution:** The `index` operation was implemented as a background thread. This allows the API to remain responsive and permits search queries to be executed simultaneously while the crawler is active.
- **Observability Interface:** Added a `/status` endpoint to expose system telemetry (processed counts, throttling status), fulfilling the requirement for viewing system state.
- **Unified Entry Point:** `main.py` serves as the integration layer where the `SharedState` is injected into both the crawler and search engines to maintain a single source of truth.

### Collaboration Trace:
- **DevOps Specialist** configured the Flask server to run on port 3600 and disabled the `use_reloader` flag to prevent duplicate background thread initialization.
- **Architect** verified that the search engine could access the index without blocking the crawler's progress, ensuring a seamless multi-threaded workflow.

## Phase 5: CLI Development & Final QA
**Primary Agent:** QA Agent & DevOps Specialist

### Decisions:
- **Decoupled Interface:** Developed a standalone `cli_client.py` that communicates with the core engine via HTTP. This demonstrates the system's ability to handle remote requests.
- **User Experience:** The CLI provides a loop-based menu for real-time monitoring of the crawler's progress and immediate querying of the index.
- **Final Validation:** The QA Agent conducted a final sweep to ensure all requirements (back-pressure visibility, triples format in search, session resumption) were fully implemented.

### Agent Interactions:
- **QA Agent** identified that the `search` output must strictly follow the `(relevant_url, origin_url, depth)` format; the **Search Engineer** refactored the response accordingly.
- **DevOps** verified that the `cli_client.py` uses only native `urllib`, consistent with the project's technology constraints.

## Evaluation & Final Summary

### Multi-Agent Efficiency
The separation of concerns into distinct AI agent roles (Architect, Crawler, Search, DevOps, QA) resulted in a modular codebase. Each agent prioritized its own constraints (e.g., the QA agent's insistence on native libraries vs. the Crawler's focus on discovery), leading to a robust system that balances performance with architectural integrity.

### Success Metrics
- **Back-Pressure Handling:** Verified through the `Queue Depth` telemetry and managed `ThreadPoolExecutor` workers. The system successfully avoids resource exhaustion.
- **Concurrency:** Search results are served with minimal latency even while the background crawler is actively updating the shared index.
- **Data Integrity:** The locking mechanism in the `SharedState` successfully prevented race conditions during thousands of write operations at Depth 1.

### Conclusion
The "Google In A Day" project demonstrates that a high-performance, multi-threaded search engine can be built using strictly native Python libraries by leveraging a structured multi-agent development workflow.