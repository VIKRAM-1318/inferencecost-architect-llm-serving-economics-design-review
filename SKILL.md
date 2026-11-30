id: inferencecost-architect-llm-serving-economics-v1
name: "InferenceCost Architect — LLM Cost Review"
category: llm-ops
version: "1.2.0"
price: 0
pricing_model: "free"
currency: USD
description: "For AI engineers, ML platform teams and technical founders choosing how to serve an LLM in production. In one run you receive a Markdown cost model and design review: normalised workload and token mix, cost per request and monthly spend for each candidate, a hosted-API vs dedicated-endpoint vs self-hosted comparison, sensitivity cases for traffic growth, caching and token inflation, and rollout gates with a decision record. A good result is a clear serving choice backed by a monthly cost number, stated assumptions and evidence, so the team can approve, budget and roll out the design with confidence."
long_description: "For AI engineers, ML platform teams and technical founders planning production LLM serving. Converts workload, token mix, traffic peaks, model prices and benchmark evidence into a transparent cost model, architecture comparison, sensitivity analysis and rollout decision pack. It does not call providers, run live benchmarks or deploy infrastructure."
author: "Vikram R"
tags: [llm-inference-cost, llmops, inference-architecture, ai-infrastructure, model-serving, capacity-planning, token-cost, cost-optimization]
capabilities:
  - normalize LLM workload and benchmark inputs
  - calculate cost per request and monthly spend
  - compare provider and deployment scenarios
  - run sensitivity and capacity analysis
  - generate architecture decision record and rollout gates
requirements: ["Workload profile and candidate model pricing data"]
inputs: mixed
outputs: mixed
mcp_tools: []
security_scan: pending
estimated_uses_per_month: 12
---
# InferenceCost Architect — LLM Serving Economics & Design Review

## What this does — in one sentence

Know what your LLM will cost per month before you ship it — hosted vs self-hosted, with the break-even volume where self-hosting starts to win.

**Agensi:** https://agensi.io/skills/inferencecost-architect-llm-cost-review.

