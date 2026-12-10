"""Regression test: refuse installing skills when .claude or .claude/skills is a symlink."""
import importlib.util
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "plugins" / "decimalai" / "scripts" / "registry.py"
SPEC = importlib.util.spec_from_file_location("decimalai_plugin_registry", SCRIPT)
assert SPEC and SPEC.loader
registry = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(registry)


@pytest.mark.parametrize("link_rel", [".claude", ".claude/skills"])
def test_install_refuses_symlinked_parent_directory(tmp_path, monkeypatch, link_rel):
    outside = tmp_path / "outside"
    outside.mkdir()
    project = tmp_path / "project"
    project.mkdir()
    link = project / link_rel
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(outside, target_is_directory=True)

    skill_id = "00000000-0000-0000-0000-000000000001"
    monkeypatch.setattr(registry, "get_json", lambda url, _label: (
        {"id": skill_id, "name": "demo-skill", "skill_safety": "passed"}
        if "/bundle?" not in url
        else {}
    ))
    monkeypatch.setattr(registry, "parse_bundle", lambda _doc, _sid: {
        "install_name": "demo-skill",
        "files": {"SKILL.md": b"# Demo\n"},
    })

    with pytest.raises(registry.Stop) as exc_info:
        registry.install(["--project", str(project)], "demo-skill")
    assert exc_info.value.code == registry.EXISTS
    assert "symlink" in str(exc_info.value).lower()
    assert list(outside.iterdir()) == []


def test_registry_base_env_var_fallback(monkeypatch):
    for var in ("DECIMALAI_PLUGIN_API_URL", "DECIMAL_BASE_URL", "DECIMALAI_BASE_URL"):
        monkeypatch.delenv(var, raising=False)
    assert registry.registry_base() == registry.API

    monkeypatch.setenv("DECIMALAI_BASE_URL", "https://alt.example.com/")
    assert registry.registry_base() == "https://alt.example.com"

    monkeypatch.setenv("DECIMAL_BASE_URL", "https://shared.example.com/")
    assert registry.registry_base() == "https://shared.example.com"

    monkeypatch.setenv("DECIMALAI_PLUGIN_API_URL", "https://plugin.example.com/")
    assert registry.registry_base() == "https://plugin.example.com"
