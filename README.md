# InferenceCost Architect — LLM Cost Review

**Know what your LLM will cost per month before you ship it — hosted vs self-hosted, with the break-even volume where self-hosting starts to win.**

- **Agensi:** https://agensi.io/skills/inferencecost-architect-llm-cost-review — Free — was $79, made free 30 Nov 2026
- **Version:** 1.2.0 (senior rework; was 1.1.0 in the live SKILL.md file)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

**GitHub:** [https://github.com/VIKRAM-1318/inferencecost-architect-llm-cost-review](https://github.com/VIKRAM-1318/inferencecost-architect-llm-cost-review) — public repo with the skill's README and sample output.

## Who this is for

US AI engineers, ML platform teams, and technical founders choosing how to serve an LLM in production. Prices are in US dollars throughout.

## What you get

A gated, evidence-first workflow that returns a verdict (PASS / CONDITIONAL / BLOCKED / UNKNOWN) with a findings table, the evidence behind each finding, and a concrete fix or next step for each one. Unknowns are marked UNKNOWN — never passed.

## Sample input

- Workload: 1,000,000 input tokens and 200,000 output tokens per day (fictional example)
- Candidates: hosted API Model A at $2.50 per 1M input tokens and $10.00 per 1M output tokens; self-hosted, 1 GPU, illustrative fixed cost $900/month
- Constraints: p95 latency target and cache-hit monitoring (supplied benchmark, not measured here)

## Sample output

*Example — illustrative numbers only, not a real client result.*

| Scenario | Input / day | Output / day | Daily cost | Monthly cost (30 days) |
|---|---:|---:|---:|---:|
| Hosted API — Model A | 1,000,000 tokens | 200,000 tokens | $4.50 | $135.00 |
| Self-hosted — 1 GPU, illustrative fixed cost | 1,000,000 tokens | 200,000 tokens | ~$30.00 fixed | $900.00 |
| Break-even volume (hosted = self-hosted) | ~6,700,000 tokens | ~1,300,000 tokens | ~$30.00 | $900.00 |

Daily hosted cost is $2.50 for input plus $2.00 for output, $4.50 per day, or $135.00 for a 30-day month. The review recommends the hosted API at this volume: it needs no GPU capacity, meets the stated latency target on the supplied benchmark, and costs far less than the self-hosted alternative. The self-hosted break-even is about 240M total tokens per month — roughly 6.7x current volume (36M tokens/month) — at which hosted spend would reach the $900/month fixed self-hosted cost.

**Verdict in this example:** choose the hosted API now, re-run the model when monthly volume approaches 240M tokens, and gate the rollout on p95 latency and cache-hit monitoring.

## How to run it

1. Install the skill on Agensi and load SKILL.md in your agent.
2. Supply your own real inputs (see "Sample input" above for the shape).
3. Follow the workflow in SKILL.md in order; do not skip the evidence step.
4. Read the verdict, then the findings, then the fixes.

## Honest limits

- Modelled values, not measured results. It does not call providers, run live benchmarks, or deploy infrastructure.
- Never estimate a price from memory — a scenario with no supplied price is marked unpriced.
- Do not promise savings, uptime, latency, or quality. Never describe modelled latency as measured.
- This skill can use Agensi tools (deep web search, Artificial Analysis cost per task) on Agensi's keys — quoted before any paid run; failed calls cost nothing.

## Rework notes

See REWORK-NOTES.md for exactly what changed in this senior rework, and CHANGELOG.md for the version history. Price, slug, and core purpose are unchanged.
