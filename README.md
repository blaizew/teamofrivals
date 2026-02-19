# Team of Rivals

A multi-agent research evaluation skill for Claude Code (and any LLM agent framework). Uses opposing incentives, absolute veto authority, configurable personas, and multi-model critics to produce research you can actually trust.

Based on the Isotopes AI paper ["If You Want Coherence, Orchestrate a Team of Rivals"](https://arxiv.org/abs/2601.14351) (January 2026) — which demonstrated that single-agent self-verification actually *degrades* accuracy, while multi-agent systems with opposing incentives achieve 92.1% success rates (vs. 60% single-agent baseline).

## What It Does

You give it a business idea. It returns a brutally honest, source-backed analysis with a clear **PURSUE / PARK / KILL** recommendation — stress-tested by independent critics before you ever see it.

```
You: /research-idea "Subscription service for AI-powered home energy audits"

→ Phase 1: PLAN — defines 29+ criteria, discovers models, selects personas
→ Phase 2: RESEARCH — Opus-tier sub-agent does deep web research
→ Phase 3: CRITIQUE — models × personas matrix of parallel critics (e.g., 3×3 = 9)
→ Phase 3.5: DEBATE — critics respond to each other's blind evaluations (on disagreement)
→ Phase 4: LOOP — if any critic vetoes, researcher revises (up to 3 rounds)
→ Result: Research-grade analysis with cited sources, or transparent caveats if unresolved
```

## Why It Works

The core insight from the Isotopes AI paper: **the same entity that craves completion also evaluates completion, with no counterbalance.** Asking an LLM to check its own work reduced accuracy from 60% to 40% in controlled tests. The fix is structural separation:

| Principle | Implementation |
|---|---|
| **Opposing incentives** | Researcher wants to ship; Critic wants to reject. Advancement requires both to agree. |
| **Context isolation** | Critic never sees the researcher's reasoning — only the final output and pre-declared criteria. |
| **Absolute veto** | Any critic can veto. Researcher cannot argue back. No override mechanism. |
| **Pre-declared criteria** | Success is defined *before* research begins. No moving goalposts. |
| **Multi-model critics** | Different LLM providers have different blind spots (Swiss Cheese principle). |
| **Personas** | Different evaluation lenses (skeptic, builder, accountant) catch different types of issues. |
| **Debate** | Critics respond to each other's blind evaluations, surfacing blind spots and forcing defense. |
| **Incremental writing** | Researcher writes to disk after each section — survives agent crashes. |

## Architecture

```
Orchestrator (your main session)
  │
  ├── Phase 1: PLAN (orchestrator directly)
  │     • Design idea-specific criteria (highest-leverage step)
  │     • Discover available models from models.md
  │     • Discover personas from personas/ directory
  │     • Compute critic matrix: models × personas
  │
  ├── Phase 2: RESEARCH (Opus sub-agent)
  │     • Deep web research with source citations
  │     • Writes README.md incrementally to disk
  │     • Includes Stepping Stones & Pivots (even for KILLs)
  │
  ├── Phase 3: CRITIQUE (matrix of critics in parallel)
  │     • Each (model, persona) pair runs independently
  │     • Structured JSON output with veto/suggestion labels
  │     • Calibration data logged for bias tracking
  │     • Any veto → REJECT; suggestions only → APPROVE
  │
  ├── Phase 3.5: DEBATE (on disagreement)
  │     • Critics see each other's blind evaluations
  │     • Defend, concede, challenge specific judgments
  │     • One response per model (controls cost)
  │     • Does NOT change Phase 3 verdict
  │
  └── Phase 4: LOOP OR SURFACE
        • APPROVED → summary with recommendation + suggestions
        • REJECTED (trivial) → orchestrator edits directly, re-critique
        • REJECTED (substantive) → new researcher, max 3 rounds
        • REJECTED (round 3) → surface with unresolved caveats
```

## Three Registries

The critic prompt is assembled from three independent sources:

| Registry | What it controls | File |
|---|---|---|
| **Critic Prompt** | WHAT to evaluate (criteria, standards, output format) | `skill/critic-prompt.md` |
| **Personas** | HOW to evaluate (perspective, bias, key questions) | `skill/personas/*.md` |
| **Model Registry** | WHO evaluates (models, API config, per-model addenda) | `skill/models.md` |

### Model Registry

All available models are listed in `skill/models.md`. Each model has invocation config and optional addenda (e.g., GPT's leniency bias correction). API keys are stored in `.env` — the registry only references env var names.

**Default models (5):**
| Model | Type | Notes |
|---|---|---|
| Opus 4.6 | Sub-agent | No API key needed |
| Sonnet | Sub-agent | No API key needed |
| GPT | API (OpenAI) | With leniency bias correction addendum |
| Grok | API (xAI) | |
| Opus 4.5 | API (Anthropic) | Specific version via API |

Add a model by adding a `## Model Name` section to `models.md`, or ask Claude Code to do it.

### Personas

Personas define the evaluation lens. Eight defaults ship in `skill/personas/`:

**Archetypes:**
- **Skeptic** — assumes failure, demands evidence, fails borderline calls
- **Builder** — "how would I actually build this in 90 days?"
- **Accountant** — unit economics, margins, capital efficiency
- **Customer Advocate** — end user perspective, adoption friction, demand evidence

**Celebrity Overlays:**
- **Steve Jobs** — product obsession, simplicity, "would anyone love this?"
- **Warren Buffett** — moats, durable advantage, pricing power
- **Elon Musk** — first principles, 10x ambition, scale economics
- **Jeff Bezos** — customer obsession, working backwards, flywheel thinking

Selecting zero personas is valid and backward-compatible (identical to v1 behavior). Add custom personas by creating a `.md` file in `personas/` — see `personas/README.md` for the format.

### Debate Round

When critics disagree on a criterion, the debate round lets them respond to each other's blind evaluations. Each model gets one debate response (not one per matrix cell, to control cost). Critics can defend their judgment, concede to a stronger argument, or challenge flawed reasoning.

The debate does NOT change the Phase 3 verdict — it provides context that helps the researcher (on revision) and the user (on final review) understand the nuance behind disagreements.

### Calibration Tracking

Every critic run is logged to `calibration.jsonl` with: model, persona, pass/fail/veto/suggestion counts, and verdict. Over time, this reveals which models are lenient, which personas are harsh, and which combinations catch real issues vs. noise.

## Results from Production Use

| Run | Idea | Result | Iterations | Critics |
|---|---|---|---|---|
| 1 | AI plumber website sales | KILL | 3 | GPT approved all 3; Sonnet caught 2 real issues |
| 2 | Solar Bitcoin mining for CA homeowners | KILL | 1 | Both approved 29/29 first round |
| 3 | NanoClaw deployment proposal (non-idea) | REJECT → iterated to v5 | 5 | Both rejected v1 |

**Key findings:**
- GPT is consistently more lenient than Sonnet — the GPT addendum (bias correction, steel-manning) partially addresses this
- Idea-specific criteria are the single highest-leverage step — they force the researcher to answer the *real* questions
- "Common Critic Catches" in the researcher template eliminated all previously-problematic failure modes by run 2
- The system works for proposals and plans, not just business ideas

## Cost

The Isotopes AI paper measured 38.6% token overhead for multi-agent vs. single-agent — that overhead bought a 32-percentage-point accuracy improvement (60% → 92.1%). Expect each run to take 5-15 minutes depending on matrix size and iteration count, with the Opus researcher consuming the bulk of the cost. Personas multiply critic runs (3 models × 3 personas = 9 critics), so select personas intentionally.

## Quick Start

See [INSTRUCTIONS.md](INSTRUCTIONS.md) for full setup. The short version:

1. Copy `skill/` into your Claude Code skills directory (`.claude/skills/research-idea/`)
2. Copy `scripts/ask-model.py` to your scripts directory
3. Set up API keys in a `.env` file (sub-agent models work without any key)
4. Edit `skill/config.md` with your context (existing projects, priorities)
5. Run: `/research-idea "your idea here"`

## Package Contents

```
team-of-rivals/
  README.md                              ← You are here
  INSTRUCTIONS.md                        ← Step-by-step setup
  .env.example                           ← API key template
  skill/                                 ← The skill files (copy to .claude/skills/research-idea/)
    SKILL.md                             ← Orchestrator playbook
    criteria-template.md                 ← 27 base acceptance criteria
    researcher-prompt.md                 ← Researcher sub-agent prompt
    critic-prompt.md                     ← Critic prompt (JSON output, veto/suggestion)
    debate-prompt.md                     ← Debate round template
    output-template.md                   ← Research output structure
    config.md                            ← Your customizations (portfolio, priorities)
    models.md                            ← Model registry (5 defaults, user-extensible)
    personas/                            ← Evaluation personas (8 defaults, user-extensible)
      README.md                          ← Format guide for custom personas
      skeptic.md, builder.md, accountant.md, customer-advocate.md
      steve-jobs.md, warren-buffett.md, elon-musk.md, jeff-bezos.md
  scripts/
    ask-model.py                         ← Zero-dependency multi-model API caller
  research/
    paper-analysis.md                    ← Full analysis of the Isotopes AI paper
  examples/
    solar-bitcoin-mining/
      criteria.md                        ← Example: idea-specific criteria
      analysis-excerpt.md               ← Example: first section of a KILL analysis
```

## Adapting for Other Frameworks

While designed for Claude Code's skill system, the core pattern works anywhere you can:
1. Spawn independent LLM agents with separate contexts
2. Call multiple LLM providers via API
3. Write results to persistent storage

The key is structural separation — the critic must never share context with the researcher, and veto authority must be absolute. If your framework doesn't support this, you don't have Team of Rivals, you have self-review with extra steps.

## License

MIT. Use it, adapt it, make it better.
