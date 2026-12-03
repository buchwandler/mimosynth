"""Validate built distributions against the release tag without importing them."""

from __future__ import annotations

import os
import sys
import tarfile
import zipfile
from email.parser import BytesParser
from pathlib import Path, PurePosixPath


def check(dist: Path, tag: str) -> None:
    if not tag:
        raise ValueError("RELEASE_TAG is required")
    version = tag.removeprefix("v")
    files = sorted(dist.iterdir())
    wheels = [p for p in files if p.name.endswith(".whl")]
    sdists = [p for p in files if p.name.endswith(".tar.gz")]
    if len(files) != 2 or len(wheels) != 1 or len(sdists) != 1:
        raise ValueError("expected exactly one wheel and one sdist")
    wheel_parts = wheels[0].name.removesuffix(".whl").split("-")
    if len(wheel_parts) not in (5, 6) or wheel_parts[:2] != [
        "mimosynth",
        version.replace("-", "_"),
    ]:
        raise ValueError("wheel filename does not match release tag")
    if sdists[0].name != f"mimosynth-{version}.tar.gz":
        raise ValueError("sdist filename does not match release tag")

    def metadata(data: bytes) -> None:
        message = BytesParser().parsebytes(data)
        if message.get("Name") != "mimosynth" or message.get("Version") != version:
            raise ValueError("distribution metadata does not match release tag")

    with zipfile.ZipFile(wheels[0]) as wheel:
        names = wheel.namelist()
        entries = [name for name in names if name.endswith(".dist-info/METADATA")]
        if len(entries) != 1:
            raise ValueError("wheel metadata missing or ambiguous")
        metadata(wheel.read(entries[0]))
        if "mimosynth/__init__.py" not in names or "mimosynth/py.typed" not in names:
            raise ValueError("wheel package or py.typed missing")
        for name in names:
            parts = PurePosixPath(name).parts
            if any(
                part.lower() in {"tests", "test", ".env", ".git", "config.toml"} for part in parts
            ) or any(part.lower().startswith(("context_", "secret")) for part in parts):
                raise ValueError(f"unexpected wheel content: {name}")
    with tarfile.open(sdists[0], "r:gz") as sdist:
        entries = [
            m
            for m in sdist.getmembers()
            if len(PurePosixPath(m.name).parts) == 2 and m.name.endswith("/PKG-INFO")
        ]
        if len(entries) != 1 or not entries[0].isfile():
            raise ValueError("sdist metadata missing or ambiguous")
        stream = sdist.extractfile(entries[0])
        if stream is None:
            raise ValueError("sdist metadata unreadable")
        metadata(stream.read())


def main() -> int:
    try:
        check(Path("dist"), os.environ.get("RELEASE_TAG", ""))
    except (ValueError, OSError, tarfile.TarError, zipfile.BadZipFile) as exc:
        print(f"Release artifact validation failed: {exc}", file=sys.stderr)
        return 1
    print("Release artifacts validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
