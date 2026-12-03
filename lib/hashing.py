from hashlib import sha256
from pathlib import Path


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def manifest_errors(root, manifest, *, base=None):
    root = Path(root).resolve()
    manifest = Path(manifest)
    if not manifest.is_file():
        return [f"Thiếu danh mục SHA-256 {manifest.name}"]
    errors = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, sep, relative = line.partition("  ")
        target = (root / relative).resolve()
        if (not sep or not target.is_relative_to(root) or not target.is_file()
                or digest(target) != expected):
            errors.append(f"Sai SHA-256 hoặc thiếu tệp {relative}")
    if base and (not (root / manifest.name).is_file()
                 or digest(root / manifest.name) != digest(manifest)):
        errors.append(f"Danh mục {manifest.name} đã thay đổi")
    return errors
