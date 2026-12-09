---
description: Set up DecimalAI's regression-check GitHub Action for this repo
argument-hint: [agent-name]
allowed-tools: Read, Write, Bash(ls:*)
---

Help the user add DecimalAI's **regression-check** GitHub Action to this repository. The Action diffs the agent's candidate manifest against recorded production traces on every PR and posts an impact report — which traces would break, at what risk level — with **no eval cases required**.

Context: $ARGUMENTS (if provided, this is the agent name; it must match the name the app's production traces are filed under: the first argument of its `agent_config("<name>")` (SDK 0.25+), or, in an app with no agent config, `decimalai.init(agent_name=...)`, `DECIMAL_AGENT_NAME` or the tracing handler's `agent_name`).

Steps:

1. Explain the prerequisites, checking what you can in the repo:
   - If the user only wants to SEE what the check posts before creating an account, tell them first: the Action runs with no `api-key` in fixture mode (v1.2.0) — a one-step workflow renders the seeded demo's report and posts the real comment, labelled as sample data. The prerequisites below are for checking THEIR agent.
   - The agent must already be traced with the DecimalAI SDK. Look for `agent_config(` in the codebase (`from decimalai.<framework> import agent_config`: langchain, openai_agents, openai, anthropic, google_genai, pydantic_ai or adk) to confirm, and take the real agent name from its first argument. `agent_config()` traces every run by itself, so there may be no `decimalai.init(` at all. An app with no `agent_config()` (a framework flag such as `decimalai.init(langchain=True)` or `crewai=True`, OpenTelemetry, or `@decimalai.trace`) names the agent with `decimalai.init(agent_name=...)`, `DECIMAL_AGENT_NAME`, or the decorator's `agent_name=`.
   - A `DECIMAL_API_KEY` must be added to the repo's GitHub Actions secrets (Settings → Secrets and variables → Actions). The user gets the key from https://app.decimal.ai/settings.

2. Create the manifest-extraction entry point `scripts/init_for_decimal.py` (skip if the repo already has one — check first). The Action does **not** build the manifest itself: it diffs a *candidate manifest that a prior step uploaded*. Without this step the Action has nothing to compare and fails the first PR with `No candidate-manifest-id provided or discoverable`.

```python
"""Registers this agent's candidate manifest for DecimalAI's regression check.

Runs in CI under DECIMALAI_MODE=manifest_only: the SDK captures tools,
prompts and models from the real runtime objects — no source parsing, and
no LLM calls are issued.
"""
import decimalai
from myapp.agent import build_agent  # adjust to your agent factory

AGENT_NAME = "<AGENT_NAME>"  # the name production passes to agent_config(...)


def main() -> None:
    decimalai.init()  # picks up DECIMAL_API_KEY + DECIMALAI_MODE from env

    agent = build_agent()  # construct the agent exactly as production does

    result = decimalai.flush_manifest_for_ci(
        agent_name=AGENT_NAME,
        chain=agent,  # LangChain/LangGraph: introspects tools, prompts, models
    )
    print(f"Manifest registered: {result['manifest_id']} -> {result['output_path']}")


if __name__ == "__main__":
    main()
```

   Adapt the import and the factory call to the repo you're in. If the agent isn't a LangChain/LangGraph object, drop `chain=` and pass the components explicitly instead — `flush_manifest_for_ci(agent_name=..., tools=[...], prompts={...}, models={...}, output_schema={...})`. Anything passed explicitly wins over what introspection finds, so it's also the escape hatch when `chain=` picks up the wrong thing.

   Both calls are required: `decimalai.init()` configures the SDK, and `decimalai.flush_manifest_for_ci()` is what actually uploads the candidate manifest and writes its id (`decimal_manifest_id`) for the next step.

3. Create `.github/workflows/decimal-regression-check.yml` with:

```yaml
name: Decimal regression check
on: [pull_request]

permissions:
  contents: read
  pull-requests: write   # lets the Action post/update the impact comment

jobs:
  impact:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: pip install -e .

      - name: Manifest extraction
        id: decimal_manifest
        env:
          DECIMALAI_MODE: manifest_only
          PYTHONPATH: .     # `python scripts/x.py` puts scripts/ on sys.path, not the repo root
          DECIMAL_API_KEY: ${{ secrets.DECIMAL_API_KEY }}
          # Placeholders for keys your init code requires. Nothing is called:
          # manifest_only mode suppresses LLM calls.
          OPENAI_API_KEY: dummy_for_init
        run: python scripts/init_for_decimal.py

      - uses: decimal-labs/regression-check@v1
        with:
          api-key: ${{ secrets.DECIMAL_API_KEY }}
          agent-name: <AGENT_NAME>       # the name production passes to agent_config(...)
          candidate-manifest-id: ${{ steps.decimal_manifest.outputs.decimal_manifest_id }}
          fail-on: high                  # high | medium | none
```

   Replace `<AGENT_NAME>` (both files) with the detected or provided agent name, and `pip install -e .` with whatever installs this repo's dependencies. The `id:` on the extraction step is **required** so `decimal_manifest_id` — written by `decimalai.flush_manifest_for_ci` to `$GITHUB_OUTPUT` — can be passed into `candidate-manifest-id` in the next step (`$GITHUB_OUTPUT` is scoped to a single step, so the Action cannot read the earlier step's file). If `candidate-manifest-id` is omitted, the Action can only fall back to `./decimal_manifest_id.txt` on disk (or the Action step's own `$GITHUB_OUTPUT`, if populated).

4. Explain the knobs briefly:
   - `fail-on`: `high` fails the check only on HIGH-RISK impacts (default); `medium` is stricter; `none` is report-only.
   - `comment-mode`: `update` (one comment, refreshed per push — default) or `new`.
   - `trace-window-days`: how far back to look for affected production traces (default 30).

5. Point to the full guide: https://docs.decimal.ai/guides/regression-check and the Action repo: https://github.com/decimal-labs/regression-check.

Do not invent inputs that the Action does not have; the complete input list is in the Action's `action.yml`.
