"""Tests for the shared Sphinx configuration."""

from pathlib import Path

from py_canon.sphinx import configure


def test_configure_populates_namespace(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "demo-pkg"\nversion = "1.2.3"\n'
        'authors = [{name = "Ada Lovelace"}]\n'
    )
    docs = tmp_path / "docs"
    docs.mkdir()
    namespace: dict = {"__file__": str(docs / "conf.py")}

    configure(namespace)

    assert namespace["project"] == "demo-pkg"
    assert namespace["version"] == "1.2.3"
    assert namespace["author"] == "Ada Lovelace"
    assert namespace["html_theme"] == "furo"
    assert "sphinx.ext.napoleon" in namespace["extensions"]
    assert namespace["napoleon_numpy_docstring"] is False
    # Generated API pages: short titles, public API taken from __all__.
    templates = Path(namespace["templates_path"][0])
    assert (templates / "autosummary" / "module.rst").is_file()
    assert namespace["add_module_names"] is False
    assert namespace["autosummary_ignore_module_all"] is False


def test_configure_overrides_win(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0.1"\n')
    namespace: dict = {"__file__": str(tmp_path / "conf.py")}

    configure(namespace, html_title="Custom Title")

    assert namespace["html_title"] == "Custom Title"


def test_configure_builds_real_sphinx_project(tmp_path: Path) -> None:
    """The 2-line conf.py pattern must produce a buildable Sphinx project."""
    import subprocess
    import sys

    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "0.1.0"\nauthors = [{name = "A"}]\n'
    )
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "conf.py").write_text(
        "from py_canon.sphinx import configure\n\nconfigure(globals())\n"
    )
    (docs / "index.md").write_text("# demo\n\nHello.\n")

    cmd = [sys.executable, "-m", "sphinx", "-W", "-b", "html"]
    result = subprocess.run(  # noqa: S603 - fixed argv, test-controlled paths
        [*cmd, str(docs), str(tmp_path / "_site")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "_site" / "index.html").exists()


def _build(tmp_path: Path, pyproject: str) -> Path:
    import subprocess
    import sys

    (tmp_path / "pyproject.toml").write_text(pyproject)
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "conf.py").write_text(
        "from py_canon.sphinx import configure\n\nconfigure(globals())\n"
    )
    (docs / "index.md").write_text(
        "# demo\n\n![CI badge](https://example.com/ci.svg)\n\n"
        "Opening paragraph of the readme.\n\n```{toctree}\nguide\n```\n"
    )
    (docs / "guide.md").write_text("# Guide\n\nHow to use it.\n")
    site = tmp_path / "_site"
    result = subprocess.run(  # noqa: S603 - fixed argv, test-controlled paths
        [sys.executable, "-m", "sphinx", "-W", "-b", "html", str(docs), str(site)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return site


def test_docs_are_findable_by_search_engines(tmp_path: Path) -> None:
    site = _build(
        tmp_path,
        '[project]\nname = "demo"\nversion = "1.2.3"\n'
        'description = "Clean messy lists of names"\n'
        '[project.urls]\nDocumentation = "https://example.github.io/demo"\n',
    )
    home = (site / "index.html").read_text()
    assert "<title>demo: Clean messy lists of names</title>" in home
    # The home page is described by the summary, not its badges' alt text.
    assert '<meta name="description" content="Clean messy lists of names" />' in home
    assert 'property="og:description" content="Clean messy lists of names"' in home
    assert "CI badge" not in home.split("<body")[0]
    guide = (site / "guide.html").read_text()
    assert '<meta name="description" content="How to use it.' in guide
    assert 'property="og:url" content="https://example.github.io/demo/' in home
    sitemap = (site / "sitemap.xml").read_text()
    # One address per page, with no version segment GitHub Pages cannot serve.
    assert "<loc>https://example.github.io/demo/index.html</loc>" in sitemap
    assert "<loc>https://example.github.io/demo/guide.html</loc>" in sitemap
    assert "1.2.3" not in sitemap


def test_docs_without_a_documentation_url_still_build(tmp_path: Path) -> None:
    site = _build(tmp_path, '[project]\nname = "demo"\nversion = "0.1.0"\n')
    assert "<title>demo</title>" in (site / "index.html").read_text()
    assert not (site / "sitemap.xml").exists()


def test_documentation_url_labels_follow_the_packaging_spec(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "x"\nversion = "0.1"\n'
        '[project.urls]\nHomepage = "https://h.example"\n"Docs!" = "https://d.example/x"\n'
    )
    namespace: dict = {"__file__": str(tmp_path / "conf.py")}
    configure(namespace)
    assert namespace["html_baseurl"] == "https://d.example/x/"
    assert "sphinx_sitemap" in namespace["extensions"]
