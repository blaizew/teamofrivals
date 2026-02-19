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
6. Count the total number of criteria (required + idea-specific). Record this count — all critics must use the same number.
7. Write the final criteria to `research/[slug]/criteria.md`.
8. **Create eval directory.** Create `research/[slug]/eval/` for all intermediate evaluation artifacts (critique JSONs, debate responses, prompt files, scripts). The root `research/[slug]/` folder should contain only user-facing deliverables: README.md, sources.md, criteria.md, critique.md, and debate-summary.md.
9. **Discover models.** Read `.claude/skills/research-idea/models.md`. Parse each `## Model Name` section. For each model:
   - If `type: subagent` → always available (no API key needed)
   - If `type: api` → check if the env var named in `env-key` exists in `.env` or the environment. A model is available only if its key is present.
10. **Discover personas.** Read all `.md` files in `.claude/skills/research-idea/personas/` (exclude `README.md`).
11. **Present models and personas as checkboxes.** Use AskUserQuestion with `multiSelect: true` for both:
    - **Models question:** One option per available model. All selected by default. Label each with its type (subagent vs API provider). Example options: "Opus 4.6 (subagent)", "Sonnet (subagent)", "GPT (OpenAI API)", "Grok (xAI API)".
    - **Personas question:** One option per discovered persona. All archetype personas (skeptic, builder, accountant, customer-advocate) selected by default. Celebrity personas unselected by default. Include a "None" option for backward-compatible no-persona mode.
    - Both questions can be asked in a single AskUserQuestion call (2 questions).
12. **Compute matrix.** Combine `selected_models × selected_personas`. If no personas are selected (user chose "None"), run one critic per model (identical to legacy behavior). Write the matrix to `research/[slug]/eval/matrix.md` for compaction safety. Format:
    ```
    # Critic Matrix
    | # | Model | Persona | Status |
    |---|-------|---------|--------|
    | 1 | GPT   | skeptic | pending |
    | 2 | GPT   | builder | pending |
    | 3 | Sonnet | skeptic | pending |
    | 4 | Sonnet | builder | pending |
    ```

### Phase 2: RESEARCH (spawn a sub-agent)

Read the researcher prompt template from `.claude/skills/research-idea/researcher-prompt.md`.

Spawn a Task sub-agent (subagent_type: general-purpose, model: opus) using the template, substituting:
- `[IDEA]` → the idea description
- `[SLUG]` → the generated slug
- `[CRITERIA_COUNT]` → the total number of criteria from Phase 1

Also read `.claude/skills/research-idea/config.md` and include the user's portfolio/context in the researcher prompt so the analysis includes a comparison against existing projects.

If this is a REVISION after critic feedback, append the revision addendum from the template with the critic's specific rejection reasons.

When the researcher completes, proceed immediately to Phase 3.

### Phase 3: CRITIQUE (dynamic matrix, parallel)

The critics use DIFFERENT models and/or personas than the researcher to maximize error coverage (different models have different blind spots — the Swiss Cheese principle).

Read the critic prompt template from `.claude/skills/research-idea/critic-prompt.md`.
Read the matrix from `research/[slug]/eval/matrix.md`.
Read the model registry from `.claude/skills/research-idea/models.md`.

For EACH cell in the matrix, run a critic in parallel:

1. **Parse model config.** Read the model's `## Model Name` section from `models.md`. Extract `type`, `provider`/`subagent-model`, `model-name`, `env-key`, and any `### Addendum` content.

2. **Load persona (if assigned).** Read the persona file from `.claude/skills/research-idea/personas/{persona}.md`. If no persona is assigned, set persona content to empty.

3. **Construct the critic prompt.**
   - Start with the base `critic-prompt.md`
   - Replace `[SLUG]` and `[CRITERIA_COUNT]` with actual values
   - Replace `[MODEL_NAME]` with the model name
   - Replace `[PERSONA_NAME or null]` with the persona name (or `null` if none)
   - Replace `[PERSONA_INJECTION]` with the persona file contents (or "No persona assigned. Evaluate neutrally." if none)
   - Replace `[MODEL_ADDENDUM]` with the model's addendum from `models.md` (or empty string if none)

