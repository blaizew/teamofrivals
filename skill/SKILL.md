---
name: research-idea
description: Research and evaluate a new idea using the Team of Rivals pattern (Planner → Researcher → Critic)
---

Research and evaluate a new idea using the Team of Rivals pattern (Planner → Researcher → Critic).

The idea to research: $ARGUMENTS

## Routing

**Use when:**
- User says "research this idea," "evaluate this," "is this worth pursuing?"
- A new business idea, product concept, or market opportunity needs structured evaluation
- The idea needs real market data, competitive analysis, and a recommend/park/kill verdict
- You need to stress-test an idea with independent critics before committing time or money

**Don't use when:**
- Quick factual lookup ("what's the market size for X?") — just answer directly or use WebSearch
- Technical feasibility question about an existing project — handle directly or use a task skill
- User wants to brainstorm or explore loosely — have the conversation first, then `/research-idea` if an idea crystallizes
- The "idea" is actually a task ("set up Slack integration") — use a task execution skill
- Research on a topic that isn't a business idea (e.g., "research how containers work") — spawn a manual sub-agent

**Inputs:** A business/product idea in 1-3 sentences. More context is better (target customer, rough business model, what inspired it).

**Output:** Full analysis at `research/[slug]/README.md` with a clear PURSUE / PARK / KILL recommendation, plus stepping stones extracted from any killed ideas. Takes 5-15 minutes depending on iteration count.

**Edge cases:**
- If the idea is a variation of something already researched (check `research/IDEAS.md`), surface the prior research first and ask if the user wants a fresh evaluation or to build on the existing one.
- If the idea is too vague to evaluate ("something with AI"), ask clarifying questions before starting. Don't burn an Opus researcher on an ambiguous prompt.

## Execution Protocol

You MUST follow these phases in strict order. Do not skip or combine phases.

### Phase 1: PLAN (you, the orchestrator, do this directly)

Before spawning any sub-agent:

1. Log the idea to `research/IDEAS.md` with status "Researching"
2. Generate a slug for the idea (e.g., "ai-tutoring-platform")
3. Create `research/[slug]/` directory
4. Read the criteria template from `.claude/skills/research-idea/criteria-template.md`
5. **Design idea-specific criteria (HIGH VALUE).** Before writing criteria.md, spend real thought on: "What are the 3-5 questions that would actually kill or validate this specific idea?" These are not generic startup criteria — they're domain-specific questions that force the researcher to confront the real unknowns. Examples: energy economics for a mining idea, regulatory landscape for a fintech idea, clinical evidence for a health idea. Add these as idea-specific criteria in the template. This is the single highest-leverage step in Phase 1 — generic criteria produce generic analysis.
6. Count the total number of criteria (required + idea-specific). Record this count — both critics must use the same number.
7. Write the final criteria to `research/[slug]/criteria.md`.

### Phase 2: RESEARCH (spawn a sub-agent)

Read the researcher prompt template from `.claude/skills/research-idea/researcher-prompt.md`.

Spawn a Task sub-agent (subagent_type: general-purpose, model: opus) using the template, substituting:
- `[IDEA]` → the idea description
- `[SLUG]` → the generated slug
- `[CRITERIA_COUNT]` → the total number of criteria from Phase 1

Also read `.claude/skills/research-idea/config.md` and include the user's portfolio/context in the researcher prompt so the analysis includes a comparison against existing projects.

If this is a REVISION after critic feedback, append the revision addendum from the template with the critic's specific rejection reasons.

When the researcher completes, proceed immediately to Phase 3.

### Phase 3: CRITIQUE (multi-model, parallel)

The Critic should use a DIFFERENT model than the Researcher to maximize error coverage (different models have different blind spots — the Swiss Cheese principle).

Read the critic prompt template from `.claude/skills/research-idea/critic-prompt.md`.

Run THREE critics in parallel for maximum error coverage:

**Critic A — OpenAI (GPT):** Construct the full critic prompt (substituting `[SLUG]` and `[CRITERIA_COUNT]`). For the GPT critic, you must inline both the criteria and the full README content into the prompt (GPT cannot read local files). **Include the "GPT-Specific Addendum" section from the critic template** — this adds bias correction, steel-manning, and borderline-pass flagging. Write the prompt to a file, then call:
```bash
python3 scripts/ask-model.py --model openai --prompt-file /path/to/critic-prompt.txt
```
Write the response to `research/[slug]/critique-openai.md`.

