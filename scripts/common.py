#!/usr/bin/env python3
"""Shared, stdlib-only helpers for the V0.5 batch closeout package."""
from __future__ import annotations

import hashlib
import json
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED_DIR_NAMES = {"__pycache__", ".git"}
EXCLUDED_NAMES = {".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def workspace_from_arg(value=None):
    """Resolve one workspace per invocation, without package-local fallbacks."""
    raw = value or os.environ.get("CHENGFO_WORKSPACE") or "/Users/ray/Documents"
    path = Path(raw).expanduser().resolve()
    if not path.is_dir():
        raise ValueError(f"workspace is not a directory: {path}")
    return path


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def is_included_file(path, root=None):
    """Exclude only runtime caches and Finder metadata from byte snapshots."""
    p = Path(path)
    root = Path(root) if root is not None else p
    try:
        rel_parts = p.relative_to(root).parts
    except ValueError:
        rel_parts = p.parts
    if any(part in EXCLUDED_DIR_NAMES for part in rel_parts):
        return False
    if p.name in EXCLUDED_NAMES or p.name.startswith("._"):
        return False
    if p.suffix in EXCLUDED_SUFFIXES:
        return False
    return p.is_file() and not p.is_symlink()


def tree_snapshot(root):
    """Deterministic measurement of an existing source directory."""
    root = Path(root)
    rows = []
    for path in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()):
        if not is_included_file(path, root):
            continue
        rel = path.relative_to(root).as_posix()
        rows.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    canonical = "".join(f"{r['path']}\t{r['bytes']}\t{r['sha256']}\n" for r in rows)
    return {
        "tree_sha256": sha256_bytes(canonical.encode("utf-8")),
        "file_count": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "files": rows,
    }


def archive_snapshot(zip_path):
    """Measure a ZIP without extracting it or modifying it."""
    zip_path = Path(zip_path)
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        names = [i.filename for i in infos]
        return {
            "zip_bytes": zip_path.stat().st_size,
            "zip_sha256": sha256_file(zip_path),
            "zip_member_count": len(infos),
            "zip_file_member_count": sum(not i.is_dir() for i in infos),
            "zip_directory_member_count": sum(i.is_dir() for i in infos),
            "zip_crc_ok": zf.testzip() is None,
            "zip_duplicate_names": len(names) - len(set(names)),
        }


def tree_digest_from_rows(rows):
    canonical = "".join(f"{r['path']}\t{r['bytes']}\t{r['sha256']}\n" for r in rows)
    return sha256_bytes(canonical.encode("utf-8"))


def static_files(root=None):
    root = Path(root) if root is not None else ROOT
    # PUBLIC-BETA-RELEASE.md is linked from the public README and from
    # generated reports, so it must ship with the package instead of living
    # only on the author's machine.
    out = ["README.md", "CHANGELOG.md", "PUBLIC-BETA-RELEASE.md", "chengfo.py"]
    for folder in ("data", "docs", "scripts", "tests"):
        for p in (root / folder).rglob("*"):
            if is_included_file(p, root):
                rel = p.relative_to(root).as_posix()
                # The manifest cannot include itself. Runtime results under results/
                # are deliberately outside this static-file set for the same reason.
                if rel != "data/manifest.json":
                    out.append(rel)
    return sorted(out)
