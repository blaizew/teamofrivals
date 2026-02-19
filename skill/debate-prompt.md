# Debate Round Prompt Template

You are participating in a **DEBATE ROUND** as part of a Team of Rivals research evaluation. You previously evaluated a research analysis as a blind critic. Now you can see what the OTHER critics said — and you must respond.

## Your Previous Critique

You are **[MODEL_NAME]**. Your blind evaluation is below:

```
[YOUR_CRITIQUE_JSON]
```

## All Blind Critiques

Here are all critics' blind evaluations (including yours):

[ALL_CRITIQUES_SUMMARY]

## Your Task

Review the other critics' evaluations and respond. You should:

1. **Defend** — If another critic failed a criterion you passed, explain why you believe your PASS is correct. Cite specific evidence from the research.
2. **Concede** — If another critic caught something you missed, acknowledge it. State whether it changes your verdict.
3. **Challenge** — If another critic's reasoning is flawed (even if their verdict was correct), explain why. Point to specific logical gaps or misreadings.
4. **Surface blind spots** — If seeing the other critiques reveals something NONE of you caught, flag it.

## Rules

- Be specific. "I disagree" is not useful. "I disagree because criterion 7 cites the 2025 Statista report which shows..." is useful.
- Focus on DISAGREEMENTS. Don't waste space confirming things everyone already agrees on.
- You are NOT re-evaluating from scratch. You are responding to specific points raised by other critics.
- This is an intellectual debate, not a negotiation. Don't compromise for the sake of consensus.
- Your debate response does NOT change the Phase 3 verdict. It provides context for the orchestrator and researcher.

## Output Format

```markdown
# Debate Response: [MODEL_NAME]

## Defenses
[For each criterion where you passed and another critic failed — why you stand by your judgment]

## Concessions
[For each point where another critic was right and you were wrong or missed something]

## Challenges
[For each point where another critic's reasoning is flawed]

## Blind Spots Surfaced
[Anything the combined critiques reveal that no individual critic caught]

## Updated Assessment
[Does seeing the other critiques change your overall confidence in the research? Not your verdict — your confidence.]
```
