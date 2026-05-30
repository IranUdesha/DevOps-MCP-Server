"""Content service — single entry point for the MCP tools."""
from src.core.content_filter import ContentFilter
from src.core.content_loader import ContentLoader
from src.core.exceptions import ContentNotFoundError
from src.models.content import ContentItem, ContentMeta
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ContentService:
    """High-level API over ContentLoader + ContentFilter with in-memory caching."""

    def __init__(self, content_dir: str) -> None:
        self._loader = ContentLoader(content_dir=content_dir)
        self._filter = ContentFilter()
        self._items: list[ContentItem] = self._loader.load_all()
        logger.info("ContentService initialised with %d items", len(self._items))

    def get_content(
        self,
        query: str | None,
        content_type: str | None,
        tags: list[str] | None,
    ) -> list[ContentItem]:
        """Filter cached content by query / type / tags."""
        return self._filter.filter(
            self._items, query=query, content_type=content_type, tags=tags
        )

    def list_categories(self) -> list[str]:
        """Return a sorted, deduplicated list of categories present in the index."""
        return sorted({it.category for it in self._items})

    def list_metadata(
        self,
        category: str | None = None,
        content_type: str | None = None,
    ) -> list[ContentMeta]:
        """Return metadata (no content body) optionally filtered by category and type."""
        items = self._items
        if category:
            cat = category.lower()
            items = [it for it in items if it.category.lower() == cat]
        if content_type:
            items = self._filter.filter(items, content_type=content_type)
        return [ContentMeta(**it.model_dump(exclude={"content"})) for it in items]

    def get_by_id(self, content_id: str) -> ContentItem:
        """Return the item with the given id from the cached index."""
        for item in self._items:
            if item.id == content_id:
                return item
        raise ContentNotFoundError(f"No content item found with id '{content_id}'")
