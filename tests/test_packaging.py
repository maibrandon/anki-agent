import json
from pathlib import Path
import shutil
from zipfile import ZipFile

import pytest

from scripts.package_addon import build
from scripts.verify_release import verify


@pytest.fixture
def project(tmp_path):
    root = Path(__file__).resolve().parents[1]
    shutil.copytree(root / "addon", tmp_path / "addon", ignore=shutil.ignore_patterns("user_files"))
    for name in ("LICENSE", "NOTICE"):
        shutil.copy(root / name, tmp_path)
    return tmp_path


def test_reproducible_and_scoped(project):
    source = project / "addon"
    (source / "user_files").mkdir()
    (source / "user_files/secret.py").write_text("private")
    (source / "debug.py").write_text("private")
    (source / "anki_agent/version.py").write_text('__version__ = "9.8.7"')
    path = build(project)
    first = path.read_bytes()
    assert build(project).read_bytes() == first
    assert path.name == "anki-agent-9.8.7.ankiaddon"
    with ZipFile(path) as archive:
        assert json.loads(archive.read("manifest.json"))["human_version"] == "9.8.7"
        assert all(info.date_time == (1980, 1, 1, 0, 0, 0) for info in archive.infolist())
        assert all(b"private" != archive.read(n) for n in archive.namelist())
    with ZipFile(path.parent / "example.whl", "w") as wheel:
        wheel.writestr("example.dist-info/METADATA", "Version: 9.8.7\n")
    verify(path.parent, "v9.8.7")
    with pytest.raises(ValueError, match="Expected tag"):
        verify(path.parent, "v9.8.6")


def test_reject_symlink(project):
    (project / "addon/anki_agent/debug.py").symlink_to(project / "LICENSE")
    with pytest.raises(ValueError, match="unsafe"):
        build(project)
