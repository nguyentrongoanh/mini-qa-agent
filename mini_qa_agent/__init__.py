"""
Mini Q&A Agent - An agentic Q&A system with Wikipedia retrieval.

This package implements a simple agentic loop:
1. Decide: Determine if external information is needed
2. Retrieve: Fetch data from Wikipedia if needed
3. Compose: Generate an answer using LLM
4. Attribute: Add source citations
"""

from .agent import QAAgent
from .llm import LLMClient, llm_complete
from .tools import WikipediaClient, retrieve_wikipedia

__version__ = "1.0.0"
__all__ = [
    "QAAgent",
    "LLMClient",
    "llm_complete",
    "WikipediaClient",
    "retrieve_wikipedia"
]
