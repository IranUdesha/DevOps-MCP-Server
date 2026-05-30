"""Filtering logic for content items."""
from src.models.content import ContentItem, ContentType


class ContentFilter:
    """Filter content items by free-text query, type, and tags."""

    def filter(
        self,
        items: list[ContentItem],
        query: str | None = None,
        content_type: str | None = None,
        tags: list[str] | None = None,
    ) -> list[ContentItem]:
        results: list[ContentItem] = list(items)

        if query:
            results = [it for it in results if self._matches_query(it, query)]

        if content_type:
            try:
                wanted = ContentType(content_type.lower())
            except ValueError:
                return []
            results = [it for it in results if it.type == wanted]

        if tags:
            wanted_tags = {t.lower() for t in tags}
            results = [
                it
                for it in results
                if wanted_tags.issubset({t.lower() for t in it.tags})
            ]

        return results

    @staticmethod
    def _matches_query(item: ContentItem, query: str) -> bool:
        haystacks = (
            [t.lower() for t in item.tags]
            + [item.category.lower(), item.title.lower()]
        )
        q = query.lower().strip()
        if not q:
            return True

        def field_matches(token: str) -> bool:
            return any(token in h for h in haystacks)

        if field_matches(q):
            return True

        words = [w for w in q.split() if w]
        return any(field_matches(w) for w in words)
