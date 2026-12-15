"""Check built artifacts before publishing, or locally without a tag."""
from email.parser import BytesParser
import json
from pathlib import Path
import sys
from zipfile import ZipFile


def verify(dist, tag=None):
    addon, = dist.glob("*.ankiaddon")
    wheel, = dist.glob("*.whl")
    with ZipFile(addon) as archive:
        version = json.loads(archive.read("manifest.json"))["human_version"]
        if archive.testzip() or not {"__init__.py", "LICENSE", "NOTICE"} <= set(archive.namelist()):
            raise ValueError("Incomplete add-on archive")
    with ZipFile(wheel) as archive:
        metadata, = [n for n in archive.namelist() if n.endswith(".dist-info/METADATA")]
        if archive.testzip() or BytesParser().parsebytes(archive.read(metadata))["Version"] != version:
            raise ValueError("Invalid wheel or version mismatch")
    if tag is not None and tag != f"v{version}":
        raise ValueError(f"Expected tag v{version}, got {tag}")
    print(f"Verified {addon.name} and {wheel.name}")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1] / "dist", *sys.argv[1:])
