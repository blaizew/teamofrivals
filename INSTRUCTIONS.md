# Installation Instructions

Step-by-step setup for an AI agent (or human) to install Team of Rivals as a Claude Code skill.

## Prerequisites

- **Claude Code** installed and working (or any agent framework that supports sub-agents + file I/O)
- **Two external API keys** for the critics: OpenAI (`OPENAI_API_KEY`) and xAI (`XAI_API_KEY`)
- **Python 3.8+** (for the multi-model API caller — uses only stdlib, no pip installs needed)

## Step 1: Copy Skill Files

Copy the `skill/` directory contents into your Claude Code skills directory:

```bash
# From the team-of-rivals package root:
mkdir -p .claude/skills/research-idea
cp skill/SKILL.md .claude/skills/research-idea/
cp skill/criteria-template.md .claude/skills/research-idea/
cp skill/researcher-prompt.md .claude/skills/research-idea/
cp skill/critic-prompt.md .claude/skills/research-idea/
cp skill/output-template.md .claude/skills/research-idea/
cp skill/config.md .claude/skills/research-idea/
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

## Step 3: Set Up API Keys

Create a `.env` file in your project root (add to `.gitignore`):

```bash
cp scripts/.env.example .env
```

Edit `.env` and add your API keys:

```
# Required: at least one external model for the second critic
OPENAI_API_KEY=sk-...

# Optional: additional critic models
GEMINI_API_KEY=AI...
XAI_API_KEY=xai-...
```

The `ask-model.py` script reads keys from `.env` automatically. No environment variable exports needed.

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

## Step 6: Register the Skill

If your Claude Code setup uses a skill routing system, add this to your main CLAUDE.md or skill registry:

```markdown
### Skills
- **`/research-idea [idea]`** — Team of Rivals evaluation (Planner → Opus Researcher → dual Critics). See `.claude/skills/research-idea/`.
```

## Step 7: Verify Installation

Run a quick test:

```
/research-idea "A subscription service that delivers fresh flowers to offices weekly"
```

You should see:
1. The orchestrator logging the idea and creating criteria
2. A researcher sub-agent spawning and doing web research
3. Three critics evaluating in parallel (GPT, Sonnet, Grok)
4. A final recommendation surfaced to you

If the GPT critic fails, check your `OPENAI_API_KEY`. If the researcher seems shallow, ensure your Claude Code is using an Opus-tier model for sub-agents.

## Troubleshooting

### "API key not found"
- Ensure `.env` is in the directory where `ask-model.py` expects it (default: `~/Claude/.env`)
- To change the path, edit the `ENV_FILE` variable at the top of `ask-model.py`

### GPT critic times out
- The script has a 300-second timeout. For very long analyses (500+ lines), the full README must be inlined into the GPT prompt. If this exceeds the model's context window, consider truncating to the first 400 lines.

### Researcher produces shallow analysis
- Ensure the sub-agent has web search access (Claude Code's WebSearch tool)
- Check that the researcher prompt template wasn't truncated during copy
- The researcher prompt includes an "Incremental Writing" section — if the agent crashes mid-run, partial work should be on disk at `research/[slug]/README.md`

### Both critics approve on first round
- This is fine for obviously good or obviously bad ideas
- The real test is an ambiguous idea where reasonable people could disagree
- If you suspect the critics are being too lenient, add more idea-specific criteria in Phase 1

### Sonnet critic is stricter than GPT
- This is expected and by design. GPT has a documented leniency bias
- The GPT-Specific Addendum in `critic-prompt.md` partially corrects for this

## Updating

When updating the skill from a new version of this package:
1. Back up your `config.md` (it contains your customizations)
2. Copy new versions of all other files
3. Restore your `config.md`
4. Check the changelog in SKILL.md's "Lessons Learned" section for new patterns
