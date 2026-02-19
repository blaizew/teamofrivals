# Installation Instructions

Step-by-step setup for an AI agent (or human) to install Team of Rivals as a Claude Code skill.

## Prerequisites

- **Claude Code** installed and working (or any agent framework that supports sub-agents + file I/O)
- **Python 3.8+** (for the multi-model API caller — uses only stdlib, no pip installs needed)
- **At least one external API key** for multi-model critic coverage. Sub-agent models (Opus 4.6, Sonnet) work without any API key, but single-provider critics defeat the purpose of multi-model evaluation.

## Step 1: Copy Skill Files

Copy the entire `skill/` directory contents into your Claude Code skills directory. This includes the personas directory and model registry:

```bash
# From the team-of-rivals package root:
mkdir -p .claude/skills/research-idea/personas
cp skill/SKILL.md .claude/skills/research-idea/
cp skill/criteria-template.md .claude/skills/research-idea/
cp skill/researcher-prompt.md .claude/skills/research-idea/
cp skill/critic-prompt.md .claude/skills/research-idea/
cp skill/debate-prompt.md .claude/skills/research-idea/
cp skill/output-template.md .claude/skills/research-idea/
cp skill/config.md .claude/skills/research-idea/
cp skill/models.md .claude/skills/research-idea/
cp skill/personas/*.md .claude/skills/research-idea/personas/
```

## Step 2: Copy the Multi-Model API Script

```bash
mkdir -p scripts
cp scripts/ask-model.py scripts/
chmod +x scripts/ask-model.py
```

Verify it works:
```bash
python3 scripts/ask-model.py --help
```

You should see all four providers listed: `openai`, `gemini`, `xai`, `anthropic`.

## Step 3: Set Up API Keys

Create a `.env` file in your project root (add to `.gitignore`):

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```
# Sub-agent models (Opus 4.6, Sonnet) work without any API key.
# Add at least one external key for multi-model critic coverage.

# OpenAI (GPT-4.1)
OPENAI_API_KEY=sk-...

# xAI Grok
XAI_API_KEY=xai-...

# Anthropic (for calling specific Claude versions like Opus 4.5 via API)
ANTHROPIC_API_KEY=sk-ant-...

# Google Gemini
GEMINI_API_KEY=AI...
```

The `ask-model.py` script reads keys from `.env` automatically. No environment variable exports needed. Only models with configured keys will show as "available" during Phase 1.

## Step 4: Create Output Directory

```bash
mkdir -p research
```

The skill writes all output to `research/[idea-slug]/`. You should also create an `IDEAS.md` file to track evaluated ideas:

```bash
cat > research/IDEAS.md << 'EOF'
# Ideas Log

| Date | Idea | Status | Recommendation | Link |
|---|---|---|---|---|
EOF
```

## Step 5: Customize Config

Edit `.claude/skills/research-idea/config.md` with your context:

- **Your existing projects** — the researcher will compare new ideas against your current portfolio
- **Your priorities** — what matters to you (revenue speed, impact, learning, etc.)
- **Your constraints** — time, capital, skills, location
- **Your strengths** — domain expertise, networks, unfair advantages

This file is read by the researcher sub-agent to make the analysis personally relevant rather than generic.

## Step 6: Customize Models and Personas (Optional)

**Models:** Edit `.claude/skills/research-idea/models.md` to add or remove models. Each model is an `## H2` section with type, provider, and env-key. You can also ask Claude Code: "Add Gemini as a critic model."

**Personas:** Add custom persona files to `.claude/skills/research-idea/personas/`. See `personas/README.md` for the format. Custom personas appear automatically during Phase 1 model/persona selection.

## Step 7: Register the Skill

If your Claude Code setup uses a skill routing system, add this to your main CLAUDE.md or skill registry:

```markdown
### Skills
- **`/research-idea [idea]`** — Team of Rivals evaluation (Planner → Opus Researcher → matrix Critics). See `.claude/skills/research-idea/`.
```

## Step 8: Verify Installation

Run a quick test:

```
/research-idea "A subscription service that delivers fresh flowers to offices weekly"
```

You should see:
1. The orchestrator logging the idea and creating criteria
2. Model discovery — available models listed based on configured API keys
3. Persona selection — 8 default personas offered (selecting none is valid)
4. A researcher sub-agent spawning and doing web research
5. Critics evaluating in parallel (matrix of models × personas)
6. A final recommendation surfaced to you

If an API critic fails, check that the corresponding key is set in `.env`. If the researcher seems shallow, ensure your Claude Code is using an Opus-tier model for sub-agents.

## Troubleshooting

### "API key not found"
- Ensure `.env` is in the directory where `ask-model.py` expects it (default: current directory, then `~/Claude/.env` as fallback)
- Models with missing API keys are shown as "not configured" during Phase 1 — they won't be selected

### API critic times out
- The script has a 300-second timeout. For very long analyses (500+ lines), the full README must be inlined into the API prompt. If this exceeds the model's context window, consider truncating to the first 400 lines.

### Researcher produces shallow analysis
- Ensure the sub-agent has web search access (Claude Code's WebSearch tool)
- Check that the researcher prompt template wasn't truncated during copy
- The researcher prompt includes an "Incremental Writing" section — if the agent crashes mid-run, partial work should be on disk at `research/[slug]/README.md`

### Both critics approve on first round
- This is fine for obviously good or obviously bad ideas
- The real test is an ambiguous idea where reasonable people could disagree
- If you suspect the critics are being too lenient, add more idea-specific criteria in Phase 1 or enable the Skeptic persona

### Critic JSON output is malformed
- API models occasionally wrap JSON in markdown code fences. The orchestrator should strip these before parsing.
- If a critic returns non-JSON output, the orchestrator should log the raw output and flag it for manual review.

### Debate round doesn't trigger
- Debate only triggers when critics DISAGREE on at least one criterion. If all critics agree (all pass or all fail each criterion), no debate is needed.

## Updating

When updating the skill from a new version of this package:
1. Back up your `config.md` and any custom persona files (they contain your customizations)
2. Copy new versions of all other files (including `models.md` for new default models)
3. Restore your `config.md` and custom personas
4. Check the changelog in SKILL.md's "Lessons Learned" section for new patterns
