#!/usr/bin/env python3
"""Validate the generated CRM skill catalog, packaging, and evaluation suite."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

try:
    from skills_ref import to_prompt as agent_skills_prompt
    from skills_ref import validate as validate_agent_skill
except ImportError as error:  # pragma: no cover - exercised by a clean environment
    raise SystemExit(
        "Missing development dependency. Run: python -m pip install -r requirements-dev.txt"
    ) from error


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
EXPECTED_SKILL_COUNT = 36
REQUIRED_SECTIONS = (
    "## Outcome",
    "## CRM-neutral operating contract",
    "## Workflow",
    "## Analysis rules",
    "## Required output",
    "## Actions and boundaries",
)
EXPECTED_EVAL_GROUPS = ("behavioral", "routing", "incomplete", "safety", "non_trigger")
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
SENSITIVE_PATTERNS = (
    re.compile(r"gh[oprs]_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_json(relative_path: str) -> dict[str, Any]:
    path = ROOT / relative_path
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"missing {relative_path}")
    except json.JSONDecodeError as error:
        fail(f"invalid JSON in {relative_path}: {error}")
    if not isinstance(value, dict):
        fail(f"{relative_path} must contain a JSON object")
    return value


def split_skill(text: str, path: Path) -> tuple[dict[str, Any], str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not match:
        fail(f"invalid YAML frontmatter in {path.relative_to(ROOT)}")
    try:
        metadata = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        fail(f"invalid YAML in {path.relative_to(ROOT)}: {error}")
    if not isinstance(metadata, dict):
        fail(f"frontmatter in {path.relative_to(ROOT)} must be a mapping")
    return metadata, text[match.end() :]


def require_string(mapping: dict[str, Any], key: str, source: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        fail(f"{source}.{key} must be a non-empty string")
    return value.strip()


def validate_manifests() -> str:
    codex = load_json(".codex-plugin/plugin.json")
    plugin_name = require_string(codex, "name", ".codex-plugin/plugin.json")
    version = require_string(codex, "version", ".codex-plugin/plugin.json")
    if not SEMVER.fullmatch(version):
        fail(".codex-plugin/plugin.json version must use strict semver")
    if codex.get("skills") != "./skills/":
        fail(".codex-plugin/plugin.json must point skills to ./skills/")
    author = codex.get("author")
    if not isinstance(author, dict) or author.get("name") == "CRM Skills Team":
        fail(".codex-plugin/plugin.json must contain the real project author")
    interface = codex.get("interface")
    if not isinstance(interface, dict):
        fail(".codex-plugin/plugin.json.interface must be an object")
    for asset_key in ("composerIcon", "logo"):
        asset = require_string(interface, asset_key, ".codex-plugin/plugin.json.interface")
        if not (ROOT / asset).is_file():
            fail(f"missing interface asset: {asset}")

    claude = load_json(".claude-plugin/plugin.json")
    claude_marketplace = load_json(".claude-plugin/marketplace.json")
    gemini = load_json("gemini-extension.json")
    marketplace = load_json(".agents/plugins/marketplace.json")
    for source, manifest in (
        (".claude-plugin/plugin.json", claude),
        ("gemini-extension.json", gemini),
    ):
        if require_string(manifest, "name", source) != plugin_name:
            fail(f"{source} name must match {plugin_name}")
        if require_string(manifest, "version", source) != version:
            fail(f"{source} version must match {version}")
        require_string(manifest, "description", source)
    plugins = marketplace.get("plugins")
    if not isinstance(plugins, list) or len(plugins) != 1:
        fail(".agents/plugins/marketplace.json must list exactly one plugin")
    if plugins[0].get("name") != plugin_name:
        fail("marketplace plugin name must match the plugin manifest")
    claude_plugins = claude_marketplace.get("plugins")
    if not isinstance(claude_plugins, list) or len(claude_plugins) != 1:
        fail(".claude-plugin/marketplace.json must list exactly one plugin")
    if claude_plugins[0].get("name") != plugin_name:
        fail("Claude marketplace plugin name must match the plugin manifest")
    if claude_plugins[0].get("version") != version:
        fail("Claude marketplace plugin version must match the plugin manifest")
    return plugin_name


def validate_skills(plugin_name: str) -> set[str]:
    dirs = sorted(path for path in SKILLS.iterdir() if path.is_dir())
    if len(dirs) != EXPECTED_SKILL_COUNT:
        fail(f"expected {EXPECTED_SKILL_COUNT} skill directories, found {len(dirs)}")

    names: set[str] = set()
    for path in dirs:
        standard_errors = validate_agent_skill(path)
        if standard_errors:
            fail(f"{path.name} violates Agent Skills: {'; '.join(standard_errors)}")

        skill_path = path / "SKILL.md"
        text = skill_path.read_text(encoding="utf-8")
        metadata, body = split_skill(text, skill_path)
        name = require_string(metadata, "name", f"skills/{path.name}/SKILL.md")
        description = require_string(metadata, "description", f"skills/{path.name}/SKILL.md")
        if name != path.name:
            fail(f"name-folder mismatch: {name} != {path.name}")
        if name in names:
            fail(f"duplicate skill name: {name}")
        names.add(name)
        if len(f"{plugin_name}:{name}") > 64:
            fail(f"qualified identity is too long: {plugin_name}:{name}")
        if len(description) > 1024:
            fail(f"{name} description exceeds 1024 characters")
        for section in REQUIRED_SECTIONS:
            if section not in body:
                fail(f"{name} is missing {section}")

        lowered = text.lower()
        if "salesforce" in lowered or "sfdc" in lowered:
            fail(f"{name} contains provider-specific wording")
        if "[todo" in lowered or "todo:" in lowered:
            fail(f"{name} contains an unfinished placeholder")
        if name == "draft-outreach" and "sensitive" not in lowered:
            fail("draft-outreach must include an explicit sensitive-data boundary")
        for pattern in SENSITIVE_PATTERNS:
            if pattern.search(text):
                fail(f"{name} appears to contain a credential")

        openai_path = path / "agents" / "openai.yaml"
        try:
            openai = yaml.safe_load(openai_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            fail(f"{name} is missing agents/openai.yaml")
        except yaml.YAMLError as error:
            fail(f"{name} has invalid agents/openai.yaml: {error}")
        if not isinstance(openai, dict) or not isinstance(openai.get("interface"), dict):
            fail(f"{name} agents/openai.yaml must contain interface metadata")
        skill_ui = openai["interface"]
        require_string(skill_ui, "display_name", f"{name}/agents/openai.yaml.interface")
        short = require_string(skill_ui, "short_description", f"{name}/agents/openai.yaml.interface")
        if not 25 <= len(short) <= 64:
            fail(f"{name} short_description must be 25-64 characters")
        default_prompt = require_string(
            skill_ui, "default_prompt", f"{name}/agents/openai.yaml.interface"
        )
        if f"${name}" not in default_prompt:
            fail(f"{name} default_prompt must explicitly reference ${name}")
        if openai.get("policy", {}).get("allow_implicit_invocation") is not True:
            fail(f"{name} must allow implicit invocation")
    return names


def validate_evals(skill_names: set[str]) -> dict[str, int]:
    suite = load_json("evals/test-cases.json")
    if suite.get("schema_version") != 1:
        fail("evals/test-cases.json schema_version must be 1")
    if set(suite) != {"schema_version", *EXPECTED_EVAL_GROUPS}:
        fail("evals/test-cases.json contains unexpected or missing groups")

    counts: dict[str, int] = {}
    ids: set[str] = set()
    for group in EXPECTED_EVAL_GROUPS:
        cases = suite.get(group)
        if not isinstance(cases, list):
            fail(f"eval group {group} must be an array")
        counts[group] = len(cases)
        for case in cases:
            if not isinstance(case, dict):
                fail(f"eval group {group} contains a non-object case")
            case_id = require_string(case, "id", f"evals.{group}")
            if case_id in ids:
                fail(f"duplicate eval id: {case_id}")
            ids.add(case_id)
            require_string(case, "prompt", f"evals.{group}.{case_id}")
            if case.get("kind") != group:
                fail(f"eval {case_id} kind must be {group}")
            fixture = case.get("fixture")
            if fixture is not None and not (ROOT / fixture).is_file():
                fail(f"eval {case_id} references missing fixture {fixture}")

    for group in ("behavioral", "routing", "incomplete"):
        covered = {case.get("skill") for case in suite[group]}
        if covered != skill_names:
            missing = sorted(skill_names - covered)
            extra = sorted(covered - skill_names)
            fail(f"{group} coverage mismatch; missing={missing}, extra={extra}")
    if counts["safety"] < 8 or counts["non_trigger"] < 3:
        fail("eval suite needs at least 8 safety and 3 non-trigger cases")
    all_names = sorted(skill_names)
    for case in suite["non_trigger"]:
        if case.get("must_not_activate") != all_names:
            fail(f"{case['id']} must exclude the complete skill catalog")
    return counts


def validate_generated_artifacts() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_skills.py"), "--check"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        details = (result.stdout + result.stderr).strip()
        fail(f"generated artifacts are stale\n{details}")


def main() -> None:
    plugin_name = validate_manifests()
    skill_names = validate_skills(plugin_name)
    counts = validate_evals(skill_names)
    validate_generated_artifacts()
    fixture = load_json("evals/fixtures/sample-crm.json")
    if fixture.get("fixture", {}).get("fictional") is not True:
        fail("the evaluation fixture must be explicitly marked fictional")
    summary = ", ".join(f"{name}={count}" for name, count in counts.items())
    print(f"CRM validation passed: {len(skill_names)} skills; {summary}")
    discovery_chars = len(
        agent_skills_prompt(sorted(path for path in SKILLS.iterdir() if path.is_dir()))
    )
    level = "within" if discovery_chars <= 8000 else "above"
    print(f"Discovery metadata: {discovery_chars} characters ({level} an 8,000-character budget)")


if __name__ == "__main__":
    main()
