# Contributing

Thanks for improving CRM Workflows. Contributions should preserve portability, evidence quality, privacy, and user control.

## Development setup

```bash
git clone https://github.com/sepivip/crm-workflows.git
cd crm-workflows
python -m venv .venv
python -m pip install -r requirements-dev.txt
```

Activate the virtual environment using the command appropriate for your shell.

## Change a workflow

The declarative `CATALOG` in `scripts/generate_skills.py` is the source of truth. Do not edit a generated `SKILL.md`, `agents/openai.yaml`, `evals/test-cases.json`, or `docs/CATALOG.md` directly.

1. Update the catalog entry and, when routing behavior changes, its `ROUTING_PROMPTS` case.
2. Add or adjust a safety case for any new action, sensitive-data, identity, or bulk-operation risk.
3. Regenerate artifacts with `python scripts/generate_skills.py`.
4. Run the validation commands below.
5. Explain the user need and safety impact in the pull request.

## Validation

```bash
python scripts/generate_skills.py --check
python scripts/validate_crm_plugin.py
python scripts/run_evals.py
```

If Claude Code is installed, also run:

```bash
claude plugin validate . --strict
```

## Design rules

- Keep the skill body provider-neutral. Do not assume a vendor, query language, field prefix, or tool name.
- Put routing signals and exclusions in the frontmatter description.
- Separate observed evidence, inference, conflict, and missing information.
- Require confirmation immediately before any send, write, scheduling, assignment, merge, or other side effect.
- Do not use sensitive or intrusive personal data for prospecting.
- Make incomplete input and ambiguous identities visible instead of guessing.
- Prefer precise, reviewable outputs over broad advice.

By contributing, you agree that your contribution is licensed under the repository's MIT License.
