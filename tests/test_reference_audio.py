import base64
from pathlib import Path

import pytest

from mimosynth import InvalidVoiceError, ReferenceAudio
from mimosynth.constants import MAX_REFERENCE_BASE64_BYTES


def test_reference_audio_builds_data_url(reference_wav: Path) -> None:
    ref = ReferenceAudio(reference_wav)
    url = ref.data_url()
    assert url.startswith("data:audio/wav;base64,")
    payload = url.split(",", 1)[1]
    assert base64.b64decode(payload) == reference_wav.read_bytes()
    assert len(ref.fingerprint) == 64


def test_reference_audio_rejects_unsupported_format(tmp_path: Path) -> None:
    path = tmp_path / "voice.flac"
    path.write_bytes(b"not really flac")
    with pytest.raises(InvalidVoiceError):
        ReferenceAudio(path)


@pytest.mark.parametrize(
    ("raw_size", "encoded_size"),
    [(7_499_997, 9_999_996), (7_500_000, MAX_REFERENCE_BASE64_BYTES)],
)
def test_reference_audio_accepts_encoded_limit_boundary(
    tmp_path: Path, raw_size: int, encoded_size: int
) -> None:
    path = tmp_path / "voice.mp3"
    with path.open("wb") as handle:
        handle.truncate(raw_size)

    payload = ReferenceAudio(path).data_url().split(",", 1)[1]
    assert len(payload) == encoded_size


def test_reference_audio_rejects_encoded_payload_above_limit(tmp_path: Path) -> None:
    path = tmp_path / "voice.mp3"
    with path.open("wb") as handle:
        handle.truncate(7_500_001)

    with pytest.raises(InvalidVoiceError, match="10 MB"):
        ReferenceAudio(path).data_url()
