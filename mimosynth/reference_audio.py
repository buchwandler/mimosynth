"""Reference-audio handling for MiMo voice cloning."""

from __future__ import annotations

import base64
import hashlib
from dataclasses import dataclass
from pathlib import Path

import soundfile as sf

from .connection_config import config_path_for, load_config_file
from .constants import MAX_REFERENCE_BASE64_BYTES
from .exceptions import ConfigurationError, InvalidVoiceError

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
        if path.stat().st_size == 0:
            raise InvalidVoiceError("reference audio must not be empty")
        if suffix == ".wav":
            try:
                sf.info(path)
            except (RuntimeError, ValueError) as exc:
                raise InvalidVoiceError("reference WAV audio is invalid") from exc
        object.__setattr__(self, "path", path)

    @classmethod
    def from_config(cls, name: str, *, config_path: str | Path | None = None) -> ReferenceAudio:
        """Resolve a named local clone from the user configuration."""
        path = config_path_for(config_path)
        data = load_config_file(path)
        voices = data.get("voices", {})
        if not isinstance(voices, dict):
            raise ConfigurationError("voices must be a TOML table")
        entry = voices.get(name)
        if (
            not isinstance(entry, dict)
            or entry.get("type") != "clone"
            or not isinstance(entry.get("path"), str)
            or not entry["path"].strip()
        ):
            raise InvalidVoiceError("unknown or invalid local clone alias")
        reference = Path(entry["path"]).expanduser()
        if not reference.is_absolute():
            reference = path.parent / reference
        return cls(reference)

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
        estimated_size = 4 * ((self.path.stat().st_size + 2) // 3)
        if estimated_size > MAX_REFERENCE_BASE64_BYTES:
            raise InvalidVoiceError("reference audio exceeds MiMo's 10 MB Base64 payload limit")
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
