# Compatibility

CRM Workflows separates portable workflow instructions from host packaging. The 36 `skills/<name>/SKILL.md` files follow the Agent Skills standard; provider manifests only help each host discover and present them.

## Supported packaging

| Host | Packaging in this repository | Install or load | Explicit invocation |
| --- | --- | --- | --- |
| OpenAI Codex / ChatGPT | `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`, and `agents/openai.yaml` per skill | `codex plugin marketplace add sepivip/crm-workflows`, then `codex plugin add crm-workflows@crm-workflows` | `$skill-name` in a prompt |
| Claude Code | `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` | `claude plugin marketplace add sepivip/crm-workflows`, then `claude plugin install crm-workflows@crm-workflows` | `/crm-workflows:skill-name` |
| Gemini CLI | `gemini-extension.json` and root `skills/` | `gemini extensions install https://github.com/sepivip/crm-workflows` | Ask naturally or reference the skill by name |
| GitHub Copilot | Standard skill directories | Copy skills to `.agents/skills`, `.github/skills`, `~/.agents/skills`, or `~/.copilot/skills` | Ask naturally or reference the skill by name |
| Other compatible agents | Standard skill directories | Point the runtime at `skills/`, or run `scripts/install_skills.py --target <skill-root>` | Host-specific |

## What “portable” means

The core workflows do not name a CRM product, API, object prefix, query language, or tool. At runtime, the agent maps neutral concepts such as organization, person, lead, opportunity, activity, task, owner, stage, amount, close date, and forecast category to the authorized system.

Portability does not mean every host has the same tools. Three operating modes are expected:

1. **Supplied data:** analyze a user-provided export, transcript, record, or document. No connector is required.
2. **Read-connected:** retrieve authorized CRM, calendar, email, service, or knowledge data using host-provided tools.
3. **Action-connected:** propose a precise change and execute it only after confirmation, using a host-provided mutation tool.

If a required source or action tool is unavailable, the skill must explain the gap, use supplied evidence where possible, and avoid pretending the operation succeeded.

## Discovery at catalog scale

Thirty-six detailed skills create a sizable metadata catalog. Hosts may limit how many skill descriptions enter the initial model context. Automatic routing remains enabled, but explicit invocation is the most deterministic option when an agent has many unrelated skills installed:

```text
Use $forecast-narrative for Q3 and show the change bridge.
Use $update-opportunity, but only propose the field diff.
```

Install a focused subset with the generic installer when the full catalog is unnecessary:

```bash
python scripts/install_skills.py --target ~/.agents/skills \
  --skill daily-briefing \
  --skill pipeline-review \
  --skill deal-review
```

## Validation status

The release workflow checks:

- the official Agent Skills reference validator for every skill;
- OpenAI and Claude plugin manifests;
- Gemini extension and marketplace JSON structure;
- generated-file drift and exact catalog count;
- evaluation coverage for all 36 skills;
- UI metadata length and explicit invocation hints;
- provider neutrality, unfinished placeholders, and common credential patterns.

Local Claude validation is also supported with `claude plugin validate . --strict`. Gemini CLI was not required to generate the extension: its manifest and root skill layout are validated against the documented extension structure.
