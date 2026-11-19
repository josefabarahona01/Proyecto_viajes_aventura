"""Static checks for the layered architecture and secret handling.

They automate the verification commands of RNF-02, RNF-05 and RNF-10.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "viajes_aventura"


def _python_files(layer):
    return [p for p in (SRC / layer).rglob("*.py")]


def _read(path):
    return path.read_text(encoding="utf-8")


def test_three_layers_exist():
    for layer in ("presentation", "business", "persistence"):
        assert (SRC / layer / "__init__.py").is_file(), layer


def test_presentation_does_not_touch_the_database():
    pattern = re.compile(r"^\s*(import|from)\s+(sqlite3|mysql|viajes_aventura\.persistence)", re.M)
    offenders = [str(p) for p in _python_files("presentation") if pattern.search(_read(p))]
    assert offenders == []


def test_business_does_not_use_print_or_input():
    pattern = re.compile(r"\b(print|input)\s*\(")
    offenders = [str(p) for p in _python_files("business") if pattern.search(_read(p))]
    assert offenders == []


def test_business_does_not_import_the_database_driver():
    pattern = re.compile(r"^\s*(import|from)\s+(sqlite3|mysql)", re.M)
    offenders = [str(p) for p in _python_files("business") if pattern.search(_read(p))]
    assert offenders == []


def test_only_persistence_imports_sqlite3():
    pattern = re.compile(r"^\s*(import|from)\s+sqlite3", re.M)
    offenders = [
        str(p)
        for p in SRC.rglob("*.py")
        if "persistence" not in p.parts and pattern.search(_read(p))
    ]
    assert offenders == []


def test_queries_are_not_built_with_string_formatting():
    """RNF-02: no execute() with f-strings, % formatting or concatenation."""
    pattern = re.compile(r"execute\w*\(\s*(f[\"']|[\"'][^\"']*[\"']\s*(%|\+))")
    offenders = [str(p) for p in SRC.rglob("*.py") if pattern.search(_read(p))]
    assert offenders == []


def test_env_file_is_ignored_but_example_is_versioned():
    gitignore = _read(ROOT / ".gitignore").splitlines()
    assert ".env" in gitignore
    assert "!.env.example" in gitignore
    assert (ROOT / ".env.example").is_file()


def test_no_hardcoded_passwords_in_source():
    pattern = re.compile(r"(password|passwd|secret)\w*\s*=\s*[\"'][^\"']+[\"']", re.I)
    offenders = [str(p) for p in SRC.rglob("*.py") if pattern.search(_read(p))]
    assert offenders == []
