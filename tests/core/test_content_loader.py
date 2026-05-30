"""Tests for the content loader."""
from __future__ import annotations

from pathlib import Path

import pytest

from src.core.content_loader import ContentLoader
from src.core.exceptions import ContentLoadError, ContentNotFoundError
from src.models.content import ContentItem


def test_load_all_returns_content_items(sample_content_dir: Path) -> None:
    loader = ContentLoader(content_dir=str(sample_content_dir))
    items = loader.load_all()

    assert len(items) == 4
    assert all(isinstance(it, ContentItem) for it in items)


def test_load_all_parses_frontmatter_correctly(sample_content_dir: Path) -> None:
    loader = ContentLoader(content_dir=str(sample_content_dir))
    items = {it.id: it for it in loader.load_all()}

    sample = items["sample-python-skill"]
    assert sample.title == "Sample Python Skill"
    assert sample.category == "python"
    assert sample.type.value == "skill"
    assert "python" in sample.tags
    assert sample.version == "1.0"
    assert "Body of the sample python skill." in sample.content


def test_get_by_id_returns_correct_item(sample_content_dir: Path) -> None:
    loader = ContentLoader(content_dir=str(sample_content_dir))
    items = loader.load_all()
    by_id = {it.id: it for it in items}

    assert by_id["sample-docker-policy"].category == "docker"
    assert by_id["sample-docker-policy"].type.value == "policy"


def test_get_by_id_raises_not_found(content_service) -> None:  # noqa: ANN001
    with pytest.raises(ContentNotFoundError):
        content_service.get_by_id("does-not-exist")


def test_load_all_skips_invalid_files(sample_content_dir: Path) -> None:
    # Write a malformed markdown file missing required frontmatter
    bad = sample_content_dir / "python" / "skills" / "broken.md"
    bad.write_text("# No frontmatter at all\n", encoding="utf-8")

    loader = ContentLoader(content_dir=str(sample_content_dir))
    with pytest.raises(ContentLoadError):
        loader.load_all()
