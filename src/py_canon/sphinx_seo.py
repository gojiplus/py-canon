"""Describe a docs home page by the project's summary.

``sphinxext.opengraph`` describes each page by its opening text. On a home page
that includes the README, that text starts with the badges' alt text ("PyPI
version CI License: MIT ..."), which is what a search result would show. This
extension gives the home page the one-line summary from pyproject instead.
Other pages keep the description taken from their own text.
"""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sphinx.application import Sphinx


def _describe_home_page(
    app: Sphinx,
    pagename: str,
    _templatename: str,
    context: dict[str, Any],
    _doctree: Any,
) -> None:
    summary = app.config.py_canon_description
    if not summary or pagename != app.config.root_doc:
        return
    # sphinxext.opengraph copies og:* page fields over its own tags, and adds no
    # meta description when the page already has one. Sphinx passes meta=None
    # for a page with no metadata entry, which setdefault would keep.
    context["meta"] = {**(context.get("meta") or {}), "og:description": summary}
    context["metatags"] = (
        context.get("metatags", "")
        + f'<meta name="description" content="{html.escape(summary)}" />\n'
    )


def setup(app: Sphinx) -> dict[str, Any]:
    """Register the summary setting and the home-page handler.

    Args:
        app: The Sphinx application.

    Returns:
        Extension metadata.
    """
    app.add_config_value("py_canon_description", "", "html", types=frozenset({str}))
    # Before sphinxext.opengraph's handler, which runs at the default 500.
    app.connect("html-page-context", _describe_home_page, priority=400)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
