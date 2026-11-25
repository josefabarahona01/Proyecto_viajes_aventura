"""Verifica la separación por capas (RNF-10) leyendo el código fuente."""
import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src" / "viajes"


def imported_modules(text):
    """Nombres de módulos importados (se ignoran docstrings y comentarios)."""
    modules = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            modules.add(("." * node.level) + (node.module or ""))
    return modules


def sources(folder):
    return {p: p.read_text(encoding="utf-8") for p in (SRC / folder).glob("*.py")}


def test_presentation_does_not_touch_database_or_persistence():
    for path, text in sources("presentation").items():
        modules = imported_modules(text)
        assert not {"sqlite3", "pymysql"} & modules, path
        assert not any("persistence" in m for m in modules), path


def test_service_layer_does_not_print_ask_input_or_use_database_drivers():
    for path, text in sources("service").items():
        assert "print(" not in text and "input(" not in text, path
        assert not {"sqlite3", "pymysql"} & imported_modules(text), path


def test_domain_has_no_outer_layer_dependencies():
    for path, text in sources("domain").items():
        for module in imported_modules(text):
            assert not any(w in module for w in ("persistence", "service", "presentation", "sqlite3", "pymysql")), (path, module)
        assert "print(" not in text, path


def test_sql_only_lives_in_persistence():
    for folder in ("domain", "service", "presentation"):
        for path, text in sources(folder).items():
            assert "SELECT " not in text and "INSERT INTO" not in text, path


def test_no_hardcoded_passwords_in_source():
    for path in SRC.rglob("*.py"):
        text = path.read_text(encoding="utf-8").lower()
        assert 'password="' not in text and "password='" not in text, path


def test_env_file_is_ignored_but_example_is_versioned():
    root = SRC.parents[1]
    assert ".env" in (root / ".gitignore").read_text().splitlines()
    assert (root / ".env.example").exists()


def test_both_engines_define_the_same_tables():
    import re
    root = SRC.parents[1] / "sql"
    pattern = re.compile(r"CREATE TABLE IF NOT EXISTS (\w+)")
    sqlite = pattern.findall((root / "sqlite" / "schema.sql").read_text(encoding="utf-8"))
    mysql = pattern.findall((root / "mysql" / "schema.sql").read_text(encoding="utf-8"))
    assert sqlite == mysql and len(sqlite) == 9
