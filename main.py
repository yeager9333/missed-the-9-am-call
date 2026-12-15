#!/usr/bin/env python3
"""Publish this entry's one line to the grader's output folder.

The excuse lives in entry.txt next to this script. A run copies those
exact bytes to entry.txt inside the directory named by the
MAKEFUN_OUTPUT_DIR environment variable, then reads the copy back and
compares it byte for byte so a mangled write can never pass quietly.
"""

import os
import stat
import sys
from pathlib import Path

ENTRY_NAME = "entry.txt"
OUTPUT_ENV_VAR = "MAKEFUN_OUTPUT_DIR"


def fail(message: str) -> "SystemExit":
    """Build the error used for every refusal this script makes."""
    return SystemExit(f"missed-the-9-am-call: {message}")


def source_path() -> Path:
    """Locate entry.txt beside this file, wherever it is run from."""
    return Path(__file__).resolve().parent / ENTRY_NAME


def destination_dir() -> Path:
    """Read and validate the output directory from the environment."""
    raw = os.environ.get(OUTPUT_ENV_VAR, "").strip()
    if not raw:
        raise fail(f"{OUTPUT_ENV_VAR} is not set; nowhere to write {ENTRY_NAME}")
    return Path(raw).expanduser()


def read_entry(path: Path) -> bytes:
    """Load the entry line, refusing anything that is not one line."""
    if not path.is_file():
        raise fail(f"missing {path}; the entry line ships beside main.py")
    data = path.read_bytes()
    if not data.strip():
        raise fail(f"{path} is empty; there is no excuse to publish")
    if len(data.strip().splitlines()) != 1:
        raise fail(f"{path} must hold exactly one line of text")
    return data


def publish(data: bytes, folder: Path) -> Path:
    """Write the bytes into folder and prove the copy is identical."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise fail(f"cannot create output directory {folder}: {exc}") from exc
    if not folder.is_dir():
        raise fail(f"output path {folder} exists but is not a directory")

    target = folder / ENTRY_NAME
    try:
        target.write_bytes(data)
        os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        written = target.read_bytes()
    except OSError as exc:
        raise fail(f"cannot write {target}: {exc}") from exc

    if written != data:
        raise fail(
            f"copy check failed: {target} holds {len(written)} bytes, "
            f"the entry holds {len(data)}; refusing to pass it off"
        )
    return target


def main() -> int:
    data = read_entry(source_path())
    target = publish(data, destination_dir())
    print(f"wrote {len(data)} bytes to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
