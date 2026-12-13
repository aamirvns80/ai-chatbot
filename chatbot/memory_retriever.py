"""Keyword-based retrieval of relevant persistent user memories."""

import re

from chatbot.memory_repository import MemoryRepository


class MemoryRetriever:
    """Rank saved memories by overlap with the words in a user query."""

    def __init__(self, repository: MemoryRepository | None = None) -> None:
        self.repository = repository or MemoryRepository()

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        """Normalize text into lowercase word tokens."""
        return set(re.findall(r"[a-z0-9]+", text.lower()))

    def retrieve(self, query: str, limit: int = 5) -> list[dict]:
        """Return up to limit memories, ordered by keyword relevance."""
        if not isinstance(query, str) or not query.strip():
            return []

        if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
            raise ValueError("limit must be a positive integer")

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        ranked_memories = []

        for memory in self.repository.get_all_memories():
            searchable_text = " ".join(
                (
                    str(memory.get("memory_key", "")).replace("_", " "),
                    str(memory.get("memory_value", "")),
                    str(memory.get("category", "")),
                )
            )
            memory_tokens = self._tokenize(searchable_text)
            matched_tokens = query_tokens.intersection(memory_tokens)

            if matched_tokens:
                ranked_memories.append(
                    (
                        len(matched_tokens),
                        float(memory.get("confidence", 0.0)),
                        memory,
                    )
                )

        ranked_memories.sort(
            key=lambda item: (item[0], item[1]),
            reverse=True,
        )

        return [item[2] for item in ranked_memories[:limit]]
