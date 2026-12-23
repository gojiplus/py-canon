"""Exercise actual tools on small packages and simulate runner failures."""

import subprocess

import pytest

from py_canon import code_quality


@pytest.fixture
def source(tmp_path, monkeypatch):
    for tool in ("ruff", "vulture", "pylint"):
        pytest.importorskip(tool)
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "src"
    directory.mkdir()
    return directory


def test_clean_package_and_cross_module_reference(source, capsys):
    (source / "helper.py").write_text("def count_rows(rows):\n    return len(rows)\n")
    (source / "report.py").write_text(
        "from helper import count_rows\nprint(count_rows([]))\n"
    )
    assert code_quality.main([]) == 0
    output = capsys.readouterr().out
    assert "2 Python source files" in output
    assert "unused function" not in output
    assert "R0801" not in output


def test_naming_and_unused_imports_fail_without_changing_files(source, capsys):
    path = source / "bad name.py"
    content = "import math\n\ndef countRows(rows):\n    return len(rows)\n"
    path.write_text(content)
    assert code_quality.main([str(path)]) == 1
    output = capsys.readouterr().out
    assert "N802" in output
    assert "F401" in output
    assert path.read_text() == content


def test_duplicate_blocks_and_unused_functions_are_advisory(source, capsys):
    repeated = """def summarize_counts(counts):
    values = sorted(counts)
    minimum = values[0]
    maximum = values[-1]
    total = sum(values)
    mean = total / len(values)
    spread = maximum - minimum
    count = len(values)
    return minimum, maximum, count, mean, spread
"""
    for name in ("first", "second"):
        (source / f"{name}.py").write_text(repeated)
    assert code_quality.main([]) == 0
    output = capsys.readouterr().out
    assert "unused function 'summarize_counts'" in output
    assert "R0801" in output


def test_syntax_errors_are_an_incomplete_audit(source, capsys):
    (source / "bad.py").write_text("def broken(\n")
    assert code_quality.main([]) == 2
    assert "Audit incomplete" in capsys.readouterr().err


def test_missing_target_is_not_a_clean_scan(tmp_path, capsys):
    assert code_quality.main([str(tmp_path / "missing")]) == 2
    assert "Missing input" in capsys.readouterr().err


def test_missing_executable_is_an_error(tmp_path, monkeypatch, capsys):
    def missing(*_args):
        raise FileNotFoundError("cannot start Python")

    monkeypatch.setattr(code_quality, "_run", missing)
    assert code_quality.main([str(tmp_path)]) == 2
    assert "cannot start Python" in capsys.readouterr().err


@pytest.mark.parametrize("broken_tool", ["ruff", "vulture", "pylint"])
def test_checker_failures_take_precedence_over_findings(
    tmp_path, monkeypatch, capsys, broken_tool
):
    def run(tool, arguments):
        if "--show-files" in arguments:
            return subprocess.CompletedProcess([], 0, "example.py\n", "")
        if tool == broken_tool:
            return subprocess.CompletedProcess([], 1, "", f"missing {tool} module")
        return subprocess.CompletedProcess([], 1 if tool == "ruff" else 0, "N802", "")

    monkeypatch.setattr(code_quality, "_run", run)
    assert code_quality.main([str(tmp_path)]) == 2
    errors = capsys.readouterr().err
    assert f"missing {broken_tool} module" in errors
    assert "Audit incomplete" in errors


def test_empty_source_directory_does_not_pass(source, capsys):
    assert code_quality.main([str(source)]) == 2
    assert "No Python source" in capsys.readouterr().err


def test_unused_local_variable_is_reported(source, capsys):
    (source / "summary.py").write_text(
        "def count_rows(rows):\n    row_count = len(rows)\n    return 0\n"
    )
    assert code_quality.main([]) == 1
    assert "F841" in capsys.readouterr().out
