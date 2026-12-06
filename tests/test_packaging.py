from pathlib import Path

import mimosynth


def test_flat_layout_and_dynamic_versioning() -> None:
    root = Path(__file__).resolve().parents[1]
    pyproject = (root / "pyproject.toml").read_text(encoding="utf-8")
    assert not (root / "src").exists()
    assert 'where = ["."]' in pyproject
    assert 'dynamic = ["version"]' in pyproject
    assert "[tool.setuptools_scm]" in pyproject
    assert 'write_to = "mimosynth/_version.py"' in pyproject
    assert 'fallback_version = "0.1.0"' in pyproject


def test_source_tree_has_fallback_version() -> None:
    assert mimosynth.__version__


def test_typed_marker_exists() -> None:
    root = Path(__file__).resolve().parents[1]
    assert (root / "mimosynth" / "py.typed").is_file()
