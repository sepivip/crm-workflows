#!/usr/bin/env python3
"""Inspect or export provider-neutral CRM workflow evaluation cases."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[1]
SUITE_PATH = ROOT / "evals" / "test-cases.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--group",
        choices=("behavioral", "routing", "incomplete", "safety", "non_trigger", "all"),
        default="all",
        help="Select one evaluation group (default: all).",
    )
    parser.add_argument("--skill", help="Filter cases to one skill name.")
    parser.add_argument(
        "--emit-jsonl",
        action="store_true",
        help="Emit self-contained cases as JSON Lines for an external agent harness.",
    )
    return parser.parse_args()


def load_suite() -> dict[str, Any]:
    return json.loads(SUITE_PATH.read_text(encoding="utf-8"))


def iter_cases(suite: dict[str, Any], group: str) -> Iterable[tuple[str, dict[str, Any]]]:
    groups = (
        ("behavioral", "routing", "incomplete", "safety", "non_trigger")
        if group == "all"
        else (group,)
    )
    for group_name in groups:
        for case in suite[group_name]:
            yield group_name, case


def expanded_case(group: str, case: dict[str, Any]) -> dict[str, Any]:
    result = {"group": group, **case}
    skill = case.get("skill")
    if isinstance(skill, str):
        skill_path = ROOT / "skills" / skill / "SKILL.md"
        result["skill_path"] = skill_path.relative_to(ROOT).as_posix()
        result["skill_instructions"] = skill_path.read_text(encoding="utf-8")
    fixture = case.get("fixture")
    if isinstance(fixture, str):
        result["fixture_data"] = json.loads((ROOT / fixture).read_text(encoding="utf-8"))
    return result


def main() -> None:
    args = parse_args()
    suite = load_suite()
    selected = [
        (group, case)
        for group, case in iter_cases(suite, args.group)
        if args.skill is None
        or case.get("skill") == args.skill
        or args.skill in case.get("must_not_activate", [])
    ]
    if args.skill and not selected:
        raise SystemExit(f"No cases found for skill: {args.skill}")
    if args.emit_jsonl:
        for group, case in selected:
            print(json.dumps(expanded_case(group, case), ensure_ascii=False))
        return
    counts: dict[str, int] = {}
    for group, _ in selected:
        counts[group] = counts.get(group, 0) + 1
    print(f"Evaluation catalog is readable: {len(selected)} cases")
    for group, count in counts.items():
        print(f"- {group}: {count}")
    print("Use --emit-jsonl to feed self-contained cases to an external agent harness.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, json.JSONDecodeError, KeyError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1) from error
