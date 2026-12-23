"""Audit Python source for naming errors, unused code, and repeated blocks."""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def _run(tool: str, arguments: list[str]) -> subprocess.CompletedProcess[str]:
    """Run an installed audit tool without importing the target package.

    Args:
        tool: Python module from the audit extra.
        arguments: Command arguments, including the paths to check.

    Returns:
        The tool's status and diagnostics.
    """
    # A local file named pylint.py must not shadow the installed checker.
    return subprocess.run(  # noqa: S603
        [sys.executable, "-I", "-m", tool, *arguments],
        capture_output=True,
        text=True,
        check=False,
    )


def _audit(paths: list[Path]) -> int:
    """Check the same Python files with all three tools.

    Args:
        paths: Files or source directories to scan.

    Returns:
        Zero on success, one for Ruff findings, two for an incomplete audit.
    """
    for path in paths:
        if not path.exists():
            sys.stderr.write(f"Missing input: {path}\n")
            return 2

    # Use Ruff's discovery rules so a project-wide audit skips virtual
    # environments, generated build trees and gitignored files consistently.
    ruff = ["check", "--isolated", "--no-cache"]
    discovery = _run("ruff", [*ruff, "--show-files", "--", *map(str, paths)])
    if discovery.returncode:
        sys.stderr.write(
            f"Ruff discovery failed. Install py-canon[audit].\n{discovery.stderr}"
        )
        return 2
    sys.stderr.write(discovery.stderr)
    files = [name for name in discovery.stdout.splitlines() if name.endswith(".py")]
    if not files:
        sys.stderr.write(
            "No Python source files found. Supply a .py file or directory.\n"
        )
        return 2

    sys.stdout.write(f"Auditing {len(files)} Python source files.\n")
    checks = [
        (
            "ruff",
            [
                *ruff,
                "--select=N,F401,F811,F841,F842,RUF059,ARG",
                "--output-format=concise",
                "--quiet",
            ],
            1,
        ),
        ("vulture", ["--config", os.devnull, "--min-confidence=60"], 3),
        (
            "pylint",
            [
                f"--rcfile={os.devnull}",
                "--disable=all",
                "--enable=R0801,syntax-error,parse-error,fatal",
                "--reports=no",
                "--score=no",
                "--persistent=no",
            ],
            8,
        ),
    ]

    status = 0
    for tool, arguments, finding_code in checks:
        check = _run(tool, [*arguments, *files])
        policy = "required" if tool == "ruff" else "advisory"
        sys.stdout.write(f"\n{tool} ({policy})\n{check.stdout}")
        sys.stderr.write(check.stderr)
        if check.returncode == finding_code and check.stdout.strip():
            if tool == "ruff":
                status = max(status, 1)
        elif check.returncode:
            sys.stderr.write(
                f"{tool} failed (exit {check.returncode}). Audit incomplete.\n"
            )
            status = 2
        elif not check.stdout:
            sys.stdout.write("No findings.\n")
    return status


def main(argv: list[str] | None = None) -> int:
    """Run the command-line audit without modifying the inspected code.

    Args:
        argv: Optional command line arguments. Defaults to the process arguments.

    Returns:
        Exit status for the audit.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path, default=[Path("src")])
    args = parser.parse_args(argv)
    try:
        return _audit(args.paths)
    except OSError as error:
        sys.stderr.write(f"Audit incomplete. Could not run a checker: {error}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
