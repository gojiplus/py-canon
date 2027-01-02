"""Exercise the rendered settings that a new package receives."""

import json
import tomllib
from pathlib import Path

import yaml
from jinja2 import Environment, StrictUndefined

TEMPLATE = Path(__file__).parents[1] / "template"


def render(path: str) -> str:
    """Render a trusted template with representative package metadata."""
    env = Environment(undefined=StrictUndefined, autoescape=False)  # noqa: S701
    return env.from_string((TEMPLATE / path).read_text()).render(
        project_name="demo",
        package_name="demo",
        default_branch="trunk",
        description="Example library",
        org="gojiplus",
        author_name="Example",
        author_email="",
        keywords=["one", "two", "three"],
        topic_classifier="Topic :: Scientific/Engineering",
        needs_cli=False,
        coverage_floor=80,
    )


def test_pages_and_links_have_push_triggers() -> None:
    docs = yaml.load(
        render(".github/workflows/docs.yml.jinja"),
        Loader=yaml.BaseLoader,  # noqa: S506
    )
    assert docs["on"]["push"]["branches"] == ["trunk"]
    assert (
        docs["jobs"]["docs"]["with"]["deploy"] == "${{ github.event_name == 'push' }}"
    )
    links = yaml.load(
        render(".github/workflows/link-check.yml.jinja"),
        Loader=yaml.BaseLoader,  # noqa: S506
    )
    assert links["on"]["push"]["branches"] == ["trunk"]
    assert links["on"]["schedule"][0]["cron"]
    assert "reusable-link-check.yml@" in links["jobs"]["links"]["uses"]


def test_package_defaults() -> None:
    config = tomllib.loads(render("pyproject.toml.jinja"))
    assert config["project"]["requires-python"] == ">=3.14"
    ci = yaml.safe_load(render(".github/workflows/ci.yml.jinja"))
    versions = json.loads(ci["jobs"]["ci"]["with"]["python-versions"])
    assert versions == ["3.14", "3.15"]
    workflow = TEMPLATE.parent / ".github/workflows/reusable-ci.yml"
    shared = yaml.load(workflow.read_text(), Loader=yaml.BaseLoader)  # noqa: S506
    default = shared["on"]["workflow_call"]["inputs"]["python-versions"]["default"]
    assert json.loads(default) == versions
    assert "/.python-version" in (TEMPLATE / ".gitignore").read_text().splitlines()
    assert not (TEMPLATE / ".python-version").exists()
    assert "furo" in config["dependency-groups"]["docs"]
    assert config["tool"]["codespell"]["builtin"] == "clear,rare,en-GB_to_en-US"
    hooks = yaml.safe_load((TEMPLATE / ".pre-commit-config.yaml").read_text())
    assert any(
        hook["id"] == "lychee" and "--offline" in hook["args"]
        for repo in hooks["repos"]
        for hook in repo["hooks"]
    )
