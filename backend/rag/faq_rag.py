"""
RAG System for FAQ Answering
"""

from typing import List, Dict
from .vector_store import vector_store


class FAQRAG:
    def __init__(self):
        self.vector_store = vector_store

    def get_relevant_context(self, query: str, top_k: int = 3) -> str:
        """
        Retrieve relevant context for a query

        Args:
            query: User's question
            top_k: Number of documents to retrieve

        Returns:
            Formatted context string
        """
        try:
            # Search for relevant documents
            results = self.vector_store.search(query, top_k=top_k)

            if not results:
                return "No relevant information found."

            # Format context
            context_parts = []
            for i, doc in enumerate(results, 1):
                context_parts.append(f"[Source {i}] {doc['text']}")

            return "\n\n".join(context_parts)

        except Exception as e:
            print(f"Error getting context: {e}")
            return "Error retrieving information."

    def answer_question(self, question: str) -> Dict:
        """
        Answer a question using RAG

        Args:
            question: User's question

        Returns:
            Dict with answer and sources
        """
        try:
            # Get relevant context
            context = self.get_relevant_context(question, top_k=3)
            sources = self.vector_store.search(question, top_k=3)

            return {
                "context": context,
                "sources": sources,
                "query": question
            }

        except Exception as e:
            print(f"Error answering question: {e}")
            return {
                "context": "Error retrieving information.",
                "sources": [],
                "query": question
            }


# Singleton instance
faq_rag = FAQRAG()
