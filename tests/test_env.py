from hashlib import sha256
from importlib.metadata import version
import re
import sys

from lib.db import database
from lib.hashing import manifest_errors
from lib.paths import ROOT
from run import expected_versions


def test_versions_pinned():
    for name, pin in expected_versions(ROOT).items():
        assert version(name) == pin, f"Gói {name} phải dùng phiên bản {pin}"


def test_python_version():
    assert (3, 11) <= sys.version_info[:2] < (3, 14), "Dùng Python trong dải hỗ trợ"


def test_data_hashes():
    assert not manifest_errors(ROOT, ROOT / "data/SHA256SUMS"), "Dữ liệu phải khớp SHA-256"


def test_duckdb_select_one():
    with database() as con:
        assert con.execute("SELECT 1").fetchone() == (1,), "Không đọc được kết quả SELECT 1"


def test_work_dir_writable(tmp_path):
    target = tmp_path / "probe"
    target.write_bytes(b"ok")
    assert target.read_bytes() == b"ok", "Cần quyền ghi workspace"


def test_vendored_shared_headers():
    for name in ("orders_gen", "runevent", "llm_client"):
        header, body = (ROOT / "lib" / f"{name}.py").read_bytes().split(b"\n", 1)
        match = re.fullmatch(rb"# vendored from _shared/\S+ v1\.0\.0 sha256=([a-f0-9]{64})", header)
        assert match and match[1].decode() == sha256(body).hexdigest(), f"Sai SHA-256 của {name}"
