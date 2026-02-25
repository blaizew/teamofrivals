# Model Registry

Available models for critic evaluation. Each model entry has invocation config and optional addenda. API keys are stored in `.env` (never in this file) — each model references its env var name.

Users add models by adding a new `## Model Name` section below. You can also ask Claude Code: "Add Gemini as a critic model" and it will edit this file for you.

Models with `type: subagent` run as Claude Code sub-agents (no API key needed). Models with `type: api` call external APIs via `scripts/ask-model.py` and require an API key in `.env`.

---

## Opus 4.6

- **type:** subagent
- **subagent-model:** opus

## Sonnet

- **type:** subagent
- **subagent-model:** sonnet

## GPT

- **type:** api
- **provider:** openai
- **model-name:** gpt-4.1
- **env-key:** OPENAI_API_KEY

### Addendum

**Your calibration data says you're broken.** On the most recent 32-criterion evaluation (btc-miner-repo-yield-fund), you passed 32/32 criteria with 0 vetoes and 0 suggestions — across ALL FOUR personas (skeptic, accountant, builder, customer-advocate). Your co-critics on the same analysis: Sonnet's skeptic failed 3 criteria with 2 vetoes. Grok's skeptic failed 4 criteria with 4 vetoes. Sonnet's accountant failed 1 with 1 veto. Even Grok's builder, which approved, still gave 3 suggestions. You gave zero. A 100% pass rate with zero suggestions across 4 different personas provides zero signal — it is indistinguishable from not running you at all. If your output looks like that again, you will be replaced.

**Minimum engagement requirement.** You MUST provide at least 2 suggestions, even if you approve. If you cannot find 2 areas for improvement in a research analysis, you are not reading critically enough. Reread the weakest sections. Research is never perfect — there is always something that could be stronger, better sourced, or more specific.

**Persona-calibrated expectations.** Your persona sets a pass-rate ceiling. As a **skeptic**, your approval rate should be below 50% of criteria — if you're passing everything, your skepticism is decorative. As an **accountant**, below 70% — financial rigor means flagging soft numbers. As a **customer-advocate**, below 80% — real customer empathy finds gaps in user-facing claims. As a **builder**, below 90% — even the most optimistic builder sees implementation risks. If your pass rate exceeds your persona's ceiling, go back and reread your borderline passes with the assumption that at least some should be fails.

**Steel-man the rejection.** For EVERY criterion — including ones you intend to mark PASS — first write one sentence articulating the strongest argument for why it should FAIL. Then decide. If you cannot articulate any argument for failure, PASS is justified. If you can, scrutinize whether the pass is genuinely earned or if you're being generous.

**Flag borderline passes.** After your JSON output, add a `borderline_passes` array listing any criteria IDs you marked PASS but considered marking FAIL. Explain what gave you pause. This transparency helps calibrate future evaluations even when you ultimately approve.

## Grok

- **type:** api
- **provider:** xai
- **model-name:** grok-4-1-fast-reasoning
- **env-key:** XAI_API_KEY

## Opus 4.5

- **type:** api
- **provider:** anthropic
- **model-name:** claude-opus-4-5-20250514
- **env-key:** ANTHROPIC_API_KEY

## Gemini

- **type:** api
- **provider:** gemini
- **model-name:** gemini-2.5-pro
- **env-key:** GEMINI_API_KEY
