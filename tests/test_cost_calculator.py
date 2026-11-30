"""Unit tests for the LLM inference cost calculator."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cost_calculator import (
    HostedPricing,
    WorkloadProfile,
    calculate_hosted_cost,
    main,
    run_sensitivity_suite,
)


def test_worked_example_matches_skill_arithmetic() -> None:
    workload = WorkloadProfile(
        input_tokens_per_day=1_000_000,
        output_tokens_per_day=200_000,
        requests_per_day=1_000,
        days_per_month=30,
    )
    pricing = HostedPricing(
        name="Hosted API — Model A",
        input_price_per_1m=2.50,
        output_price_per_1m=10.00,
    )
    est = calculate_hosted_cost(workload, pricing, self_hosted_monthly_usd=900.0)
    assert est.status == "priced"
    assert est.daily_input_cost_usd == pytest.approx(2.50)
    assert est.daily_output_cost_usd == pytest.approx(2.00)
    assert est.daily_total_cost_usd == pytest.approx(4.50)
    assert est.monthly_cost_usd == pytest.approx(135.00)
    assert est.cost_per_request_usd == pytest.approx(0.0045)
    assert est.monthly_total_tokens == 36_000_000
    assert est.break_even_volume_multiplier == pytest.approx(6.67, abs=0.01)
    assert est.break_even_monthly_tokens == pytest.approx(240_000_000, rel=1e-4)


def test_missing_price_marks_unpriced() -> None:
    workload = WorkloadProfile(input_tokens_per_day=500_000, output_tokens_per_day=100_000)
    pricing = HostedPricing(name="Unknown Candidate", input_price_per_1m=2.50, output_price_per_1m=None)
    est = calculate_hosted_cost(workload, pricing)
    assert est.status == "unpriced"
    assert est.monthly_cost_usd is None
    assert "unpriced" in est.formula


@pytest.mark.parametrize(
    "bad_workload",
    [
        WorkloadProfile(input_tokens_per_day=0, output_tokens_per_day=100),
        WorkloadProfile(input_tokens_per_day=-10, output_tokens_per_day=100),
        WorkloadProfile(input_tokens_per_day=100, output_tokens_per_day=-1),
        WorkloadProfile(input_tokens_per_day=100, output_tokens_per_day=100, cache_hit_rate=1.5),
        WorkloadProfile(input_tokens_per_day=100, output_tokens_per_day=100, retry_rate=1.0),
    ],
)
def test_invalid_workload_rejected(bad_workload: WorkloadProfile) -> None:
    pricing = HostedPricing(name="Model", input_price_per_1m=1.0, output_price_per_1m=2.0)
    with pytest.raises(ValueError):
        calculate_hosted_cost(bad_workload, pricing)


def test_mixed_currency_requires_fx_rate() -> None:
    workload = WorkloadProfile(input_tokens_per_day=1_000_000, output_tokens_per_day=0)
    no_fx = HostedPricing(name="EUR Model", input_price_per_1m=2.0, output_price_per_1m=4.0, currency="EUR")
    with pytest.raises(ValueError, match="fx_to_usd"):
        calculate_hosted_cost(workload, no_fx)

    with_fx = HostedPricing(
        name="EUR Model", input_price_per_1m=2.0, output_price_per_1m=4.0, currency="EUR", fx_to_usd=1.10
    )
    est = calculate_hosted_cost(workload, with_fx)
    assert est.daily_total_cost_usd == pytest.approx(2.20)


def test_cache_and_retry_adjustments() -> None:
    workload = WorkloadProfile(
        input_tokens_per_day=1_000_000,
        output_tokens_per_day=0,
        cache_hit_rate=0.5,
        cached_input_discount=0.5,
        retry_rate=0.1,
        days_per_month=30,
    )
    pricing = HostedPricing(name="Model", input_price_per_1m=2.00, output_price_per_1m=4.00)
    est = calculate_hosted_cost(workload, pricing)
    # 1M * 1.1 * (1 - 0.5*0.5) = 825k effective input tokens/day -> $1.65/day -> $49.50/mo
    assert est.daily_total_cost_usd == pytest.approx(1.65)
    assert est.monthly_cost_usd == pytest.approx(49.50)


def test_sensitivity_suite_returns_four_cases() -> None:
    workload = WorkloadProfile(input_tokens_per_day=1_000_000, output_tokens_per_day=200_000)
    pricing = HostedPricing(name="Model", input_price_per_1m=2.50, output_price_per_1m=10.00)
    cases = run_sensitivity_suite(workload, pricing)
    assert len(cases) == 4
    assert cases[0].scenario == "Traffic +50%"
    assert cases[0].delta_pct == pytest.approx(50.0)


def test_cli_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(
        [
            "--input-tokens-per-day",
            "1000000",
            "--output-tokens-per-day",
            "200000",
            "--input-price",
            "2.5",
            "--output-price",
            "10.0",
            "--self-hosted-monthly",
            "900",
            "--json",
        ]
    )
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["estimate"]["monthly_cost_usd"] == 135.0
    assert payload["estimate"]["break_even_monthly_tokens"] == 240000000.0
    assert len(payload["sensitivity"]) == 4
