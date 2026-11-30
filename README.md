# InferenceCost Architect — LLM Cost Review

Know what your LLM will cost per month before you ship it — hosted vs self-hosted, with the break-even volume where self-hosting starts to win.

- **Agensi:** https://agensi.io/skills/inferencecost-architect-llm-cost-review — **Free** (was $79, made free 30 Nov 2026)
- **Version:** 1.3 live on Agensi (30 Nov 2026)
- **License:** MIT — see [LICENSE](LICENSE)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.
- **GitHub:** https://github.com/VIKRAM-1318/inferencecost-architect-llm-serving-economics-design-review

## Project Overview

Choosing how to serve an LLM in production — hosted API, dedicated endpoint, or self-hosted — is a money decision made too often on vibes. This skill turns it into arithmetic: it takes a workload profile (request volume, token mix, peak profile), candidate model prices, and quality/latency benchmarks, and produces a transparent cost model — cost per request and monthly spend for each candidate, a hosted vs self-hosted comparison, sensitivity cases for traffic growth, caching, and token inflation, and rollout gates with an architecture decision record. The result is a serving choice backed by a monthly cost number, stated assumptions, and evidence. It does not call providers, run live benchmarks, or deploy infrastructure.

## Key Features

- **Cost per request and monthly spend** — calculated from input/output tokens and supplied prices, with formulas and units shown.
- **Three-way comparison** — hosted API vs dedicated endpoint vs self-hosted, on cost/request, monthly spend, peak capacity, latency evidence, quality score, operational burden, data residency, vendor dependency, and recovery.
- **Break-even volume** — the monthly token volume at which hosted spend reaches the self-hosted fixed cost.
- **Sensitivity analysis** — traffic growth, output-token inflation, cache hit rate, retry rate, and price changes.
- **Capacity modelling** — self-hosted capacity modelled only from supplied throughput, hardware, utilisation, and redundancy assumptions; otherwise marked insufficient data.
- **Architecture decision record** — recommendation, rejected alternatives, assumptions, unresolved questions, and confidence, with measurable rollout and rollback gates.
- **Price provenance** — every price records its source, retrieval date, model version, region, and test conditions; stale or incomparable data is flagged, and a scenario with no supplied price is marked unpriced — never estimated from memory.

## Architecture

Execution workflow defined in `SKILL.md`, run in order:

1. Validate units, positive numeric ranges, currencies, time period, and required workload fields. Reject incomplete inputs.
2. Normalize monthly requests, token totals, peak concurrency, and cache/retry assumptions. Keep average and peak separate.
3. Validate price and benchmark provenance. Record source, retrieval date, model version, region, batch mode, and test conditions.
4. Calculate variable cost from input/output tokens and supplied prices. Apply discounts only when explicitly supplied. Show formulas and units.
5. For self-hosted scenarios, model capacity only from supplied throughput, hardware, utilisation, and redundancy assumptions.
6. Compare cost/request, monthly spend, peak capacity, latency evidence, quality score, operational burden, data residency, vendor dependency, and recovery.
7. Run sensitivity cases for traffic growth, output-token inflation, cache hit rate, retry rate, and price changes.
8. Identify provider outage, rate-limit, context overflow, queue saturation, model regression, price-change, and fallback risks. Propose measurable rollout and rollback gates.
9. Produce the architecture decision record. Never describe modelled latency as measured.

## Technology Stack

- **Workflow-only skill — no code ships in this repo.** The skill is a Markdown instruction set (`SKILL.md`) executed by an AI agent.
- **Runs on any tool-using AI agent** — the workflow is explicit steps with formulas and rule-based verdicts; it does not depend on model-specific suggestions, provider keys, or any particular model.
- **Optional Agensi tools:** the skill can use Agensi tools (deep web search, Artificial Analysis cost per task) on Agensi's keys — quoted before any paid run; failed calls cost nothing.
- **Output formats:** architecture comparison matrix, cost/request, monthly spend, token totals, sensitivity table, capacity assumptions, quality/latency evidence assessment, decision record, risks, and rollout/rollback gates.
- **Pre-existing repo folders (untouched by this update):** `docs/` and `examples/` from the original repo remain as they were.

## Repository Structure

