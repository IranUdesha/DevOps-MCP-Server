"""Pydantic models for content items served by the MCP server."""
from enum import Enum

from pydantic import BaseModel, ConfigDict


class ContentType(str, Enum):
    """Allowed content types for knowledge items."""

    SKILL = "skill"
    INSTRUCTION = "instruction"
    PROMPT = "prompt"
    POLICY = "policy"
    RULE = "rule"


class ContentMeta(BaseModel):
    """Metadata for a content item (no body)."""

    model_config = ConfigDict(use_enum_values=False)

    id: str
    title: str
    type: ContentType
    category: str
    tags: list[str]
    version: str = "1.0"
    file_path: str  # Relative path from the content root dir


class ContentItem(ContentMeta):
    """A full content item including the Markdown body."""

    content: str  # Full Markdown body (everything after frontmatter)
