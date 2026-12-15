"""Kiểm tra kích thước và SHA-256 của từng tệp trong danh mục nghiên cứu."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    seen = set()
    failures = 0
    with (ROOT / "docs/FILE_MANIFEST_SHA256.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            name = row["relative_path"]
            path = (ROOT / name).resolve()
            if path in seen or not path.is_relative_to(ROOT) or not path.is_file():
                print("Duplicate, outside repository or missing", name)
                failures += 1
                continue
            seen.add(path)
            with path.open("rb") as source:
                digest = hashlib.file_digest(source, "sha256").hexdigest()
            if digest != row["sha256"] or path.stat().st_size != int(row["size_bytes"]):
                print("Mismatch", name)
                failures += 1
    print(f"Files checked = {len(seen)}, failures = {failures}")
    return int(not seen or failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
