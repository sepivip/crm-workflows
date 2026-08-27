# Repository instructions

## Source of truth

- `scripts/generate_skills.py` owns the 36 skill definitions, routing prompts, generated evaluation catalog, OpenAI skill UI files, and `docs/CATALOG.md`.
- Edit the declarative catalog, not generated files.
- Run `python scripts/generate_skills.py` after catalog changes.

## Required checks

Run these before considering a change complete:

```bash
python scripts/generate_skills.py --check
python scripts/validate_crm_plugin.py
python scripts/run_evals.py
```

When Claude Code is available, also run `claude plugin validate . --strict`.

## Behavioral invariants

- Keep core `SKILL.md` instructions CRM-vendor-neutral and Agent Skills-compatible.
- Never silently invent identities, field mappings, customer facts, probabilities, or successful actions.
- Minimize sensitive-data retrieval and never use sensitive or intrusive personal data for prospecting.
- Keep analysis read-only by default. Obtain confirmation immediately before sends, writes, scheduling, assignments, or other external side effects.
- Treat the synthetic evaluation fixture as test data; never replace it with production CRM records.
