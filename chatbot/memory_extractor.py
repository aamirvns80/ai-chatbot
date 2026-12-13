"""Validated schemas for facts extracted from user conversations."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


MemoryCategory = Literal[
    "profile",
    "goal",
    "preference",
    "project",
    "skill",
]


class MemoryFact(BaseModel):
    """One user fact that is safe and structured enough to consider storing."""

    model_config = ConfigDict(extra="forbid")

    memory_key: str = Field(
        min_length=1,
        description="Stable lowercase snake_case identifier for the fact.",
    )
    memory_value: str = Field(
        min_length=1,
        description="Concise value explicitly supported by the user's statements.",
    )
    category: MemoryCategory
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)

    @field_validator("memory_key", "memory_value", mode="before")
    @classmethod
    def strip_text_fields(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("memory_key")
    @classmethod
    def validate_memory_key(cls, value: str) -> str:
        import re

        if not re.fullmatch(r"[a-z][a-z0-9_]*", value):
            raise ValueError(
                "memory_key must use lowercase snake_case letters, numbers, and underscores"
            )
        return value


class MemoryExtractionResult(BaseModel):
    """Structured response returned by the memory extraction process."""

    model_config = ConfigDict(extra="forbid")

    memories: list[MemoryFact] = Field(default_factory=list)
