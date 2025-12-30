import logging
from typing import List, Dict, Any, Tuple

from groq import Groq

from .config import settings
from .vector_store import VectorStore

logger = logging.getLogger(__name__)


class RAGSystem:
    def __init__(self):
        self.vector_store = VectorStore()
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY is not configured")

        self.client = Groq(api_key=settings.groq_api_key)
        self.model = "llama-3.1-8b-instant"
        self.max_context_chars = 2000
        self.max_tokens = 300
        self.temperature = 0.2
        self.system_prompt = (
            "Answer ONLY using the provided context. If the answer is not present, say you don't know."
        )

    def search_and_answer(self, question: str) -> Dict[str, Any]:
        cleaned_question = (question or "").strip()
        logger.info(f"Received question: {cleaned_question}")

        if not cleaned_question:
            return {
                "answer": "Please provide a valid question.",
                "sources": [],
                "context_count": 0,
            }

        try:
            try:
                limit = getattr(settings, "max_retrieved_chunks", 3) or 3
                retrieved_chunks = self.vector_store.search(cleaned_question, limit=limit)
                logger.info(f"Vector store returned {len(retrieved_chunks)} chunks")
            except Exception as retrieval_error:
                logger.error(f"Vector store search failed: {retrieval_error}", exc_info=True)
                return self._unavailable_response()

            if not retrieved_chunks:
                logger.info("Retrieved chunk list is empty; responding with fallback message")
                logger.info("Context length: 0 chars")
                return self._unknown_response()

            context, used_chunks = self._build_context(retrieved_chunks)
            if not context:
                logger.warning("Context generation yielded an empty string")
                return self._unknown_response()

            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {
                            "role": "user",
                            "content": f"Context:\n{context}\n\nQuestion: {cleaned_question}",
                        },
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                )
            except Exception as groq_error:
                logger.error(f"Groq API error: {groq_error}", exc_info=True)
                return self._unavailable_response()

            answer = self._extract_answer(response)
            if not answer:
                logger.error("Groq response did not include valid content")
                return self._unavailable_response()

            logger.info(f"Groq response length: {len(answer)} chars")

            return {
                "answer": answer,
                "sources": [],
                "context_count": used_chunks,
            }

        except Exception as rag_error:
            logger.error(f"RAG pipeline error: {rag_error}", exc_info=True)
            return self._unavailable_response()

    def _build_context(self, chunks: List[str]) -> Tuple[str, int]:
        context_parts: List[str] = []
        current_length = 0
        separator = "\n\n---\n\n"

        for chunk in chunks:
            normalized = " ".join(chunk.split())
            if not normalized:
                continue

            separator_length = len(separator) if context_parts else 0
            remaining = self.max_context_chars - (current_length + separator_length)
            if remaining <= 0:
                break

            segment = normalized[:remaining]
            context_parts.append(segment)
            current_length += separator_length + len(segment)

        context = separator.join(context_parts)
        logger.info(f"Context length: {len(context)} chars")
        return context, len(context_parts)

    def _extract_answer(self, response: Any) -> str:
        if not response or not getattr(response, "choices", None):
            return ""

        first_choice = response.choices[0]
        message = getattr(first_choice, "message", None)
        content = getattr(message, "content", None)
        return (content or "").strip()

    @staticmethod
    def _unknown_response() -> Dict[str, Any]:
        return {
            "answer": "I don't know based on this book.",
            "sources": [],
            "context_count": 0,
        }

    @staticmethod
    def _unavailable_response() -> Dict[str, Any]:
        return {
            "answer": "The assistant is temporarily unavailable.",
            "sources": [],
            "context_count": 0,
        }