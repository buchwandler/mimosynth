import io
import tarfile
import zipfile

import pytest

from tools.check_release_artifacts import check


def artifacts(path, *, version="0.1.0", extra=None, typed=True):
    metadata = f"Name: mimosynth\nVersion: {version}\n\n".encode()
    with zipfile.ZipFile(path / f"mimosynth-{version}-py3-none-any.whl", "w") as wheel:
        wheel.writestr("mimosynth/__init__.py", "")
        if typed:
            wheel.writestr("mimosynth/py.typed", "")
        wheel.writestr("mimosynth-0.1.0.dist-info/METADATA", metadata)
        if extra:
            wheel.writestr(extra, "")
    with tarfile.open(path / f"mimosynth-{version}.tar.gz", "w:gz") as sdist:
        member = tarfile.TarInfo("mimosynth-0.1.0/PKG-INFO")
        member.size = len(metadata)
        sdist.addfile(member, io.BytesIO(metadata))


def test_release_artifacts(tmp_path):
    artifacts(tmp_path)
    check(tmp_path, "v0.1.0")
    with pytest.raises(ValueError):
        check(tmp_path, "")
    with pytest.raises(ValueError):
        check(tmp_path, "v0.2.0")
    (tmp_path / "extra.whl").touch()
    with pytest.raises(ValueError):
        check(tmp_path, "0.1.0")


def test_rejects_mismatched_filenames(tmp_path):
    artifacts(tmp_path)
    wheel = next(tmp_path.glob("*.whl"))
    renamed = tmp_path / "other-0.1.0-py3-none-any.whl"
    wheel.rename(renamed)
    with pytest.raises(ValueError, match="wheel filename"):
        check(tmp_path, "0.1.0")
    renamed.rename(wheel)
    sdist = next(tmp_path.glob("*.tar.gz"))
    sdist.rename(tmp_path / "other-0.1.0.tar.gz")
    with pytest.raises(ValueError, match="sdist filename"):
        check(tmp_path, "0.1.0")


@pytest.mark.parametrize(
    "options", [{"typed": False}, {"extra": "tests/test_secret.py"}, {"extra": "config.toml"}]
)
def test_rejects_bad_wheels(tmp_path, options):
    artifacts(tmp_path, **options)
    with pytest.raises(ValueError):
        check(tmp_path, "0.1.0")
