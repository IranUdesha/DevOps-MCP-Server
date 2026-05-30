"""Content loading: scan the content directory, parse frontmatter, build the index."""
from pathlib import Path

import frontmatter
from pydantic import ValidationError

from src.core.exceptions import ContentLoadError, ContentNotFoundError
from src.models.content import ContentItem
from src.utils.logger import get_logger

logger = get_logger(__name__)

_REQUIRED_FIELDS = ("id", "title", "type", "category", "tags")


class ContentLoader:
    """Loads and validates Markdown content files with YAML frontmatter."""

    def __init__(self, content_dir: str) -> None:
        self.content_dir = Path(content_dir)

    def load_all(self) -> list[ContentItem]:
        """Recursively load every .md file under the content directory."""
        if not self.content_dir.exists():
            raise ContentLoadError(
                f"Content directory does not exist: {self.content_dir}"
            )
        if not self.content_dir.is_dir():
            raise ContentLoadError(
                f"Content path is not a directory: {self.content_dir}"
            )

        items: list[ContentItem] = []
        seen_ids: set[str] = set()

        for md_path in sorted(self.content_dir.rglob("*.md")):
            try:
                with md_path.open("r", encoding="utf-8") as fh:
                    post = frontmatter.load(fh)
            except (OSError, UnicodeDecodeError) as exc:
                logger.error(
                    "Failed to read content file %s: %s",
                    md_path,
                    exc,
                    exc_info=True,
                )
                raise ContentLoadError(
                    f"Failed to read content file {md_path}: {exc}"
                ) from exc
            except Exception as exc:  # frontmatter / YAML parse errors
                logger.error(
                    "Failed to parse frontmatter in %s: %s",
                    md_path,
                    exc,
                    exc_info=True,
                )
                raise ContentLoadError(
                    f"Failed to parse frontmatter in {md_path}: {exc}"
                ) from exc

            metadata = dict(post.metadata or {})
            missing = [f for f in _REQUIRED_FIELDS if f not in metadata]
            if missing:
                msg = (
                    f"Content file {md_path} is missing required frontmatter "
                    f"fields: {missing}"
                )
                logger.error(msg)
                raise ContentLoadError(msg)

            relative = md_path.relative_to(self.content_dir).as_posix()
            metadata["file_path"] = relative
            metadata["content"] = post.content

            # Coerce version to string (YAML often parses unquoted versions as float)
            if "version" in metadata and metadata["version"] is not None:
                metadata["version"] = str(metadata["version"])

            try:
                item = ContentItem(**metadata)
            except ValidationError as exc:
                logger.error(
                    "Invalid frontmatter in %s: %s",
                    md_path,
                    exc,
                    exc_info=True,
                )
                raise ContentLoadError(
                    f"Invalid frontmatter in {md_path}: {exc}"
                ) from exc

            if item.id in seen_ids:
                msg = f"Duplicate content id '{item.id}' found at {md_path}"
                logger.error(msg)
                raise ContentLoadError(msg)
            seen_ids.add(item.id)
            items.append(item)

        logger.info("Loaded %d content items from %s", len(items), self.content_dir)
        return items

    def get_by_id(self, content_id: str) -> ContentItem:
        """Return the content item matching `content_id` or raise ContentNotFoundError."""
        for item in self.load_all():
            if item.id == content_id:
                return item
        raise ContentNotFoundError(f"No content item found with id '{content_id}'")
