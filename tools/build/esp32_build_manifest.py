#!/usr/bin/env python3
"""Create a deterministic SHA-256 manifest for an ESP32 Arduino build."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(build_dir: Path, sketch: Path, cli_version: str,
                   core_version: str, fqbn: str) -> dict:
    if not build_dir.is_dir():
        raise ValueError(f"build directory does not exist: {build_dir}")
    if not sketch.is_file():
        raise ValueError(f"sketch does not exist: {sketch}")
    files = []
    for path in sorted(build_dir.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"symlink is not permitted in build output: {path}")
        if path.is_file():
            files.append({
                "path": path.relative_to(build_dir).as_posix(),
                "size_bytes": path.stat().st_size,
                "sha256": sha256(path),
            })
    if not files:
        raise ValueError("build output directory contains no files")
    return {
        "schema": "infinity-automobiles-esp32-build-manifest-v1",
        "toolchain": {
            "arduino_cli": cli_version,
            "espressif_arduino_core": core_version,
            "fqbn": fqbn,
        },
        "source": {
            "path": sketch.as_posix(),
            "size_bytes": sketch.stat().st_size,
            "sha256": sha256(sketch),
        },
        "artifacts": files,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--sketch", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cli-version", required=True)
    parser.add_argument("--core-version", required=True)
    parser.add_argument("--fqbn", required=True)
    args = parser.parse_args()
    try:
        manifest = build_manifest(
            args.build_dir, args.sketch, args.cli_version,
            args.core_version, args.fqbn,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(f"Manifest written: {args.output}")
        print(f"Artifacts hashed: {len(manifest['artifacts'])}")
        return 0
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