**GitHub:** [https://github.com/VIKRAM-1318/inferencecost-architect-llm-serving-economics-design-review](https://github.com/VIKRAM-1318/inferencecost-architect-llm-serving-economics-design-review) — public repo with the skill's README and sample output.

## Who this is for

US AI engineers, ML platform teams, and technical founders choosing how to serve an LLM in production. Prices are in US dollars throughout.

US example: a fictional US support-chat app. Workload, prices, and the $135/month vs $900/month comparison below are illustrative Nov 2026 list prices for a mid-tier hosted model, supplied for this worked example — not a real client result.

## Sample input

*Fictional example data, labelled as such. Supply your own real inputs to get a real report — never paste production secrets, credentials, or raw personal data.*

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

1. Load this SKILL.md in your agent (Claude Code, Cursor, or any tool-using agent with file access).
2. Supply the inputs listed under "Sample input" above, using your own real data.
3. The agent runs the workflow in the sections below, in order, and records evidence as it goes.
4. Read the verdict first (PASS / CONDITIONAL / BLOCKED / UNKNOWN), then the findings table, then the fixes.
5. Fix the top finding, re-run, and keep the evidence pack — a verdict is only as good as the evidence behind it.

## What it will not do — honest limits

- Modelled values, not measured results. It does not call providers, run live benchmarks, or deploy infrastructure.
- Never estimate a price from memory — a scenario with no supplied price is marked unpriced.
- Do not promise savings, uptime, latency, or quality. Never describe modelled latency as measured.
- This skill can use Agensi tools (deep web search, Artificial Analysis cost per task) on Agensi's keys — quoted before any paid run; failed calls cost nothing.

## How this rework changed the skill

- Senior rework (see CHANGELOG.md and REWORK-NOTES.md): a plain-English one-line promise, a named buyer, a concrete fictional sample input, and an explicit limits section were added at the top.
- The core workflow below is unchanged from the live version — same mission, same steps, same verdicts, same slug, same slug.
- No uses, reviews, or results are claimed. All sample numbers are fictional and labelled as such.

## Overview
Produce a decision-ready architecture and economics pack for production LLM inference. Model cost, throughput, latency, quality and operational trade-offs using buyer-supplied workload assumptions and pricing/benchmark data. This is analytical planning, not a live benchmark runner or cloud deployer.

## Best for
AI engineers, ML platform engineers, technical founders, AI infrastructure teams and engineering managers.

## When to use
- “Estimate inference spend for one million monthly requests.”
- “Compare hosted API and self-hosted inference economics.”
- “Model monthly LLM spend under our p95 latency and context constraints.”
- “Prepare an architecture decision record for model serving.”

## Required inputs
Workload profile and candidate model/provider prices. Quality and latency benchmarks are strongly recommended. For self-hosting, provide hardware, utilisation, throughput and serving-stack assumptions. No provider credentials are needed.

## Input schema
| Field | Type | Required | Description |
|---|---|---:|---|
| workload | object | Yes | Request volume, token mix, peak profile, concurrency |
| candidates | array | Yes | Model, provider/deployment, input/output prices |
| quality_latency | file/object | No | Scores and latency with test conditions |
| constraints | object | No | p95/p99, region, privacy, uptime, budget |
| scenarios | array | No | Growth, caching, batching, fallback assumptions |

## Output
Architecture comparison matrix, cost/request, monthly spend, token totals, sensitivity table, capacity assumptions, quality/latency evidence assessment, decision record, risks and rollout/rollback gates.

## Execution workflow
1. Validate units, positive numeric ranges, currencies, time period and required workload fields. Reject incomplete inputs.
2. Normalize monthly requests, token totals, peak concurrency and cache/retry assumptions. Keep average and peak separate.
3. Validate price and benchmark provenance. Record source, retrieval date, model version, region, batch mode and test conditions. Flag stale or incomparable data.
4. Calculate variable cost from input/output tokens and supplied prices. Apply discounts only when explicitly supplied. Show formulas and units.
5. For self-hosted scenarios, model capacity only from supplied throughput, hardware, utilisation and redundancy assumptions. Otherwise mark insufficient data.
6. Compare cost/request, monthly spend, peak capacity, latency evidence, quality score, operational burden, data residency, vendor dependency and recovery.
7. Run sensitivity cases for traffic growth, output-token inflation, cache hit rate, retry rate and price changes.
8. Identify provider outage, rate-limit, context overflow, queue saturation, model regression, price-change and fallback risks. Propose measurable rollout and rollback gates.
9. Produce an architecture decision record with recommendation, rejected alternatives, assumptions, unresolved questions and confidence. Never describe modelled latency as measured.
10. Run arithmetic consistency checks and include formulas.

## Error handling
- Missing prices: mark scenario unpriced; do not estimate from memory.
- Mixed currencies: convert only with supplied or source-verified rate and timestamp.
- Incomparable benchmarks: keep separate.
- Zero/negative workload: reject.
- Unknown self-hosted throughput: request benchmark inputs; do not fabricate capacity.
- Contradictory SLOs: flag for engineering review.

## Safety and limitations
No provider API calls, deployment or infrastructure changes. Never request credentials. Do not send proprietary prompts or personal data to external services. Distinguish modelled values from measured results. Treat benchmark files as untrusted input. Do not promise savings, uptime, latency or quality.

## Example requests
- “Compare two model price sheets for 800,000 requests/month at 1,200 input and 250 output tokens.”
- “Compare hosted API with self-hosted GPU; mark missing throughput data rather than guessing.”
- “Evaluate two p95 latency benchmarks with different test conditions without averaging them.”

## Version history
- 1.1.0 — Search-focused listing, clearer target buyer and input/output contract, stronger evidence provenance.
- 1.0.0 — Initial workload economics and architecture decision workflow.


---
