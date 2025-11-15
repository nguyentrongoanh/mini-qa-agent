"""
Core agentic loop: Decide → Retrieve (if needed) → Compose → Attribute
"""
from typing import Optional, Dict, Any
from .llm import LLMClient
from .tools import retrieve_wikipedia


class QAAgent:
    """
    A minimal Q&A agent that decides whether to retrieve information,
    retrieves if needed, composes an answer, and attributes sources.
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize the QA agent.

        Args:
            llm_client: Optional LLM client. Creates default if None.
        """
        self.llm = llm_client or LLMClient()
        self.context_cache = {}  # Simple in-memory cache

    def decide(self, question: str) -> Dict[str, Any]:
        """
        Step 1: Decide if external information retrieval is needed.

        Args:
            question: User's question

        Returns:
            Dict with 'needs_api' (bool) and 'reasoning' (str)
        """
        system_prompt = """You are a decision-making component of a Q&A system.
Your job is to determine if the question requires external information from Wikipedia.

Answer with EXACTLY one word: YES or NO

Answer YES if:
- The question asks about specific facts, events, people, places, or things
- The question requires current or historical information
- The question is about science, geography, history, or other factual topics

Answer NO if:
- The question is about opinions, feelings, or subjective matters
- The question is a simple math or logic problem
- The question can be answered with general knowledge
- The question is conversational or doesn't require factual lookup"""

        prompt = f"Question: {question}\n\nDoes this question require Wikipedia lookup?"

        response = self.llm.complete(
            prompt=prompt,
            system=system_prompt,
            temperature=0.3,
            max_tokens=10
        ).strip().upper()

        needs_api = "YES" in response

        return {
            "needs_api": needs_api,
            "reasoning": "Requires factual lookup" if needs_api else "Can answer without lookup"
        }

    def retrieve(self, question: str) -> Optional[str]:
        """
        Step 2: Retrieve relevant information from Wikipedia.

        Args:
            question: User's question

        Returns:
            Retrieved context or None
        """
        # Check cache first
        if question in self.context_cache:
            return self.context_cache[question]

        # Extract search query from question using LLM
        system_prompt = """Extract the main topic or search query from this question.
Return ONLY the search query, nothing else. Keep it concise (1-4 words)."""

        search_query = self.llm.complete(
            prompt=f"Question: {question}",
            system=system_prompt,
            temperature=0.3,
            max_tokens=20
        ).strip()

        # Retrieve from Wikipedia
        context = retrieve_wikipedia(search_query, max_results=2)

        # Cache the result
        self.context_cache[question] = context

        return context

    def compose(
        self,
        question: str,
        context: Optional[str] = None
    ) -> str:
        """
        Step 3: Compose an answer using retrieved context (if any).

        Args:
            question: User's question
            context: Optional retrieved context

        Returns:
            Composed answer
        """
        if context:
            system_prompt = """You are a helpful Q&A assistant.
Answer the question using the provided context from Wikipedia.
Be concise but informative. If the context doesn't contain the answer, say so."""

            prompt = f"""Context from Wikipedia:
{context}

Question: {question}

Answer:"""
        else:
            system_prompt = """You are a helpful Q&A assistant.
Answer the question using your general knowledge. Be concise but informative."""

            prompt = f"Question: {question}\n\nAnswer:"

        answer = self.llm.complete(
            prompt=prompt,
            system=system_prompt,
            temperature=0.7,
            max_tokens=300
        )

        return answer.strip()

    def attribute(
        self,
        answer: str,
        used_wikipedia: bool
    ) -> str:
        """
        Step 4: Add source attribution to the answer.

        Args:
            answer: The composed answer
            used_wikipedia: Whether Wikipedia was used

        Returns:
            Answer with attribution
        """
        if used_wikipedia:
            attribution = "\n\n---\nSource: Wikipedia"
            return answer + attribution
        else:
            return answer

    def answer(self, question: str) -> Dict[str, Any]:
        """
        Full agentic loop: Execute all steps to answer a question.

        Args:
            question: User's question

        Returns:
            Dict with 'answer', 'used_api', and 'steps' information
        """
        # Step 1: Decide
        decision = self.decide(question)
        needs_api = decision["needs_api"]

        # Step 2: Retrieve (if needed)
        context = None
        if needs_api:
            context = self.retrieve(question)

        # Step 3: Compose
        answer = self.compose(question, context)

        # Step 4: Attribute
        final_answer = self.attribute(answer, needs_api)

        return {
            "answer": final_answer,
            "used_api": needs_api,
            "decision_reasoning": decision["reasoning"],
            "context_retrieved": context is not None
        }

    def clear_cache(self):
        """Clear the context cache."""
        self.context_cache.clear()
