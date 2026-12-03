"""Small HTTP transport for the Xiaomi MiMo API."""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import httpx

from .connection_config import resolve_connection_settings
from .exceptions import (
    AuthenticationError,
    BackendError,
    BillingError,
    RateLimitError,
    ServiceUnavailableError,
    SynthesisInputTooLongError,
)

_RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}
_TOO_LONG_MARKERS = (
    "context length",
    "maximum context",
    "max context",
    "too long",
    "maximum token",
    "max token",
)


def _safe_error_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except Exception:
        return response.text[:500] or f"HTTP {response.status_code}"
    if isinstance(payload, Mapping):
        error = payload.get("error")
        if isinstance(error, Mapping):
            message = error.get("message")
            if isinstance(message, str) and message:
                return message[:1000]
        message = payload.get("message")
        if isinstance(message, str) and message:
            return message[:1000]
    return f"HTTP {response.status_code}"


def _request_id(response: httpx.Response) -> str | None:
    for key in ("x-request-id", "request-id", "x-mi-request-id"):
        value = response.headers.get(key)
        if value:
            return value
    return None


def _retry_after_seconds(response: httpx.Response) -> float | None:
    value = response.headers.get("retry-after")
    if value is None:
        return None
    try:
        seconds = float(value)
    except ValueError:
        return None
    return max(0.0, seconds)


class MimoClient:
    """Authenticated JSON client with bounded retry/backoff and safe errors."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        profile: str | None = None,
        config_path: str | Path | None = None,
        legacy_base_url: str | None = None,
        connect_timeout: float = 10.0,
        read_timeout: float = 120.0,
        max_retries: int = 3,
        retry_backoff: float = 0.5,
        http_client: httpx.Client | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        for name, value in (
            ("connect_timeout", connect_timeout),
            ("read_timeout", read_timeout),
            ("retry_backoff", retry_backoff),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or (value < 0 if name == "retry_backoff" else value <= 0)
            ):
                raise ValueError(f"Invalid {name}")
        if isinstance(max_retries, bool) or not isinstance(max_retries, int) or max_retries < 0:
            raise ValueError("Invalid max_retries")
        settings = resolve_connection_settings(
            api_key=api_key,
            base_url=base_url,
            profile=profile,
            config_path=config_path,
            legacy_base_url=legacy_base_url,
        )
        self._api_key = settings.api_key
        self.base_url = settings.base_url
        self.profile = settings.profile
        self.config_path = settings.config_path
        self.max_retries = max_retries
        self.retry_backoff = retry_backoff
        self._sleep = sleep
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(
            timeout=httpx.Timeout(read_timeout, connect=connect_timeout),
            headers={
                "api-key": self._api_key,
                "accept": "application/json",
                "content-type": "application/json",
            },
        )

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> MimoClient:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def list_models(self) -> tuple[str, ...]:
        payload = self._request_json("GET", "/models")
        data = payload.get("data")
        if not isinstance(data, list):
            raise BackendError("MiMo /models response is missing data[]", stage="decode")
        ids: list[str] = []
        for item in data:
            if isinstance(item, Mapping) and isinstance(item.get("id"), str):
                ids.append(item["id"])
        return tuple(ids)

    def create_speech(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        return self._request_json("POST", "/chat/completions", json=dict(payload))

    def _request_json(
        self,
        method: str,
        path: str,
        *,
        json: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        last_transport_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                # Explicit per-request auth also makes injected MockTransport clients behave
                # exactly like the internally-created client.
                response = self._client.request(
                    method,
                    url,
                    json=json,
                    headers={"api-key": self._api_key},
                )
            except (httpx.TimeoutException, httpx.NetworkError) as exc:
                last_transport_error = exc
                if attempt >= self.max_retries:
                    raise ServiceUnavailableError(
                        "MiMo request failed after retries",
                        stage="transport",
                        details={"error_type": type(exc).__name__},
                    ) from exc
                self._sleep(self.retry_backoff * (2**attempt))
                continue

            if 200 <= response.status_code < 300:
                try:
                    payload = response.json()
                except ValueError as exc:
                    raise BackendError(
                        "MiMo returned invalid JSON",
                        stage="decode",
                        status_code=response.status_code,
                        request_id=_request_id(response),
                    ) from exc
                if not isinstance(payload, dict):
                    raise BackendError(
                        "MiMo JSON response must be an object",
                        stage="decode",
                        status_code=response.status_code,
                        request_id=_request_id(response),
                    )
                return payload

            message = _safe_error_message(response).replace(self._api_key, "[redacted]")
            request_id = (_request_id(response) or "").replace(self._api_key, "[redacted]") or None
            lowered = message.lower()
            if response.status_code in {401, 403}:
                raise AuthenticationError(
                    "MiMo rejected the API credentials",
                    stage="transport",
                    status_code=response.status_code,
                    request_id=request_id,
                )
            if response.status_code == 402:
                raise BillingError(
                    message, stage="provider", status_code=402, request_id=request_id
                )
            if response.status_code == 400 and any(
                marker in lowered for marker in _TOO_LONG_MARKERS
            ):
                raise SynthesisInputTooLongError(
                    message,
                    stage="provider",
                    status_code=400,
                    request_id=request_id,
                )
            if response.status_code in _RETRYABLE_STATUS and attempt < self.max_retries:
                delay = _retry_after_seconds(response)
                if delay is None:
                    delay = self.retry_backoff * (2**attempt)
                self._sleep(delay)
                continue
            if response.status_code == 429:
                raise RateLimitError(
                    message,
                    stage="provider",
                    status_code=429,
                    request_id=request_id,
                )
            if response.status_code >= 500:
                raise ServiceUnavailableError(
                    message,
                    stage="provider",
                    status_code=response.status_code,
                    request_id=request_id,
                )
            raise BackendError(
                message,
                stage="provider",
                status_code=response.status_code,
                request_id=request_id,
            )

        raise ServiceUnavailableError(
            "MiMo request failed",
            stage="transport",
            details={
                "error_type": type(last_transport_error).__name__
                if last_transport_error is not None
                else "unknown"
            },
        )
