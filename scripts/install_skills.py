#!/usr/bin/env python3
"""Copy CRM Workflows into any Agent Skills-compatible discovery directory."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        type=Path,
        required=True,
        help="Agent skill root, for example .agents/skills or ~/.agents/skills.",
    )
    parser.add_argument(
        "--skill",
        action="append",
        dest="skills",
        help="Install one named skill. Repeat to install several; omit to install all 36.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    available = {path.name: path for path in SOURCE.iterdir() if path.is_dir()}
    requested = sorted(set(args.skills or available))
    unknown = sorted(set(requested) - set(available))
    if unknown:
        raise SystemExit(f"Unknown skill(s): {', '.join(unknown)}")

    target = args.target.expanduser().resolve()
    collisions = [name for name in requested if (target / name).exists()]
    if collisions:
        raise SystemExit(
            "Refusing to overwrite existing skill directories: " + ", ".join(collisions)
        )
    target.mkdir(parents=True, exist_ok=True)
    for name in requested:
        shutil.copytree(available[name], target / name)
    print(f"Installed {len(requested)} CRM workflow skill(s) into {target}")


if __name__ == "__main__":
    main()
