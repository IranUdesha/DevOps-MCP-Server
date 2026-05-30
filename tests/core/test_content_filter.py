"""Tests for ContentFilter."""
from __future__ import annotations

from src.core.content_filter import ContentFilter
from src.core.content_loader import ContentLoader


def _items(sample_content_dir):  # noqa: ANN001
    return ContentLoader(content_dir=str(sample_content_dir)).load_all()


def test_filter_by_query_matches_tag(sample_content_dir) -> None:  # noqa: ANN001
    items = _items(sample_content_dir)
    result = ContentFilter.filter(items, query="docker")
    assert len(result) == 2
    assert all("docker" in it.tags or it.category == "docker" for it in result)


def test_filter_by_query_matches_category(sample_content_dir) -> None:  # noqa: ANN001
    items = _items(sample_content_dir)
    result = ContentFilter.filter(items, query="python")
    assert len(result) == 2
    assert all(it.category == "python" for it in result)


def test_filter_by_content_type(sample_content_dir) -> None:  # noqa: ANN001
    items = _items(sample_content_dir)
    result = ContentFilter.filter(items, content_type="skill")
    assert len(result) == 2
    assert all(it.type.value == "skill" for it in result)


def test_filter_combined(sample_content_dir) -> None:  # noqa: ANN001
    items = _items(sample_content_dir)
    result = ContentFilter.filter(
        items,
        query="sample",
        content_type="policy",
        tags=["docker"],
    )
    assert len(result) == 1
    assert result[0].id == "sample-docker-policy"


def test_filter_no_match_returns_empty(sample_content_dir) -> None:  # noqa: ANN001
    items = _items(sample_content_dir)
    assert ContentFilter.filter(items, query="nonexistent-zzz") == []


def test_filter_no_params_returns_all(sample_content_dir) -> None:  # noqa: ANN001
    items = _items(sample_content_dir)
    assert len(ContentFilter.filter(items)) == 4
