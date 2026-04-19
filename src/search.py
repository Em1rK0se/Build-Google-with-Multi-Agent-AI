class SearchEngine:
    """
    Handles retrieval and ranking of indexed URLs based on query relevance.
    Designed to work concurrently with the indexing process.
    """
    def __init__(self, shared_state):
        self.state = shared_state

    def search(self, query, sort_by='relevance'):
        """
        Retrieves relevant URLs for a given query string.
        Returns a list of triples: (relevant_url, origin_url, depth).
        """
        query = query.lower().strip()
        
        with self.state.lock:
            # Retrieve data from the inverted index
            results = self.state.word_index.get(query, [])
            
        if not results:
            return []

        # Internal format: [url, origin, depth, count]
        if sort_by == 'relevance':
            # Ranking Algorithm: Prioritize higher frequency and lower depth
            # Score = (frequency * 10) - (depth * 5)
            results.sort(key=lambda x: (x[3] * 10) - (x[2] * 50), reverse=True)

        # Map internal quadruples back to the required output triples
        return [(r[0], r[1], r[2]) for r in results]