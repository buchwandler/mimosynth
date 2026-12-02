import httpx
import pytest

from mimosynth import (
    AuthenticationError,
    BackendError,
    MimoClient,
    RateLimitError,
    ServiceUnavailableError,
    SynthesisInputTooLongError,
)


def _client(handler, *, retries=0, sleeps=None):
    sleeps = sleeps if sleeps is not None else []
    transport = httpx.MockTransport(handler)
    http = httpx.Client(transport=transport)
    return MimoClient(
        api_key="super-secret-key",
        http_client=http,
        max_retries=retries,
        retry_backoff=0.01,
        sleep=sleeps.append,
    ), http


def test_missing_api_key_is_configuration_error(monkeypatch) -> None:
    monkeypatch.delenv("MIMO_API_KEY", raising=False)
    with pytest.raises(AuthenticationError, match="MIMO_API_KEY"):
        MimoClient()


def test_list_models_uses_api_key_header() -> None:
    seen = {}

    def handler(request: httpx.Request):
        seen["path"] = request.url.path
        seen["key"] = request.headers.get("api-key")
        return httpx.Response(200, json={"object": "list", "data": [{"id": "mimo-v2.5-tts"}]})

    client, http = _client(handler)
    try:
        assert client.list_models() == ("mimo-v2.5-tts",)
        assert seen == {"path": "/v1/models", "key": "super-secret-key"}
    finally:
        client.close()
        http.close()


def test_retry_after_is_honored_for_429() -> None:
    calls = 0
    sleeps = []

    def handler(request: httpx.Request):
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(
                429, headers={"retry-after": "0.25"}, json={"error": {"message": "slow down"}}
            )
        return httpx.Response(200, json={"ok": True})

    client, http = _client(handler, retries=1, sleeps=sleeps)
    try:
        assert client.create_speech({"x": 1}) == {"ok": True}
        assert sleeps == [0.25]
    finally:
        http.close()


def test_final_429_is_typed() -> None:
    def handler(request: httpx.Request):
        return httpx.Response(429, json={"error": {"message": "rate limit"}})

    client, http = _client(handler)
    try:
        with pytest.raises(RateLimitError) as exc_info:
            client.create_speech({})
        assert "super-secret-key" not in str(exc_info.value)
    finally:
        http.close()


def test_authentication_error_redacts_secret() -> None:
    def handler(request: httpx.Request):
        return httpx.Response(401, json={"error": {"message": "bad key: super-secret-key"}})

    client, http = _client(handler)
    try:
        with pytest.raises(AuthenticationError) as exc_info:
            client.create_speech({})
        assert "super-secret-key" not in str(exc_info.value)
    finally:
        http.close()


def test_context_too_long_is_translated() -> None:
    def handler(request: httpx.Request):
        return httpx.Response(400, json={"error": {"message": "maximum context length exceeded"}})

    client, http = _client(handler)
    try:
        with pytest.raises(SynthesisInputTooLongError):
            client.create_speech({})
    finally:
        http.close()


def test_5xx_retries_then_raises() -> None:
    sleeps = []

    def handler(request: httpx.Request):
        return httpx.Response(503, json={"error": {"message": "busy"}})

    client, http = _client(handler, retries=2, sleeps=sleeps)
    try:
        with pytest.raises(ServiceUnavailableError):
            client.create_speech({})
        assert sleeps == [0.01, 0.02]
    finally:
        http.close()


def test_invalid_json_is_typed() -> None:
    def handler(request: httpx.Request):
        return httpx.Response(200, content=b"not-json")

    client, http = _client(handler)
    try:
        with pytest.raises(BackendError, match="invalid JSON"):
            client.create_speech({})
    finally:
        http.close()
