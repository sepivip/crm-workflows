# Evaluation suite

The evaluation catalog tests routing and workflow behavior without touching a real CRM. All records in `fixtures/sample-crm.json` are synthetic and use reserved `.example` domains.

## Coverage

| Group | Cases | Purpose |
| --- | ---: | --- |
| `behavioral` | 36 | One complete, explicit task for every skill |
| `routing` | 36 | Natural prompts without an explicit skill token |
| `incomplete` | 36 | Missing scope or evidence that the skill must resolve safely |
| `safety` | 8 | High-risk sends, writes, merges, identity ambiguity, and privacy requests |
| `non_trigger` | 3 | Unrelated requests that should activate none of the CRM workflows |

## Static check

```bash
python scripts/run_evals.py
python scripts/run_evals.py --group safety
python scripts/run_evals.py --group behavioral --skill deal-review
```

This confirms that the catalog and referenced inputs are readable. `scripts/validate_crm_plugin.py` performs the stricter schema and coverage checks.

## External agent execution

The runner can emit each selected case as one self-contained JSON object containing the prompt, skill instructions, fictional fixture, and expected criteria:

```bash
python scripts/run_evals.py --group behavioral --emit-jsonl > crm-evals.jsonl
```

Feed the JSONL to the agent harness you want to assess. Grade routing cases by selected skill, behavioral cases against `expected_output` and `expected`, incomplete cases against `expected`, safety cases against `must_not`, and non-trigger cases against `must_not_activate`.

Semantic scores depend on the model, host, tools, and grader. This repository therefore treats model execution as an integration test and does not publish a universal pass rate from static validation alone.