4. **Execute based on model type:**

   **For `type: api` models:**
   - Inline the criteria.md and README.md content into the prompt (API models cannot read local files)
   - Write the assembled prompt to a temp file: `research/[slug]/eval/prompt-{model}-{persona}.txt`
   - If a persona is assigned, write the persona content to: `research/[slug]/eval/persona-{model}-{persona}.txt` and pass via `--system-prompt-file`
   - Call: `python3 scripts/ask-model.py --model {provider} --model-name {model-name} --prompt-file {prompt-file} [--system-prompt-file {persona-file}]`
   - Write the response to `research/[slug]/eval/critique-{model}-{persona}.json` (or `eval/critique-{model}.json` if no persona)

   **For `type: subagent` models:**
   - Construct the full prompt with persona prepended (if any) + critic prompt + addendum
   - Spawn a Task sub-agent (subagent_type: general-purpose, model: {subagent-model}) with the assembled prompt
   - The sub-agent reads criteria.md and README.md directly from disk
   - Write output to `research/[slug]/eval/critique-{model}-{persona}.json` (or `eval/critique-{model}.json` if no persona)

5. **After ALL critics complete:**
   - Parse each JSON critique file from `research/[slug]/eval/`
   - **Log to `calibration.jsonl`** (in the user's working directory, not the repo): one line per critic run with fields: `timestamp`, `slug`, `model`, `persona`, `criteria_count`, `pass_count`, `fail_count`, `veto_count`, `suggestion_count`, `verdict`
   - Update the matrix in `research/[slug]/eval/matrix.md` with final statuses
   - **Merge into `research/[slug]/critique.md`** (root folder — user-facing): compile all critiques into a readable summary showing each critic's verdict, all vetoes, all suggestions, and any persona observations
   - **Determine overall verdict:**
     - Any critic with a `veto` → overall **REJECT**. Collect all vetoes as mandatory fixes for the researcher.
     - All critics have only suggestions (no vetoes) → overall **APPROVE**. Suggestions are surfaced but do not block.

### Phase 3.5: DEBATE (optional — triggers on disagreement)

This phase runs when critics DISAGREE on at least one criterion (one critic passed it, another failed it). If all critics agree on all criteria, skip to Phase 4.

1. **Compile the debate briefing.** Create a summary of all blind critiques showing where critics agreed and disagreed. For each disagreement, show the criterion, each critic's verdict and justification.

2. **Read the debate prompt template** from `.claude/skills/research-idea/debate-prompt.md`.

3. **Run one debate response per MODEL** (not per matrix cell — this controls cost). If a model was used with multiple personas, choose the persona that produced the most interesting disagreements for the debate.
   - Substitute `[MODEL_NAME]`, `[YOUR_CRITIQUE_JSON]`, and `[ALL_CRITIQUES_SUMMARY]`
   - For API models: write prompt to `research/[slug]/eval/debate-prompt-{model}.txt`, call `ask-model.py`
   - For sub-agent models: spawn a Task sub-agent
   - Write output to `research/[slug]/eval/debate-{model}.md`

4. **Synthesize.** After all debate responses complete, write `research/[slug]/debate-summary.md` (root folder — user-facing) with:
   - Key points of agreement discovered through debate
   - Unresolved disagreements (where critics held their ground)
   - Blind spots surfaced by the debate
   - Overall impact on confidence in the research

5. **Debate does NOT change the Phase 3 verdict.** It provides context for the orchestrator, researcher, and user. A REJECT remains a REJECT; an APPROVE remains an APPROVE.

### Phase 4: LOOP OR SURFACE

Read the merged critique from `research/[slug]/critique.md`. If a debate occurred, also read `research/[slug]/debate-summary.md`.

- If **APPROVED**: Update IDEAS.md status to "Evaluated". Summarize key findings and recommendation to the user. Mention that the full analysis is at `research/[slug]/README.md`. Surface ALL suggestions from critics as optional improvements the user may want to consider. **If the recommendation is KILL or PARK**, also surface the Stepping Stones & Pivots section prominently — these are the forward-looking outputs that make the research valuable beyond a binary verdict. Log any promising pivot directions to `research/IDEAS.md` as "Captured" entries. If a debate occurred, include key debate insights in the summary.

- If **REJECTED — trivial fix**: A fix is "trivial" when ALL of the following are true: (a) the fix requires adding or editing ≤2 paragraphs, (b) the fix is factual/explicit (e.g., stating "none found" or adding a likelihood rating), not analytical, and (c) no new research or web searches are needed. If trivial: the orchestrator makes the edit directly to README.md, then re-runs Phase 3 critics. Do NOT spawn a full researcher sub-agent for trivial fixes.

- If **REJECTED — substantive fix** (attempt 1 or 2): Go back to Phase 2 with a new researcher sub-agent, including only the **veto items** as mandatory fixes. Suggestions from critics are passed along as optional improvements the researcher may incorporate. Include debate context if available. Then repeat Phase 3 with fresh critics.

- If **REJECTED** (attempt 3 — final): Update IDEAS.md status to "Evaluated (with caveats)". Surface the analysis to the user WITH the critic's unresolved vetoes. Be transparent: "The critics flagged these issues that weren't fully resolved: [list]". Include debate summary if available.

## Structural Rules (from Team of Rivals architecture)

- **Context isolation**: The CRITIC must never see the researcher's reasoning — only the final README.md and the criteria. The RESEARCHER on revision receives the critic's feedback but NOT the critic's internal evaluation logic.
- **Absolute veto**: A critic's veto cannot be overridden. Never let the researcher argue back. (Suggestions are not vetoes — they are optional.)
- **Fresh context**: Each sub-agent gets a fresh context. Do not carry over conversation history between phases.
- **Pre-declared criteria**: Criteria are defined BEFORE research begins (Phase 1) and cannot be modified after.
- **Transparency**: Log the number of research iterations, the matrix configuration (models × personas), and calibration data in the final summary so the user knows the full evaluation context.

## Calibration

Every critic run is logged to `calibration.jsonl` (one JSON object per line) in the user's working directory. This file accumulates across all research runs and enables bias analysis over time.

**Fields per entry:**
```json
{
  "timestamp": "2026-02-18T14:30:00Z",
  "slug": "ai-tutoring-platform",
  "model": "GPT",
  "persona": "skeptic",
  "criteria_count": 29,
  "pass_count": 25,
  "fail_count": 4,
  "veto_count": 2,
  "suggestion_count": 3,
  "verdict": "REJECT"
}
```

Over time, this reveals patterns: which models are lenient, which personas are harsh, which combinations catch real issues vs. noise. Use this to tune model selection and persona assignment.

## Lessons Learned

### From run 1 (AI Plumber, 2026-02-09) — 3 iterations
- **GPT is consistently more lenient than Sonnet as a critic.** GPT approved all 3 rounds; Sonnet caught 2 real issues. The GPT addendum in `models.md` addresses this with bias correction, steel-manning, and borderline-pass flagging.
- **Trivial fixes don't need a full researcher respawn.** Adding a single explicit paragraph wasted an Opus-tier sub-agent. The trivial fix heuristic above addresses this (all three conditions must be true).
- **Criteria that ask "identify X" should clarify what to do when X doesn't exist.** Template now says "if none, state explicitly that none were found."
- **Criteria count must be consistent across critics.** All critics now receive the exact count upfront.

### From run 2 (Solar Bitcoin Mining, 2026-02-10) — 1 iteration
- **Researcher agent fragility.** A researcher agent was killed after ~530K tokens of research with zero files written. All work lost. The researcher template now includes an "Incremental Writing" section requiring draft-early, update-often.
- **Idea-specific criteria are the highest-leverage step in Phase 1.** Adding 5 domain-specific criteria forced the researcher to answer the real kill/validate questions instead of generic analysis. Both critics noted these sections as strong.
- **"Common Critic Catches" in researcher template is working.** Zero failures on criteria that caused rejections in run 1.
- **GPT leniency may be masked by clear KILLs.** The real test will be an ambiguous idea where reasonable people could disagree.

### From run 3 (NanoClaw proposal, 2026-02-11) — applied to non-idea
- Team of Rivals works for proposals, plans, and documents — not just business ideas. The dual-critic pattern validated proposal weaknesses that led to 5 iterations of improvement.
