# Personas

Personas define **how** a critic evaluates — the lens, biases, and key questions they bring to the analysis. They do NOT change **what** is evaluated (that's `criteria-template.md`) or **who** evaluates (that's `models.md`).

## How Personas Work

When a persona is assigned to a critic run, the persona file contents are injected as a system prompt (for API models) or prepended to the critic prompt (for sub-agent models). The critic then evaluates all criteria through that persona's lens.

Personas affect **borderline calls**, not clear-cut criteria. A market size that's unsourced fails regardless of persona. But whether a 15% margin is "adequate" depends on whether you're thinking like an accountant (probably not) or a builder (maybe, if growth is fast enough).

## Creating Custom Personas

Add a `.md` file to this directory. Follow this format:

```markdown
# [Persona Name]

## Identity

Who you are and what you care about most.

## Evaluation Lens

How your perspective changes the way you evaluate research. What you scrutinize more heavily, what you're more forgiving of.

## Key Questions

The 3-5 questions you always ask when evaluating an idea. These should be questions that OTHER personas might not ask.

## Borderline Bias

When a criterion is borderline (could go either way), which direction do you lean and why?
```

## Default Personas

### Archetypes
- **Skeptic** — assumes failure, demands evidence, fails borderline calls
- **Builder** — "how would I actually build this in 90 days?"
- **Accountant** — unit economics, margins, capital efficiency
- **Customer Advocate** — end user perspective, adoption friction, demand evidence

### Celebrity Overlays
- **Steve Jobs** — product obsession, simplicity, "would anyone love this?"
- **Warren Buffett** — moats, durable advantage, pricing power
- **Elon Musk** — first principles, 10x ambition, scale economics
- **Jeff Bezos** — customer obsession, working backwards, flywheel thinking

## Notes

- Selecting zero personas is valid and backward-compatible (identical to current behavior).
- Celebrity personas are overlays on the core critic logic — they add a perspective, they don't replace the evaluation framework.
- Persona observations go in the `persona_observations` array in the critic's JSON output.
