"""Persistent user connection profiles and local voice configuration."""

from __future__ import annotations

import os
import stat
import warnings
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

from .constants import API_KEY_ENV, BASE_URL_ENV, CONFIG_PATH_ENV, DEFAULT_BASE_URL, PROFILE_ENV
from .exceptions import AuthenticationError, ConfigurationError


@dataclass(frozen=True, slots=True)
class ConnectionSettings:
    api_key: str = field(repr=False)
    base_url: str
    profile: str | None = None
    config_path: Path | None = None


def default_config_path(*, environ: Mapping[str, str] | None = None) -> Path:
    env = os.environ if environ is None else environ
    if env.get(CONFIG_PATH_ENV):
        return Path(env[CONFIG_PATH_ENV]).expanduser()
    if os.name == "nt" and env.get("APPDATA"):
        return Path(env["APPDATA"]) / "mimosynth" / "config.toml"
    if env.get("XDG_CONFIG_HOME"):
        return Path(env["XDG_CONFIG_HOME"]) / "mimosynth" / "config.toml"
    return Path(env.get("HOME", str(Path.home()))) / ".config" / "mimosynth" / "config.toml"


def load_config_file(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        with path.open("rb") as handle:
            data = tomllib.load(handle)
    except (OSError, ValueError) as exc:
        raise ConfigurationError("Unable to read or parse mimosynth configuration") from exc
    if type(data.get("version", 1)) is not int or data.get("version", 1) != 1:
        raise ConfigurationError("Unsupported mimosynth config version")
    if "default_profile" in data and (
        not isinstance(data["default_profile"], str) or not data["default_profile"].strip()
    ):
        raise ConfigurationError("default_profile must be a non-empty string")
    profiles = data.get("profiles", {})
    if not isinstance(profiles, dict):
        raise ConfigurationError("profiles must be a TOML table")
    if (
        os.name == "posix"
        and any(isinstance(v, dict) and "api_key" in v for v in profiles.values())
        and stat.S_IMODE(path.stat().st_mode) & 0o077
    ):
        warnings.warn(
            "mimosynth configuration contains credentials and is accessible by group or others",
            UserWarning,
            stacklevel=2,
        )
    return data


def config_path_for(
    config_path: str | Path | None = None, *, environ: Mapping[str, str] | None = None
) -> Path:
    return (
        Path(config_path).expanduser()
        if config_path is not None
        else default_config_path(environ=environ)
    )


def resolve_connection_settings(
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    profile: str | None = None,
    config_path: str | Path | None = None,
    legacy_base_url: str | None = None,
    environ: Mapping[str, str] | None = None,
) -> ConnectionSettings:
    env = os.environ if environ is None else environ
    path = config_path_for(config_path, environ=env)
    data = load_config_file(path)
    selected = profile if profile is not None else env.get(PROFILE_ENV)
    if selected is None:
        selected = data.get("default_profile")
    profile_data = {}
    if selected is not None:
        if not isinstance(selected, str) or not selected.strip():
            raise ConfigurationError("profile must be a non-empty string")
        profile_data = data.get("profiles", {}).get(selected)
        if profile_data is None:
            raise ConfigurationError("Selected mimosynth profile does not exist")
        if not isinstance(profile_data, dict):
            raise ConfigurationError("Selected mimosynth profile must be a table")
    for setting in ("api_key", "base_url"):
        if setting in profile_data and (
            not isinstance(profile_data[setting], str) or not profile_data[setting].strip()
        ):
            raise ConfigurationError(f"Profile {setting} must be a non-empty string")
    key = api_key if api_key is not None else env.get(API_KEY_ENV)
    if key is None:
        key = profile_data.get("api_key")
    if not isinstance(key, str) or not key.strip():
        raise AuthenticationError(
            "MiMo API key is required; pass api_key=, set MIMO_API_KEY, or configure a profile",
            stage="configuration",
        )
    legacy = legacy_base_url if legacy_base_url != DEFAULT_BASE_URL else None
    url = (
        base_url
        if base_url is not None
        else legacy
        if legacy is not None
        else env.get(BASE_URL_ENV, profile_data.get("base_url", DEFAULT_BASE_URL))
    )
    if not isinstance(url, str) or not url.strip():
        raise ConfigurationError("MiMo base URL must be a non-empty string")
    url = url.strip().rstrip("/")
    parsed = urlparse(url)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise ConfigurationError(
            "MiMo base URL must be an HTTP(S) URL without credentials or query"
        )
    host = parsed.hostname.lower()
    if parsed.scheme == "http" and host not in {"localhost", "127.0.0.1", "::1"}:
        raise ConfigurationError("Remote MiMo base URLs must use HTTPS")
    key = key.strip()
    if (
        host.startswith("token-plan-")
        and host.endswith(".xiaomimimo.com")
        and key.startswith("sk-")
    ):
        raise ConfigurationError(
            "Token Plan endpoint requires a Token Plan credential, not a pay-as-you-go key"
        )
    if host == "api.xiaomimimo.com" and key.startswith(("tp-", "ttp-")):
        raise ConfigurationError(
            "Token Plan credential requires a Token Plan endpoint, not the pay-as-you-go endpoint"
        )
    return ConnectionSettings(key, url, selected, path if path.is_file() else None)
