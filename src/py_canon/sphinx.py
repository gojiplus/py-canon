"""Shared Sphinx configuration for the fleet.

A repo's ``docs/conf.py`` reduces to::

    from py_canon.sphinx import configure

    configure(globals())

Everything — theme, extensions, project metadata, version — is derived from
the repo's ``pyproject.toml`` and this module. Changing the fleet's docs
look-and-feel is an edit here, released as a py-canon tag; repos pick it up
on their next docs build after a lock refresh.
"""

from __future__ import annotations

import re
import string
import tomllib
from datetime import datetime
from pathlib import Path
from typing import Any


def _find_pyproject(start: Path) -> Path:
    """Walk upward from ``start`` to locate the repo's pyproject.toml."""
    for candidate in (start, *start.parents):
        pyproject = candidate / "pyproject.toml"
        if pyproject.exists():
            return pyproject
    raise FileNotFoundError(f"No pyproject.toml found above {start}")


def _docs_url(meta: dict[str, Any]) -> str | None:
    """Return the project's documentation URL from ``[project.urls]``.

    Labels are matched as the packaging spec's well-known names: lower-cased
    with spaces, hyphens and underscores removed, so ``Documentation``,
    ``docs`` and ``DOCUMENTATION`` all count.
    """
    for label, url in meta.get("urls", {}).items():
        # The packaging spec drops all ASCII punctuation and whitespace.
        if re.sub(rf"[{re.escape(string.punctuation)}\s]", "", label).lower() in {
            "documentation",
            "docs",
        }:
            return url if url.endswith("/") else url + "/"
    return None


def configure(
    namespace: dict[str, Any],
    *,
    conf_file: str | None = None,
    **overrides: Any,
) -> None:
    """Populate a Sphinx ``conf.py`` namespace with the fleet standard.

    Args:
        namespace: The ``globals()`` of the calling ``conf.py``.
        conf_file: Path to the calling ``conf.py``; defaults to the
            ``__file__`` in ``namespace``, falling back to the current
            working directory.
        **overrides: Any Sphinx setting to set or replace after the
            standard configuration is applied (e.g. ``nitpicky=True``,
            ``extensions=[...]`` additions must be done by mutating the
            namespace afterwards instead).
    """
    start = (
        Path(conf_file or namespace.get("__file__") or Path.cwd() / "conf.py")
        .resolve()
        .parent
    )
    pyproject = _find_pyproject(start)
    meta = tomllib.loads(pyproject.read_text())["project"]

    project = meta["name"]
    summary = meta.get("description", "").strip()
    docs_url = _docs_url(meta)
    authors = ", ".join(a.get("name", "") for a in meta.get("authors", []))
    version = meta.get("version", "")
    if not version:
        # Dynamic versioning: read the installed package's metadata instead.
        from importlib.metadata import PackageNotFoundError
        from importlib.metadata import version as pkg_version

        try:
            version = pkg_version(project)
        except PackageNotFoundError:
            version = "dev"

    namespace.update(
        project=project,
        author=authors,
        # Explicitly zoned so ruff's DTZ rules are satisfied; the copyright
        # year should track the builder's local date, not UTC's.
        copyright=f"{datetime.now().astimezone().year}, {authors}",
        version=version,
        release=version,
        extensions=[
            "sphinx.ext.autodoc",
            "sphinx.ext.autosummary",
            "sphinx.ext.napoleon",
            "sphinx.ext.intersphinx",
            "sphinx.ext.viewcode",
            "sphinx.ext.doctest",
            "myst_parser",
            "sphinx_copybutton",
            # Open Graph tags for link previews, and a meta description
            # taken from each page's opening text, which search engines
            # show under the result.
            "sphinxext.opengraph",
            "py_canon.sphinx_seo",
            # sitemap.xml needs the site's address, so it is only built when
            # pyproject declares a Documentation URL (see below).
            *(["sphinx_sitemap"] if docs_url else []),
        ],
        # Theme
        html_theme="furo",
        # Furo uses this as the home page's whole <title>, which is what a
        # search result shows; the bare package name says nothing about it.
        html_title=f"{project}: {summary}" if summary else project,
        py_canon_description=summary,
        # Autodoc / autosummary. The shared templates give generated pages
        # short titles ("fsm", not "pkg.fsm") and list a module's public API
        # (its __all__) as summary tables, one page per object.
        templates_path=[str(Path(__file__).parent / "sphinx_templates")],
        add_module_names=False,
        autosummary_generate=True,
        autosummary_ignore_module_all=False,
        autodoc_typehints="description",
        autodoc_member_order="bysource",
        # Napoleon: google style only
        napoleon_google_docstring=True,
        napoleon_numpy_docstring=False,
        # MyST
        myst_enable_extensions=["colon_fence", "deflist"],
        source_suffix={".rst": "restructuredtext", ".md": "markdown"},
        # Intersphinx
        intersphinx_mapping={
            "python": ("https://docs.python.org/3", None),
        },
        exclude_patterns=["_build", "Thumbs.db", ".DS_Store"],
    )
    if docs_url:
        namespace.update(
            html_baseurl=docs_url,
            ogp_site_url=docs_url,
            # The default scheme puts the version in every URL
            # (".../1.2.3/index.html"), which GitHub Pages does not serve.
            sitemap_url_scheme="{link}",
        )
    # Generated preview images need matplotlib and fonts, and would make a
    # repo's docs build depend on whether its docs group happens to pull in
    # matplotlib. Link previews use the page title and description instead.
    namespace["ogp_social_cards"] = {"enable": False}
    namespace.update(overrides)
