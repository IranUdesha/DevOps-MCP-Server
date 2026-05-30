"""FastMCP instance and tool definitions for the hBiz-DevOps MCP Server."""
from mcp.server.fastmcp import FastMCP

from config.settings import get_settings
from src.core.exceptions import ContentNotFoundError
from src.models.content import ContentItem, ContentMeta
from src.services.content_service import ContentService
from src.utils.logger import get_logger

logger = get_logger(__name__)
_settings = get_settings()

# FastMCP serves the Streamable HTTP transport at this path within its own ASGI app.
# We mount the FastMCP app at "/mcp" in mcp_server/app.py, so set the inner path to "/"
# so that the externally-visible endpoint is exactly "/mcp".
mcp = FastMCP(_settings.mcp_server_name, streamable_http_path="/")

_content_service = ContentService(content_dir=_settings.content_dir)


def _format_item(item: ContentItem) -> str:
    tags = ", ".join(item.tags) if item.tags else "—"
    return (
        f"# {item.title}\n\n"
        f"- **id**: `{item.id}`\n"
        f"- **type**: {item.type.value}\n"
        f"- **category**: {item.category}\n"
        f"- **tags**: {tags}\n"
        f"- **version**: {item.version}\n"
        f"- **file**: `{item.file_path}`\n\n"
        f"{item.content}".rstrip()
        + "\n"
    )


def _format_meta_table(metas: list[ContentMeta]) -> str:
    if not metas:
        return "_No content items match the given filters._"
    header = (
        "| id | title | type | category | tags |\n"
        "|----|-------|------|----------|------|"
    )
    rows = [
        f"| `{m.id}` | {m.title} | {m.type.value} | {m.category} | "
        f"{', '.join(m.tags) if m.tags else '—'} |"
        for m in metas
    ]
    return "\n".join([header, *rows])


@mcp.tool(
    name="fetch_devops_content",
    description=(
        "Fetch DevOps skills, instructions, prompts, policies, or rules relevant to "
        "a given topic or technology. Call this BEFORE writing any code or "
        "configuration to get organisation-specific standards. "
        "Examples: query='python' returns Python coding standards and architecture "
        "skills; query='terraform' returns Terraform module structure and state "
        "management policies; query='ansible' returns Ansible role structure and "
        "idempotency policies."
    ),
    annotations={"readOnlyHint": True, "destructiveHint": False},
)
def fetch_devops_content(
    query: str,
    content_type: str | None = None,
    tags: list[str] | None = None,
) -> str:
    """Fetch matching content items as a single Markdown string."""
    logger.info(
        "fetch_devops_content(query=%r, content_type=%r, tags=%r)",
        query,
        content_type,
        tags,
    )
    items = _content_service.get_content(
        query=query, content_type=content_type, tags=tags
    )
    if not items:
        return (
            f"_No DevOps content matched query={query!r}, "
            f"content_type={content_type!r}, tags={tags!r}._"
        )
    return "\n\n---\n\n".join(_format_item(it) for it in items)


@mcp.tool(
    name="list_devops_categories",
    description=(
        "List all available DevOps knowledge categories in this MCP server. "
        "Call this first to discover what topics are available before calling "
        "fetch_devops_content."
    ),
    annotations={"readOnlyHint": True, "destructiveHint": False},
)
def list_devops_categories() -> str:
    """Return the available categories as plain text, one per line."""
    logger.info("list_devops_categories()")
    categories = _content_service.list_categories()
    if not categories:
        return "_No categories available._"
    return "\n".join(categories)


@mcp.tool(
    name="list_devops_content",
    description=(
        "List available content items with metadata only (no full content). "
        "Use to browse what knowledge is available before fetching full content. "
        "Optionally filter by category and type."
    ),
    annotations={"readOnlyHint": True, "destructiveHint": False},
)
def list_devops_content(
    category: str | None = None,
    content_type: str | None = None,
) -> str:
    """Return a Markdown table of content metadata."""
    logger.info(
        "list_devops_content(category=%r, content_type=%r)", category, content_type
    )
    metas = _content_service.list_metadata(
        category=category, content_type=content_type
    )
    return _format_meta_table(metas)


@mcp.tool(
    name="get_devops_content_by_id",
    description=(
        "Retrieve a specific content item in full using its unique ID. Use when you "
        "already know the content ID from a previous list_devops_content or "
        "fetch_devops_content call."
    ),
    annotations={"readOnlyHint": True, "destructiveHint": False},
)
def get_devops_content_by_id(content_id: str) -> str:
    """Return a single content item formatted as Markdown."""
    logger.info("get_devops_content_by_id(content_id=%r)", content_id)
    try:
        item = _content_service.get_by_id(content_id)
    except ContentNotFoundError as exc:
        logger.warning("Content not found: %s", exc)
        return f"_Content not found: `{content_id}`._"
    return _format_item(item)
