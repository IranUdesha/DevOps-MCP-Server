"""Tests for ContentService."""
from __future__ import annotations

import pytest

from src.core.exceptions import ContentNotFoundError
from src.models.content import ContentItem, ContentMeta


def test_get_content_returns_results(content_service) -> None:  # noqa: ANN001
    result = content_service.get_content(query="docker")
    assert len(result) == 2
    assert all(isinstance(it, ContentItem) for it in result)


def test_list_categories_returns_sorted_unique(content_service) -> None:  # noqa: ANN001
    cats = content_service.list_categories()
    assert cats == sorted(set(cats))
    assert cats == ["docker", "python"]


def test_list_metadata_excludes_content_body(content_service) -> None:  # noqa: ANN001
    metas = content_service.list_metadata()
    assert len(metas) == 4
    for meta in metas:
        assert isinstance(meta, ContentMeta)
        assert not isinstance(meta, ContentItem)
        assert not hasattr(meta, "content")


def test_get_by_id_delegates_to_loader(content_service) -> None:  # noqa: ANN001
    item = content_service.get_by_id("sample-python-skill")
    assert item.title == "Sample Python Skill"

    with pytest.raises(ContentNotFoundError):
        content_service.get_by_id("missing")
