"""Reference-audio handling for MiMo voice cloning."""

from __future__ import annotations

import base64
import hashlib
from dataclasses import dataclass
from pathlib import Path

from .constants import MAX_REFERENCE_BASE64_BYTES
from .exceptions import InvalidVoiceError

_MIME_BY_SUFFIX = {
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
}


@dataclass(frozen=True, slots=True)
class ReferenceAudio:
    """A validated local WAV/MP3 reference for voice cloning."""

    path: Path

    def __post_init__(self) -> None:
        path = Path(self.path).expanduser().resolve()
        if not path.is_file():
            raise InvalidVoiceError(f"reference audio does not exist: {path}")
        suffix = path.suffix.lower()
        if suffix not in _MIME_BY_SUFFIX:
            raise InvalidVoiceError("reference audio must be .wav or .mp3")
        object.__setattr__(self, "path", path)

    @property
    def mime_type(self) -> str:
        return _MIME_BY_SUFFIX[self.path.suffix.lower()]

    @property
    def fingerprint(self) -> str:
        digest = hashlib.sha256()
        with self.path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def data_url(self) -> str:
        encoded = base64.b64encode(self.path.read_bytes())
        if len(encoded) > MAX_REFERENCE_BASE64_BYTES:
            raise InvalidVoiceError(
                "reference audio exceeds MiMo's 10 MB Base64 payload limit",
                details={
                    "base64_bytes": len(encoded),
                    "maximum_base64_bytes": MAX_REFERENCE_BASE64_BYTES,
                },
            )
        return f"data:{self.mime_type};base64,{encoded.decode('ascii')}"
