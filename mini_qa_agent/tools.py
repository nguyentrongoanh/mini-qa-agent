"""
API client tools for external data retrieval.
Currently supports Wikipedia API.
"""
import httpx
from typing import Optional, List, Dict, Any


class WikipediaClient:
    """
    Simple client for Wikipedia API to retrieve article summaries.
    """

    BASE_URL = "https://en.wikipedia.org/w/api.php"

    def __init__(self, timeout: float = 10.0):
        """
        Initialize Wikipedia client.

        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout

    def search(self, query: str, limit: int = 5) -> List[str]:
        """
        Search Wikipedia for articles matching the query.

        Args:
            query: Search query
            limit: Maximum number of results

        Returns:
            List of article titles
        """
        params = {
            "action": "opensearch",
            "search": query,
            "limit": limit,
            "namespace": 0,
            "format": "json"
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.get(self.BASE_URL, params=params)
                response.raise_for_status()
                data = response.json()
                # OpenSearch format: [query, [titles], [descriptions], [urls]]
                return data[1] if len(data) > 1 else []
        except Exception as e:
            print(f"Wikipedia search error: {e}")
            return []

    def get_summary(self, title: str, sentences: int = 3) -> Optional[str]:
        """
        Get a summary of a Wikipedia article.

        Args:
            title: Article title
            sentences: Number of sentences in summary

        Returns:
            Article summary or None if not found
        """
        params = {
            "action": "query",
            "prop": "extracts",
            "exintro": True,
            "explaintext": True,
            "exsentences": sentences,
            "titles": title,
            "format": "json"
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.get(self.BASE_URL, params=params)
                response.raise_for_status()
                data = response.json()

                pages = data.get("query", {}).get("pages", {})
                if not pages:
                    return None

                # Get the first (and should be only) page
                page = next(iter(pages.values()))

                # Check if page exists
                if "missing" in page:
                    return None

                return page.get("extract")
        except Exception as e:
            print(f"Wikipedia summary error: {e}")
            return None

    def search_and_summarize(
        self,
        query: str,
        max_results: int = 3,
        sentences_per_result: int = 3
    ) -> List[Dict[str, str]]:
        """
        Search Wikipedia and get summaries for top results.

        Args:
            query: Search query
            max_results: Maximum number of results to summarize
            sentences_per_result: Number of sentences per summary

        Returns:
            List of dicts with 'title' and 'summary' keys
        """
        titles = self.search(query, limit=max_results)
        results = []

        for title in titles[:max_results]:
            summary = self.get_summary(title, sentences=sentences_per_result)
            if summary:
                results.append({
                    "title": title,
                    "summary": summary
                })

        return results


def retrieve_wikipedia(query: str, max_results: int = 3) -> str:
    """
    Convenience function to retrieve Wikipedia information as formatted text.

    Args:
        query: Search query
        max_results: Maximum number of articles to retrieve

    Returns:
        Formatted string with Wikipedia information
    """
    client = WikipediaClient()
    results = client.search_and_summarize(query, max_results=max_results)

    if not results:
        return f"No Wikipedia results found for: {query}"

    formatted = f"Wikipedia results for '{query}':\n\n"
    for i, result in enumerate(results, 1):
        formatted += f"{i}. {result['title']}\n"
        formatted += f"{result['summary']}\n\n"

    return formatted.strip()
