"""Build an installable add-on using only the Python standard library."""
import json
from pathlib import Path
import re
import runpy
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def build(root=ROOT):
    addon = root / "addon"
    manifest = json.loads((addon / "manifest.json").read_text(encoding="utf-8"))
    package = manifest["package"]
    if not package.isidentifier():
        raise ValueError("Invalid add-on package name")
    core = addon / package
    if addon.is_symlink() or core.is_symlink():
        raise ValueError("Symlinked source directory")
    files = [addon / "__init__.py", core / "__init__.py", root / "LICENSE", root / "NOTICE"]
    files.extend(path for path in sorted(core.glob("*.py")) if path.name != "__init__.py")
    for path in files:
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or unsafe package file: {path}")

    version = runpy.run_path(str(core / "version.py"))["__version__"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Expected a stable major.minor.patch version")
    manifest["human_version"] = version
    output = root / "dist" / f"{package.replace('_', '-')}-{version}.ankiaddon"
    output.parent.mkdir(exist_ok=True)
    entries = {"manifest.json": json.dumps(manifest, sort_keys=True).encode()}
    for path in files:
        name = path.relative_to(addon).as_posix() if addon in path.parents else path.name
        entries[name] = path.read_bytes()

    with TemporaryDirectory(dir=output.parent) as folder:
        temp = Path(folder) / output.name
        with ZipFile(temp, "w") as archive:
            for name, data in sorted(entries.items()):
                # ZipInfo defaults to the ZIP epoch, independent of source mtimes.
                info = ZipInfo(name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED)
        temp.replace(output)
    return output


if __name__ == "__main__":
    print(build())
