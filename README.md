# InferenceCost Architect — LLM Serving Economics & Design Review

Know what your LLM workload will cost per month before shipping — comparing hosted APIs, dedicated endpoints, and self-hosted GPUs with an explicit break-even volume and sensitivity model.

- **Agensi:** https://agensi.io/skills/inferencecost-architect-llm-cost-review — **Free** (was $79, made free 30 Nov 2026)
- **Version:** 1.3 live on Agensi (30 Nov 2026)
- **License:** MIT — see [LICENSE](LICENSE)
- **GitHub:** https://github.com/VIKRAM-1318/inferencecost-architect-llm-serving-economics-design-review

## Project Overview

Choosing how to serve an LLM in production — hosted API, dedicated endpoint, or self-hosted GPU cluster — is an engineering and budget decision that breaks down when based on rough guesses. This repository combines:

1. **A structured design-review workflow (`SKILL.md`)** that converts workload profiles, candidate model prices, and quality/latency benchmarks into a transparent architecture decision record with rollout and rollback gates.
2. **A deterministic Python cost & break-even calculator (`scripts/cost_calculator.py`)** that validates workload inputs, enforces currency and pricing provenance rules, computes daily/monthly spend with explicit formulas, solves for the self-hosted break-even token volume, and runs sensitivity scenarios.

It does not call external providers, run live benchmarks, or provision infrastructure.

## Key Features

- **Cost per request & monthly spend** — calculated from input/output tokens, retry rates, cache hit discounts, and supplied prices with formulas and units exposed.
- **Three-way deployment comparison** — hosted API vs. dedicated endpoint vs. self-hosted across cost, peak capacity, latency evidence, operational burden, data residency, and recovery.
- **Break-even volume solver** — computes the exact monthly token volume and multiplier where hosted spend reaches the self-hosted fixed monthly cost.
- **Sensitivity analysis** — evaluates traffic growth (+50%), output-token inflation (+30%), 40% cache hit rate, and retry rate increases (+10%).
- **Strict input & provenance guards** — rejects zero/negative workloads, marks missing prices as `unpriced` instead of guessing, and requires an explicit FX rate for non-USD pricing.
- **Automated unit tests** — `pytest` suite (`tests/test_cost_calculator.py`) verifying arithmetic, validation, currency conversion, and CLI output.

## Architecture

```mermaid
flowchart TD
    A["Workload Profile & Pricing Inputs"] --> B["Input & Provenance Validator"]
    B -->|Invalid / Missing FX| C["Reject with Validation Error"]
    B -->|Missing Price| D["Mark Candidate UNPRICED"]
    B -->|Valid Inputs| E["Token & Cost Engine (Cache + Retry)"]
    E --> F["Break-Even Solver (Hosted vs Self-Hosted)"]
    E --> G["Sensitivity Suite (+Traffic, +Output, Cache, Retries)"]
    F --> H["Architecture Decision Record & Rollout Gates"]
    G --> H
```

## UI & CLI Output Preview

```text
+-----------------------------------------------------------------------------+
| InferenceCost Architect — Cost & Break-Even Summary                         |
+-----------------------------------------------------------------------------+
| Candidate    : Hosted API — Model A [priced]                                |
| Daily Cost   : $4.50  (Input: $2.50 | Output: $2.00)                        |
| Monthly Cost : $135.00 (30 days | 36,000,000 tokens)                        |
| Cost/Request : $0.004500                                                    |
| Break-Even   : 240,000,000 tokens/mo (6.67x current vs $900.00/mo GPU)      |
+-----------------------------------------------------------------------------+
| Sensitivity Scenarios                                                       |
|   Traffic +50%        ->  $202.50/mo  (+50.00%)                             |
|   Output tokens +30%  ->  $153.00/mo  (+13.33%)                             |
|   Cache hit rate 40%  ->  $120.00/mo  (-11.11%)                             |
|   Retry rate +10%     ->  $148.50/mo  (+10.00%)                             |
+-----------------------------------------------------------------------------+
```

## Repository Structure

```text
inferencecost-architect-llm-serving-economics-design-review/
├── SKILL.md                  # Structured design-review workflow & decision rules
├── README.md                 # Documentation, architecture, and usage guide
├── LICENSE                   # MIT License
├── CHANGELOG.md              # Version history
├── .gitignore                # Python, test cache, and environment ignores
├── scripts/
│   └── cost_calculator.py    # Deterministic cost & break-even CLI/library
├── tests/
│   └── test_cost_calculator.py # Pytest unit tests
├── docs/
│   └── PRODUCTION_GUIDE.md   # Operational safeguards & release checklist
├── examples/
│   └── TEST_CASES.md         # Acceptance scenarios
└── assets/
    └── proof-5-seven-free.png # Agensi listing screenshot
```

## Installation and Configuration

Python 3.10+ is required for the CLI calculator and test suite. No third-party runtime dependencies or provider API keys are needed.

```bash
git clone https://github.com/VIKRAM-1318/inferencecost-architect-llm-serving-economics-design-review.git
cd inferencecost-architect-llm-serving-economics-design-review
```

To run the unit tests, install `pytest`:

```bash
python -m pip install pytest
```

## Usage

### 1. Run the Deterministic Cost Calculator

```bash
python scripts/cost_calculator.py \
  --candidate "Hosted API — Model A" \
  --input-tokens-per-day 1000000 \
  --output-tokens-per-day 200000 \
  --requests-per-day 1000 \
  --input-price 2.50 \
  --output-price 10.00 \
  --self-hosted-monthly 900
```

Add `--json` for machine-readable output suitable for CI checks or dashboards.

### 2. Run the Full Architecture Design Review

1. Load `SKILL.md` in your tool-using engineering workflow or CLI.
2. Supply your workload profile, candidate pricing (with source and date), latency/quality benchmarks, and any self-hosted hardware assumptions.
3. Review the architecture decision record, rejected alternatives, sensitivity table, and rollout/rollback gates.

### Sample Comparison Output (Illustrative)

| Scenario | Input / day | Output / day | Daily cost | Monthly cost (30 days) |
|---|---:|---:|---:|---:|
| Hosted API — Model A | 1,000,000 tokens | 200,000 tokens | $4.50 | $135.00 |
| Self-hosted — 1 GPU, illustrative fixed cost | 1,000,000 tokens | 200,000 tokens | ~$30.00 fixed | $900.00 |
| Break-even volume (hosted = self-hosted) | ~6,700,000 tokens | ~1,300,000 tokens | ~$30.00 | $900.00 |

## Screenshots / Visuals

![Agensi listing proof: this skill is Free, with six other skills made free the same day](assets/proof-5-seven-free.png)

## Testing

Compile-check and run the full `pytest` suite:

```bash
python -m py_compile scripts/cost_calculator.py tests/test_cost_calculator.py
python -m pytest -v
```

All 11 unit tests verify the worked arithmetic, unpriced-candidate handling, invalid workload rejection, non-USD FX conversion, cache/retry adjustments, sensitivity cases, and JSON CLI output.

## Security

- No provider credentials are requested or stored.
- No external network calls or infrastructure deployments are performed.
- All numeric inputs are validated for finiteness and valid ranges before calculation.

## Limitations

- Modelled values are analytical estimates, not live benchmark measurements.
- Missing prices are marked `unpriced` and never estimated from memory.
- Self-hosted capacity requires explicit throughput, hardware, and utilisation inputs.

## License

MIT — see [LICENSE](LICENSE).
