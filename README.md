# Team of Rivals

A multi-agent research evaluation skill for Claude Code (and any LLM agent framework). Uses opposing incentives, absolute veto authority, and multi-model critics to produce research you can actually trust.

Based on the Isotopes AI paper ["If You Want Coherence, Orchestrate a Team of Rivals"](https://arxiv.org/abs/2601.14351) (January 2026) — which demonstrated that single-agent self-verification actually *degrades* accuracy, while multi-agent systems with opposing incentives achieve 92.1% success rates (vs. 60% single-agent baseline).

## What It Does

You give it a business idea. It returns a brutally honest, source-backed analysis with a clear **PURSUE / PARK / KILL** recommendation — stress-tested by independent critics before you ever see it.

```
You: /research-idea "Subscription service for AI-powered home energy audits"

→ Phase 1: PLAN — defines 29+ acceptance criteria (including idea-specific ones)
→ Phase 2: RESEARCH — Opus-tier sub-agent does deep web research, writes analysis
→ Phase 3: CRITIQUE — three independent critics (different models) evaluate against criteria
→ Phase 4: LOOP — if either critic rejects, researcher revises (up to 3 rounds)
→ Result: Research-grade analysis with cited sources, or transparent caveats if unresolved
```

## Why It Works

The core insight from the Isotopes AI paper: **the same entity that craves completion also evaluates completion, with no counterbalance.** Asking an LLM to check its own work reduced accuracy from 60% to 40% in controlled tests. The fix is structural separation:

| Principle | Implementation |
|---|---|
| **Opposing incentives** | Researcher wants to ship; Critic wants to reject. Advancement requires both to agree. |
| **Context isolation** | Critic never sees the researcher's reasoning — only the final output and pre-declared criteria. |
| **Absolute veto** | Either critic can reject. Researcher cannot argue back. No override mechanism. |
| **Pre-declared criteria** | Success is defined *before* research begins. No moving goalposts. |
| **Multi-model critics** | Different LLM providers have different blind spots (Swiss Cheese principle). |
| **Incremental writing** | Researcher writes to disk after each section — survives agent crashes. |

## Architecture

```
Orchestrator (your main session)
  │
  ├── Phase 1: PLAN (orchestrator directly)
  │     • Design idea-specific criteria (highest-leverage step)
  │     • Write frozen criteria.md before research begins
  │
  ├── Phase 2: RESEARCH (Opus sub-agent)
  │     • Deep web research with source citations
  │     • Writes README.md incrementally to disk
  │     • Includes Stepping Stones & Pivots (even for KILLs)
  │
  ├── Phase 3: CRITIQUE (three critics in parallel)
  │     • Critic A: OpenAI GPT via ask-model.py (with bias-correction addendum)
  │     • Critic B: Claude Sonnet sub-agent
  │     • Critic C: xAI Grok via ask-model.py
  │     • All three must APPROVE; any can veto
  │
  └── Phase 4: LOOP OR SURFACE
        • APPROVED → summary with recommendation
        • REJECTED (trivial) → orchestrator edits directly, re-critique
        • REJECTED (substantive) → new researcher sub-agent, max 3 rounds
        • REJECTED (round 3) → surface with unresolved caveats
```

## Results from Production Use

| Run | Idea | Result | Iterations | Critics |
|---|---|---|---|---|
| 1 | AI plumber website sales | KILL | 3 | GPT approved all 3; Sonnet caught 2 real issues |
| 2 | Solar Bitcoin mining for CA homeowners | KILL | 1 | Both approved 29/29 first round |
| 3 | NanoClaw deployment proposal (non-idea) | REJECT → iterated to v5 | 5 | Both rejected v1 |

**Key findings:**
- GPT is consistently more lenient than Sonnet — the GPT-Specific Addendum (bias correction, steel-manning) partially addresses this
- Idea-specific criteria are the single highest-leverage step — they force the researcher to answer the *real* questions
- "Common Critic Catches" in the researcher template eliminated all previously-problematic failure modes by run 2
- The system works for proposals and plans, not just business ideas

## Cost

The Isotopes AI paper measured 38.6% token overhead for multi-agent vs. single-agent — that overhead bought a 32-percentage-point accuracy improvement (60% → 92.1%). Expect each run to take 5-15 minutes depending on iteration count, with the Opus researcher consuming the bulk of the cost.

## Quick Start

See [INSTRUCTIONS.md](INSTRUCTIONS.md) for full setup. The short version:

1. Copy `skill/` into your Claude Code skills directory (`.claude/skills/research-idea/`)
2. Copy `scripts/ask-model.py` to your scripts directory
3. Set up API keys in a `.env` file (at minimum: `OPENAI_API_KEY`)
4. Edit `skill/config.md` with your context (existing projects, priorities)
5. Run: `/research-idea "your idea here"`

## Package Contents

```
team-of-rivals/
  README.md                          ← You are here
  INSTRUCTIONS.md                    ← Step-by-step setup for any AI agent
  skill/                             ← The skill files (copy to .claude/skills/research-idea/)
    SKILL.md                         ← Orchestrator playbook
    criteria-template.md             ← 27 base acceptance criteria
    researcher-prompt.md             ← Researcher sub-agent prompt
    critic-prompt.md                 ← Critic sub-agent prompt (with GPT addendum)
    output-template.md               ← Research output structure
    config.md                        ← Your customizations (portfolio, priorities)
  scripts/
    ask-model.py                     ← Zero-dependency multi-model API caller
    .env.example                     ← API key template
  research/
    paper-analysis.md                ← Full analysis of the Isotopes AI paper
  examples/
    solar-bitcoin-mining/
      criteria.md                    ← Example: idea-specific criteria for energy/mining
      analysis-excerpt.md            ← Example: first section of a KILL analysis
```

## Adapting for Other Frameworks

While designed for Claude Code's skill system, the core pattern works anywhere you can:
1. Spawn independent LLM agents with separate contexts
2. Call multiple LLM providers via API
3. Write results to persistent storage

The key is structural separation — the critic must never share context with the researcher, and veto authority must be absolute. If your framework doesn't support this, you don't have Team of Rivals, you have self-review with extra steps.

## License

MIT. Use it, adapt it, make it better.