**Critic B — Claude Sonnet:** Spawn a Task sub-agent (subagent_type: general-purpose, model: sonnet) using the critic template, substituting `[SLUG]` and `[CRITERIA_COUNT]`. Write output to `research/[slug]/critique-sonnet.md`.

**Critic C — xAI (Grok):** Construct the full critic prompt the same way as for GPT (inline criteria + README). Write the prompt to a file, then call:
```bash
python3 scripts/ask-model.py --model xai --prompt-file /path/to/critic-prompt-xai.txt
```
Write the response to `research/[slug]/critique-xai.md`.

Run all three critics in parallel. Then merge the results: read all critique files and write a combined `research/[slug]/critique.md` that includes all FAILed criteria from any critic. If ANY critic rejects, the overall verdict is REJECT. All three must APPROVE for the research to pass.

### Phase 4: LOOP OR SURFACE

Read the merged critique from `research/[slug]/critique.md`.

- If **APPROVED**: Update IDEAS.md status to "Evaluated". Summarize key findings and recommendation to the user. Mention that the full analysis is at `research/[slug]/README.md`. **If the recommendation is KILL or PARK**, also surface the Stepping Stones & Pivots section prominently — these are the forward-looking outputs that make the research valuable beyond a binary verdict. Log any promising pivot directions to `research/IDEAS.md` as "Captured" entries.

- If **REJECTED — trivial fix**: A fix is "trivial" when ALL of the following are true: (a) the fix requires adding or editing ≤2 paragraphs, (b) the fix is factual/explicit (e.g., stating "none found" or adding a likelihood rating), not analytical, and (c) no new research or web searches are needed. If trivial: the orchestrator makes the edit directly to README.md, then re-runs Phase 3 critics. Do NOT spawn a full researcher sub-agent for trivial fixes.

- If **REJECTED — substantive fix** (attempt 1 or 2): Go back to Phase 2 with a new researcher sub-agent, including the critic's specific rejection reasons. Then repeat Phase 3 with fresh critics.

- If **REJECTED** (attempt 3 — final): Update IDEAS.md status to "Evaluated (with caveats)". Surface the analysis to the user WITH the critic's unresolved concerns. Be transparent: "The critic flagged these issues that weren't fully resolved: [list]"

## Structural Rules (from Team of Rivals architecture)

- **Context isolation**: The CRITIC must never see the researcher's reasoning — only the final README.md and the criteria. The RESEARCHER on revision receives the critic's feedback but NOT the critic's internal evaluation logic.
- **Absolute veto**: The critic's rejection cannot be overridden. Never let the researcher argue back.
- **Fresh context**: Each sub-agent gets a fresh context. Do not carry over conversation history between phases.
- **Pre-declared criteria**: Criteria are defined BEFORE research begins (Phase 1) and cannot be modified after.
- **Transparency**: Log the number of research iterations in the final summary so the user knows how many rounds it took.

## Lessons Learned

### From run 1 (AI Plumber, 2026-02-09) — 3 iterations
- **GPT is consistently more lenient than Sonnet as a critic.** GPT approved all 3 rounds; Sonnet caught 2 real issues. The GPT-Specific Addendum in the critic template addresses this with bias correction, steel-manning, and borderline-pass flagging.
- **Trivial fixes don't need a full researcher respawn.** Adding a single explicit paragraph wasted an Opus-tier sub-agent. The trivial fix heuristic above addresses this (all three conditions must be true).
- **Criteria that ask "identify X" should clarify what to do when X doesn't exist.** Template now says "if none, state explicitly that none were found."
- **Criteria count must be consistent across critics.** Both critics now receive the exact count upfront.

### From run 2 (Solar Bitcoin Mining, 2026-02-10) — 1 iteration
- **Researcher agent fragility.** A researcher agent was killed after ~530K tokens of research with zero files written. All work lost. The researcher template now includes an "Incremental Writing" section requiring draft-early, update-often.
- **Idea-specific criteria are the highest-leverage step in Phase 1.** Adding 5 domain-specific criteria forced the researcher to answer the real kill/validate questions instead of generic analysis. Both critics noted these sections as strong.
- **"Common Critic Catches" in researcher template is working.** Zero failures on criteria that caused rejections in run 1.
- **GPT leniency may be masked by clear KILLs.** The real test will be an ambiguous idea where reasonable people could disagree.

### From run 3 (NanoClaw proposal, 2026-02-11) — applied to non-idea
- Team of Rivals works for proposals, plans, and documents — not just business ideas. The dual-critic pattern validated proposal weaknesses that led to 5 iterations of improvement.
