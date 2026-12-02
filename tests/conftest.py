from __future__ import annotations

import base64
import io
from pathlib import Path

import httpx
import numpy as np
import pytest
import soundfile as sf


@pytest.fixture
def wav_bytes() -> bytes:
    buffer = io.BytesIO()
    audio = np.linspace(-0.2, 0.2, 240, dtype=np.float32)
    sf.write(buffer, audio, 24_000, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


@pytest.fixture
def wav_b64(wav_bytes: bytes) -> str:
    return base64.b64encode(wav_bytes).decode("ascii")


@pytest.fixture
def reference_wav(tmp_path: Path, wav_bytes: bytes) -> Path:
    path = tmp_path / "reference.wav"
    path.write_bytes(wav_bytes)
    return path


class StubSpeechClient:
    def __init__(self, response: dict) -> None:
        self.response = response
        self.payloads: list[dict] = []
        self.closed = False

    def create_speech(self, payload: dict) -> dict:
        self.payloads.append(payload)
        return self.response

    def close(self) -> None:
        self.closed = True


def response_with_audio(wav_b64: str, *, model: str = "mimo-v2.5-tts") -> dict:
    return {
        "id": "completion-1",
        "model": model,
        "choices": [
            {
                "index": 0,
                "finish_reason": "stop",
                "message": {
                    "role": "assistant",
                    "content": "",
                    "audio": {
                        "id": "audio-1",
                        "data": wav_b64,
                        "expires_at": None,
                        "transcript": None,
                    },
                },
            }
        ],
        "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
    }


@pytest.fixture
def mock_transport_factory():
    def factory(handler):
        return httpx.MockTransport(handler)

    return factory
