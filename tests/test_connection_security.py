import pytest

from mimosynth import MimoClient
from mimosynth.connection_config import resolve_connection_settings
from mimosynth.exceptions import ConfigurationError


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:8000/v1",
        "http://127.0.0.1/v1",
        "http://[::1]/v1",
        "https://example.com/v1",
    ],
)
def test_secure_urls(url, tmp_path):
    assert (
        resolve_connection_settings(
            api_key="key", base_url=url, config_path=tmp_path / "missing", environ={}
        ).base_url
        == url
    )


def test_rejects_remote_http(tmp_path):
    with pytest.raises(ConfigurationError):
        resolve_connection_settings(
            api_key="key",
            base_url="http://example.com/v1",
            config_path=tmp_path / "missing",
            environ={},
        )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"connect_timeout": 0},
        {"read_timeout": True},
        {"max_retries": -1},
        {"max_retries": True},
        {"retry_backoff": -1},
        {"retry_backoff": float("nan")},
    ],
)
def test_client_rejects_invalid_tunables(kwargs):
    with pytest.raises(ValueError):
        MimoClient(api_key="key", **kwargs)
