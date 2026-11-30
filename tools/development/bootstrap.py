"""Development bootstrap instructions."""

from __future__ import annotations

import subprocess


def main() -> int:
    return subprocess.call(["uv", "sync", "--all-packages", "--all-groups"])


if __name__ == "__main__":
    raise SystemExit(main())
