## Why

Describe the user need and the workflow behavior being changed.

## What changed

- Describe the implementation and generated artifacts.

## Safety and portability

- [ ] Core skill instructions remain CRM-vendor-neutral.
- [ ] New or changed side effects require explicit confirmation.
- [ ] Identity ambiguity, missing evidence, and sensitive data are handled explicitly.
- [ ] Routing, incomplete-input, and safety evaluations were updated where relevant.

## Validation

- [ ] `python scripts/generate_skills.py --check`
- [ ] `python scripts/validate_crm_plugin.py`
- [ ] `python scripts/run_evals.py`
- [ ] `claude plugin validate . --strict` (when Claude Code is available)