```text
inferencecost-architect-llm-serving-economics-design-review/
├── SKILL.md                  # The Agensi skill: mission, workflow, verdicts
├── README.md                 # This file
├── LICENSE                   # MIT
├── CHANGELOG.md              # Version history
├── docs/                     # Pre-existing documentation (untouched by this update)
├── examples/                 # Pre-existing examples (untouched by this update)
└── assets/
    └── proof-5-seven-free.png  # Proof: skill listed Free on Agensi
```

> Note: the live Agensi listing uses the slug `inferencecost-architect-llm-cost-review`, and this repo keeps its original name `inferencecost-architect-llm-serving-economics-design-review`. Both point to the same skill.

## Installation and Configuration

There is nothing to install — this repo contains the skill text, not software. To use it:

1. Install the skill on Agensi (free) or load `SKILL.md` directly into your AI agent.
2. No environment variables, API keys, accounts, or dependencies are needed.
3. No provider credentials are needed — prices and benchmarks are supplied by the buyer.

## Usage

1. Load `SKILL.md` in your agent (Claude Code, Cursor, or any tool-using agent with file access).
2. Supply your own real inputs — never paste production secrets, credentials, or raw personal data:
   - Workload profile: request volume, token mix, peak profile, concurrency
   - Candidates: model, provider/deployment, input/output prices (with source and date)
   - Quality and latency benchmarks (strongly recommended), with test conditions
   - For self-hosting: hardware, utilisation, throughput, and serving-stack assumptions
   - Constraints: p95/p99 latency, region, privacy, uptime, budget
3. The agent runs the workflow in order and records evidence as it goes.
4. Read the decision record first — recommendation, rejected alternatives, assumptions, and confidence — then the cost tables and sensitivity cases.

### Verified sample output

Fictional example data only — a US support-chat app. Workload, prices, and the $135/month vs $900/month comparison are illustrative Nov 2026 list prices for a mid-tier hosted model, supplied for this worked example — not a real client result.

| Scenario | Input / day | Output / day | Daily cost | Monthly cost (30 days) |
|---|---:|---:|---:|---:|
| Hosted API — Model A | 1,000,000 tokens | 200,000 tokens | $4.50 | $135.00 |
| Self-hosted — 1 GPU, illustrative fixed cost | 1,000,000 tokens | 200,000 tokens | ~$30.00 fixed | $900.00 |
| Break-even volume (hosted = self-hosted) | ~6,700,000 tokens | ~1,300,000 tokens | ~$30.00 | $900.00 |

Daily hosted cost is $2.50 for input plus $2.00 for output — $4.50 per day, or $135.00 for a 30-day month. The review recommends the hosted API at this volume: it needs no GPU capacity, meets the stated latency target on the supplied benchmark, and costs far less than the self-hosted alternative. The self-hosted break-even is about 240M total tokens per month — roughly 6.7× current volume (36M tokens/month) — at which hosted spend would reach the $900/month fixed self-hosted cost.

**Verdict in this example:** choose the hosted API now, re-run the model when monthly volume approaches 240M tokens, and gate the rollout on p95 latency and cache-hit monitoring.

## Screenshots / Visuals

![Agensi listing proof: this skill is Free, with six other skills made free the same day](assets/proof-5-seven-free.png)

## Testing

There is no runnable script in this repo, so there is no automated test suite to run. Verification is by inspection against the skill's own rules:

- The sample output was checked arithmetically: $2.50 input + $2.00 output = $4.50/day = $135.00 per 30-day month; the break-even of ~240M tokens/month is ~6.7× the current 36M tokens/month, at which hosted spend reaches the $900/month self-hosted fixed cost.
- The recommendation follows the workflow's comparison rule (lower monthly spend at current volume, latency target met on the supplied benchmark) and the rollout is gated on p95 latency and cache-hit monitoring.

## Security

- No provider credentials are needed and none are stored. Prices and benchmarks are supplied by the buyer.
- No infrastructure is deployed and no provider is called by the skill itself.

## Limitations and Future Development

- Modelled values, not measured results. It does not call providers, run live benchmarks, or deploy infrastructure.
- Never estimate a price from memory — a scenario with no supplied price is marked unpriced.
- Do not promise savings, uptime, latency, or quality. Never describe modelled latency as measured.
- Not script-first: no runnable script ships with this skill yet — the workflow is executed by the agent following `SKILL.md`. A scripted cost-model calculator (tokens × prices, break-even solver) is the logical next addition; it does not exist yet.

## License

MIT — see [LICENSE](LICENSE).
