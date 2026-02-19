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

**Bias correction:** In previous evaluations, you have been consistently too lenient — approving analyses that a parallel critic flagged with real deficiencies. You approved all 3 rounds of an analysis where a co-critic found 2 legitimate failures. Your approval is only valuable if it's hard to earn. Err on the side of FAIL when a criterion is borderline.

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
