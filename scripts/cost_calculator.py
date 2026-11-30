"""Deterministic LLM inference cost model and hosted vs. self-hosted break-even calculator."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from typing import Optional


@dataclass(frozen=True)
class WorkloadProfile:
    """Normalized daily token workload and reliability assumptions."""

    input_tokens_per_day: float
    output_tokens_per_day: float
    requests_per_day: Optional[float] = None
    days_per_month: int = 30
    cache_hit_rate: float = 0.0
    cached_input_discount: float = 0.5
    retry_rate: float = 0.0

    def validate(self) -> None:
        """Validate positive numeric ranges and rate bounds."""
        if not math.isfinite(self.input_tokens_per_day) or self.input_tokens_per_day <= 0:
            raise ValueError("input_tokens_per_day must be a positive finite number.")
        if not math.isfinite(self.output_tokens_per_day) or self.output_tokens_per_day < 0:
            raise ValueError("output_tokens_per_day must be a non-negative finite number.")
        if self.input_tokens_per_day + self.output_tokens_per_day <= 0:
            raise ValueError("Total daily tokens must be positive.")
        if self.requests_per_day is not None and (
            not math.isfinite(self.requests_per_day) or self.requests_per_day <= 0
        ):
            raise ValueError("requests_per_day must be positive when provided.")
        if self.days_per_month <= 0:
            raise ValueError("days_per_month must be a positive integer.")
        if not (0.0 <= self.cache_hit_rate <= 1.0):
            raise ValueError("cache_hit_rate must be between 0.0 and 1.0.")
        if not (0.0 <= self.cached_input_discount <= 1.0):
            raise ValueError("cached_input_discount must be between 0.0 and 1.0.")
        if not (0.0 <= self.retry_rate < 1.0):
            raise ValueError("retry_rate must be in [0.0, 1.0).")


@dataclass(frozen=True)
class HostedPricing:
    """Hosted API pricing per 1M tokens."""

    name: str
    input_price_per_1m: Optional[float]
    output_price_per_1m: Optional[float]
    currency: str = "USD"
    fx_to_usd: Optional[float] = None

    def is_priced(self) -> bool:
        """Return True only when both input and output prices are supplied."""
        return self.input_price_per_1m is not None and self.output_price_per_1m is not None

    def validate_and_normalize_usd(self) -> tuple[float, float]:
        """Validate prices and currency, returning (input_usd_per_1m, output_usd_per_1m)."""
        if not self.is_priced():
            raise ValueError(f"Candidate '{self.name}' is unpriced: missing input or output price.")
        assert self.input_price_per_1m is not None and self.output_price_per_1m is not None
        if self.input_price_per_1m < 0 or self.output_price_per_1m < 0:
            raise ValueError(f"Candidate '{self.name}' has negative token pricing.")
        currency_upper = self.currency.strip().upper()
        if currency_upper == "USD":
            factor = 1.0
        elif self.fx_to_usd is not None and self.fx_to_usd > 0:
            factor = self.fx_to_usd
        else:
            raise ValueError(
                f"Mixed currency '{self.currency}' for '{self.name}' requires a positive fx_to_usd rate."
            )
        return self.input_price_per_1m * factor, self.output_price_per_1m * factor


@dataclass(frozen=True)
class CostEstimate:
    """Calculated hosted cost breakdown and optional self-hosted break-even."""

    candidate: str
    status: str
    daily_input_cost_usd: Optional[float]
    daily_output_cost_usd: Optional[float]
    daily_total_cost_usd: Optional[float]
    monthly_cost_usd: Optional[float]
    cost_per_request_usd: Optional[float]
    monthly_total_tokens: float
    self_hosted_monthly_usd: Optional[float]
    break_even_monthly_tokens: Optional[float]
    break_even_volume_multiplier: Optional[float]
    formula: str


@dataclass(frozen=True)
class SensitivityCase:
    """Single sensitivity scenario result."""

    scenario: str
    monthly_cost_usd: float
    delta_pct: float


def calculate_hosted_cost(
    workload: WorkloadProfile,
    pricing: HostedPricing,
    self_hosted_monthly_usd: Optional[float] = None,
) -> CostEstimate:
    """Calculate hosted cost, formulas, and self-hosted break-even volume."""
    workload.validate()
    if self_hosted_monthly_usd is not None and (
        not math.isfinite(self_hosted_monthly_usd) or self_hosted_monthly_usd <= 0
    ):
        raise ValueError("self_hosted_monthly_usd must be positive when provided.")

    retry_multiplier = 1.0 + workload.retry_rate
    effective_input_daily = (
        workload.input_tokens_per_day
        * retry_multiplier
        * (1.0 - workload.cache_hit_rate * workload.cached_input_discount)
    )
    effective_output_daily = workload.output_tokens_per_day * retry_multiplier
    monthly_total_tokens = (
        workload.input_tokens_per_day + workload.output_tokens_per_day
    ) * workload.days_per_month

    if not pricing.is_priced():
        return CostEstimate(
            candidate=pricing.name,
            status="unpriced",
            daily_input_cost_usd=None,
            daily_output_cost_usd=None,
            daily_total_cost_usd=None,
            monthly_cost_usd=None,
            cost_per_request_usd=None,
            monthly_total_tokens=monthly_total_tokens,
            self_hosted_monthly_usd=self_hosted_monthly_usd,
            break_even_monthly_tokens=None,
            break_even_volume_multiplier=None,
            formula="unpriced: missing input or output price",
        )

    in_price_usd, out_price_usd = pricing.validate_and_normalize_usd()
    daily_in = (effective_input_daily / 1_000_000.0) * in_price_usd
    daily_out = (effective_output_daily / 1_000_000.0) * out_price_usd
    daily_total = daily_in + daily_out
    monthly_total = daily_total * workload.days_per_month
    cost_per_req = (
        daily_total / workload.requests_per_day if workload.requests_per_day else None
    )

    break_even_tokens: Optional[float] = None
    break_even_mult: Optional[float] = None
    if self_hosted_monthly_usd is not None and monthly_total > 0:
        break_even_mult = self_hosted_monthly_usd / monthly_total
        break_even_tokens = monthly_total_tokens * break_even_mult

    formula = (
        f"({effective_input_daily:,.0f}/1e6 * ${in_price_usd:.4f}) + "
        f"({effective_output_daily:,.0f}/1e6 * ${out_price_usd:.4f}) = "
        f"${daily_total:.4f}/day * {workload.days_per_month}d = ${monthly_total:.2f}/mo"
    )

    return CostEstimate(
        candidate=pricing.name,
        status="priced",
        daily_input_cost_usd=round(daily_in, 6),
        daily_output_cost_usd=round(daily_out, 6),
        daily_total_cost_usd=round(daily_total, 6),
        monthly_cost_usd=round(monthly_total, 2),
        cost_per_request_usd=round(cost_per_req, 6) if cost_per_req is not None else None,
        monthly_total_tokens=monthly_total_tokens,
        self_hosted_monthly_usd=self_hosted_monthly_usd,
        break_even_monthly_tokens=round(break_even_tokens, 0) if break_even_tokens is not None else None,
        break_even_volume_multiplier=round(break_even_mult, 2) if break_even_mult is not None else None,
        formula=formula,
    )


def run_sensitivity_suite(
    workload: WorkloadProfile,
    pricing: HostedPricing,
) -> list[SensitivityCase]:
    """Run standard sensitivity cases against the baseline workload."""
    base = calculate_hosted_cost(workload, pricing)
    if base.monthly_cost_usd is None or base.monthly_cost_usd == 0:
        return []

    scenarios: list[tuple[str, WorkloadProfile, HostedPricing]] = [
        (
            "Traffic +50%",
            WorkloadProfile(
                input_tokens_per_day=workload.input_tokens_per_day * 1.5,
                output_tokens_per_day=workload.output_tokens_per_day * 1.5,
                requests_per_day=workload.requests_per_day * 1.5 if workload.requests_per_day else None,
                days_per_month=workload.days_per_month,
                cache_hit_rate=workload.cache_hit_rate,
                cached_input_discount=workload.cached_input_discount,
                retry_rate=workload.retry_rate,
            ),
            pricing,
        ),
        (
            "Output tokens +30%",
            WorkloadProfile(
                input_tokens_per_day=workload.input_tokens_per_day,
                output_tokens_per_day=workload.output_tokens_per_day * 1.3,
                requests_per_day=workload.requests_per_day,
                days_per_month=workload.days_per_month,
                cache_hit_rate=workload.cache_hit_rate,
                cached_input_discount=workload.cached_input_discount,
                retry_rate=workload.retry_rate,
            ),
            pricing,
        ),
        (
            "Cache hit rate 40%",
            WorkloadProfile(
                input_tokens_per_day=workload.input_tokens_per_day,
                output_tokens_per_day=workload.output_tokens_per_day,
                requests_per_day=workload.requests_per_day,
                days_per_month=workload.days_per_month,
                cache_hit_rate=0.40,
                cached_input_discount=workload.cached_input_discount,
                retry_rate=workload.retry_rate,
            ),
            pricing,
        ),
        (
            "Retry rate +10%",
            WorkloadProfile(
                input_tokens_per_day=workload.input_tokens_per_day,
                output_tokens_per_day=workload.output_tokens_per_day,
                requests_per_day=workload.requests_per_day,
                days_per_month=workload.days_per_month,
                cache_hit_rate=workload.cache_hit_rate,
                cached_input_discount=workload.cached_input_discount,
                retry_rate=min(0.99, workload.retry_rate + 0.10),
            ),
            pricing,
        ),
    ]

    results: list[SensitivityCase] = []
    for label, w, p in scenarios:
        est = calculate_hosted_cost(w, p)
        assert est.monthly_cost_usd is not None
        delta = ((est.monthly_cost_usd - base.monthly_cost_usd) / base.monthly_cost_usd) * 100.0
        results.append(
            SensitivityCase(
                scenario=label,
                monthly_cost_usd=est.monthly_cost_usd,
                delta_pct=round(delta, 2),
            )
        )
    return results


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Deterministic LLM inference cost and self-hosted break-even calculator."
    )
    parser.add_argument("--candidate", default="Hosted API — Model A", help="Candidate display name.")
    parser.add_argument("--input-tokens-per-day", type=float, required=True, help="Daily input tokens.")
    parser.add_argument("--output-tokens-per-day", type=float, required=True, help="Daily output tokens.")
    parser.add_argument("--requests-per-day", type=float, default=None, help="Optional daily request count.")
    parser.add_argument("--input-price", type=float, default=None, help="Input price per 1M tokens.")
    parser.add_argument("--output-price", type=float, default=None, help="Output price per 1M tokens.")
    parser.add_argument("--currency", default="USD", help="Price currency (default: USD).")
    parser.add_argument("--fx-to-usd", type=float, default=None, help="Conversion factor to USD if non-USD.")
    parser.add_argument("--days-per-month", type=int, default=30, help="Days per month (default: 30).")
    parser.add_argument("--cache-hit-rate", type=float, default=0.0, help="Input cache hit rate [0..1].")
    parser.add_argument("--retry-rate", type=float, default=0.0, help="Retry rate [0..1).")
    parser.add_argument(
        "--self-hosted-monthly",
        type=float,
        default=None,
        help="Optional fixed monthly USD cost for self-hosted baseline.",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown.")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point."""
    args = _build_parser().parse_args(argv)
    workload = WorkloadProfile(
        input_tokens_per_day=args.input_tokens_per_day,
        output_tokens_per_day=args.output_tokens_per_day,
        requests_per_day=args.requests_per_day,
        days_per_month=args.days_per_month,
        cache_hit_rate=args.cache_hit_rate,
        retry_rate=args.retry_rate,
    )
    pricing = HostedPricing(
        name=args.candidate,
        input_price_per_1m=args.input_price,
        output_price_per_1m=args.output_price,
        currency=args.currency,
        fx_to_usd=args.fx_to_usd,
    )
    estimate = calculate_hosted_cost(workload, pricing, args.self_hosted_monthly)
    sensitivity = run_sensitivity_suite(workload, pricing) if estimate.status == "priced" else []

    if args.json:
        print(
            json.dumps(
                {
                    "estimate": asdict(estimate),
                    "sensitivity": [asdict(s) for s in sensitivity],
                },
                indent=2,
            )
        )
        return 0

    print(f"Candidate: {estimate.candidate} [{estimate.status}]")
    if estimate.status == "unpriced":
        print("Result: UNPRICED — supply both --input-price and --output-price.")
        return 0

    print(f"Daily cost:   ${estimate.daily_total_cost_usd:.2f} (in: ${estimate.daily_input_cost_usd:.2f}, out: ${estimate.daily_output_cost_usd:.2f})")
    print(f"Monthly cost: ${estimate.monthly_cost_usd:.2f} ({workload.days_per_month} days, {estimate.monthly_total_tokens:,.0f} tokens)")
    if estimate.cost_per_request_usd is not None:
        print(f"Cost/request: ${estimate.cost_per_request_usd:.6f}")
    if estimate.break_even_monthly_tokens is not None and estimate.break_even_volume_multiplier is not None:
        print(
            f"Break-even:   {estimate.break_even_monthly_tokens:,.0f} tokens/mo "
            f"({estimate.break_even_volume_multiplier:.2f}x current volume vs ${estimate.self_hosted_monthly_usd:.2f}/mo self-hosted)"
        )
    print(f"Formula:      {estimate.formula}")
    if sensitivity:
        print("\nSensitivity:")
        for case in sensitivity:
            print(f"  - {case.scenario:<20} ${case.monthly_cost_usd:>8.2f}/mo ({case.delta_pct:+.2f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
