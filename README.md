# Google In A Day: Multi-Agent Search Engine

A distributed-ready web crawler and search engine built with a multi-agent AI workflow.

## Project Structure
- `src/main.py`: Orchestrator and REST API Server.
- `src/storage.py`: Thread-safe shared state and persistence.
- `src/crawler.py`: Multi-threaded recursive crawler.
- `src/search.py`: Relevance ranking and retrieval engine.
- `src/cli_client.py`: Interactive CLI interface.

## Installation & Setup
1. Ensure Python 3.x is installed.
2. Clone the repository and navigate to the root folder.
3. (Optional) Clear existing state: `rm data/storage/p.data`

## How to Run
### Step 1: Start the Engine
```bash
python src/main.py