from pathlib import Path

import pytest

from mimosynth.connection_config import default_config_path, resolve_connection_settings
from mimosynth.exceptions import ConfigurationError


def test_profile_precedence_and_redaction(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text(
        'version = 1\ndefault_profile = "eu"\n[profiles.eu]\nbase_url = "https://token-plan-ams.xiaomimimo.com/v1/"\napi_key = "tp-secret"\n'
    )
    path.chmod(0o600)
    settings = resolve_connection_settings(config_path=path, environ={})
    assert settings.api_key == "tp-secret"
    assert settings.base_url == "https://token-plan-ams.xiaomimimo.com/v1"
    assert "tp-secret" not in repr(settings)
    override = resolve_connection_settings(
        config_path=path,
        api_key="explicit",
        base_url="https://explicit.test/",
        environ={"MIMO_API_KEY": "env", "MIMO_BASE_URL": "https://env.test"},
    )
    assert (override.api_key, override.base_url) == ("explicit", "https://explicit.test")
    legacy = resolve_connection_settings(
        config_path=path,
        legacy_base_url="https://legacy.test/",
        environ={"MIMO_API_KEY": "env", "MIMO_BASE_URL": "https://env.test"},
    )
    assert (legacy.api_key, legacy.base_url) == ("env", "https://legacy.test")


def test_paths_and_invalid_config(tmp_path: Path) -> None:
    assert (
        default_config_path(environ={"XDG_CONFIG_HOME": str(tmp_path)})
        == tmp_path / "mimosynth/config.toml"
    )
    path = tmp_path / "config.toml"
    path.write_text("version = 2\n")
    with pytest.raises(ConfigurationError):
        resolve_connection_settings(config_path=path, api_key="key", environ={})
    with pytest.raises(ConfigurationError):
        resolve_connection_settings(
            config_path=tmp_path / "missing", api_key="tp-secret", environ={}
        )


def test_profile_selection_and_environment(tmp_path: Path) -> None:
    path = tmp_path / "profiles.toml"
    path.write_text(
        '[profiles.a]\napi_key="a"\nbase_url="https://a.test/"\n[profiles.b]\napi_key="b"\nbase_url="https://b.test/"\n'
    )
    path.chmod(0o600)
    env = {"MIMOSYNTH_CONFIG": str(path), "MIMO_PROFILE": "a", "MIMO_BASE_URL": "https://env.test/"}
    assert resolve_connection_settings(environ=env).base_url == "https://env.test"
    selected = resolve_connection_settings(profile="b", environ=env)
    assert selected.api_key == "b"
    assert selected.profile == "b"
    with pytest.raises(ConfigurationError):
        resolve_connection_settings(profile="missing", environ=env)


@pytest.mark.parametrize(
    "content",
    [
        'profiles="bad"',
        'default_profile="a"\n[profiles.a]\napi_key=""',
        'default_profile="a"\n[profiles.a]\nbase_url=""',
        'default_profile="a"\nprofiles.a="bad"',
        "version = [",
    ],
)
def test_malformed_config(tmp_path: Path, content: str) -> None:
    path = tmp_path / "config.toml"
    path.write_text(content)
    path.chmod(0o600)
    with pytest.raises(ConfigurationError):
        resolve_connection_settings(config_path=path, api_key="secret", environ={})


def test_permission_warning(tmp_path: Path) -> None:
    import os

    if os.name != "posix":
        pytest.skip("POSIX permissions only")
    path = tmp_path / "config.toml"
    path.write_text('[profiles.a]\napi_key="secret"\n')
    path.chmod(0o644)
    with pytest.warns(UserWarning, match="accessible"):
        resolve_connection_settings(config_path=path, api_key="key", environ={})
