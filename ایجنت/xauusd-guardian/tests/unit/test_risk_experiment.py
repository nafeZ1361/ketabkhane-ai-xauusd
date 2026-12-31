from decimal import Decimal as D

import pytest

from guardian.domain.risk.experiment import (
    AdaptiveRules,
    RiskExperimentError,
    RiskExperimentSpec,
    TradeOutcome,
    compare_scenarios,
    run_experiment,
)


def test_percent_risk_baseline_025_percent():
    result = run_experiment(
        [TradeOutcome(D("-1"))],
        RiskExperimentSpec(initial_equity=D("10000"), risk_fraction=D("0.0025")),
    )
    assert result.net_pnl == D("-25.0000")
    assert result.final_equity == D("9975.0000")


def test_fixed_dollar_cap_binds_below_percent_cap():
    result = run_experiment(
        [TradeOutcome(D("-1"))],
        RiskExperimentSpec(
            initial_equity=D("10000"),
            risk_fraction=D("0.005"),
            fixed_trade_loss_cap=D("20"),
        ),
    )
    assert result.decisions[0].risk_budget == D("20")
    assert result.net_pnl == D("-20")


def test_equity_percent_cap_binds_below_fixed_cap():
    result = run_experiment(
        [TradeOutcome(D("-1"))],
        RiskExperimentSpec(
            initial_equity=D("10000"),
            risk_fraction=D("0.0025"),
            fixed_trade_loss_cap=D("100"),
        ),
    )
    assert result.decisions[0].risk_budget == D("25.0000")


def test_aggregate_risk_blocks_candidate_that_would_exceed_cap():
    result = run_experiment(
        [TradeOutcome(D("2"), concurrent_reserved_risk=D("80"))],
        RiskExperimentSpec(
            initial_equity=D("10000"),
            risk_fraction=D("0.0025"),
            aggregate_risk_fraction=D("0.01"),
        ),
    )
    assert result.accepted_trades == 0
    assert result.skipped_trades == 1
    assert result.decisions[0].reason == "AGGREGATE_RISK_CAP"
    assert result.final_equity == D("10000")


def test_aggregate_risk_allows_candidate_at_exact_boundary():
    result = run_experiment(
        [TradeOutcome(D("-1"), concurrent_reserved_risk=D("75"))],
        RiskExperimentSpec(
            initial_equity=D("10000"),
            risk_fraction=D("0.0025"),
            aggregate_risk_fraction=D("0.01"),
        ),
    )
    assert result.accepted_trades == 1
    assert result.decisions[0].risk_budget == D("25.0000")


def test_high_volatility_reduces_risk_not_increases_it():
    rules = AdaptiveRules(high_volatility_multiplier=D("0.4"))
    result = run_experiment(
        [TradeOutcome(D("-1"), high_volatility=True)],
        RiskExperimentSpec(D("10000"), risk_fraction=D("0.0025"), adaptive=rules),
    )
    assert result.decisions[0].adaptive_multiplier == D("0.4")
    assert result.decisions[0].risk_budget == D("10.000000")


def test_low_confidence_reduces_risk():
    rules = AdaptiveRules(low_confidence_multiplier=D("0.5"), minimum_signal_confidence=D("0.7"))
    result = run_experiment(
        [TradeOutcome(D("1"), signal_confidence=D("0.6"))],
        RiskExperimentSpec(D("10000"), adaptive=rules),
    )
    assert result.decisions[0].risk_budget == D("12.500000")


def test_drawdown_and_loss_streak_controls_apply():
    rules = AdaptiveRules(
        drawdown_multiplier=D("0.5"),
        drawdown_trigger=D("0.05"),
        loss_streak_multiplier=D("0.25"),
        loss_streak_trigger=2,
    )
    outcomes = [TradeOutcome(D("-1")), TradeOutcome(D("-1")), TradeOutcome(D("-1"))]
    result = run_experiment(outcomes, RiskExperimentSpec(D("10000"), adaptive=rules))
    assert result.decisions[0].adaptive_multiplier == D("1")
    assert result.decisions[1].adaptive_multiplier == D("1")
    assert result.decisions[2].adaptive_multiplier == D("0.25")
    assert result.max_consecutive_losses == 3


def test_cost_stress_is_deducted_in_r_units():
    base = [TradeOutcome(D("0.2"), cost_r=D("0.05"))]
    result = run_experiment(base, RiskExperimentSpec(D("10000"), risk_fraction=D("0.01")))
    assert result.net_pnl == D("15.0000")


def test_gap_loss_beyond_one_r_is_supported():
    result = run_experiment(
        [TradeOutcome(D("-1.4"))],
        RiskExperimentSpec(D("10000"), risk_fraction=D("0.01")),
    )
    assert result.net_pnl == D("-140.0000")


def test_metrics_are_consistent():
    result = run_experiment(
        [TradeOutcome(D("2")), TradeOutcome(D("-1")), TradeOutcome(D("1"))],
        RiskExperimentSpec(D("10000"), risk_fraction=D("0.01")),
    )
    assert result.accepted_trades == result.wins + result.losses
    assert result.max_drawdown > 0
    assert result.profit_factor is not None
    assert result.max_consecutive_losses == 1


def test_scenario_comparison_is_reproducible_and_keeps_same_outcomes():
    outcomes = [TradeOutcome(D("1")), TradeOutcome(D("-1")), TradeOutcome(D("0.5"))]
    scenarios = {
        "baseline_025": RiskExperimentSpec(D("10000"), risk_fraction=D("0.0025")),
        "fixed_cap": RiskExperimentSpec(D("10000"), risk_fraction=D("0.005"), fixed_trade_loss_cap=D("20")),
    }
    first = compare_scenarios(outcomes, scenarios)
    second = compare_scenarios(outcomes, scenarios)
    assert first["baseline_025"].as_dict() == second["baseline_025"].as_dict()
    assert first["fixed_cap"].as_dict() == second["fixed_cap"].as_dict()


@pytest.mark.parametrize("bad", [D("0"), D("-1"), D("NaN"), D("Infinity")])
def test_invalid_initial_equity_denied(bad):
    with pytest.raises(RiskExperimentError):
        RiskExperimentSpec(initial_equity=bad)


def test_missing_all_per_trade_caps_denied():
    with pytest.raises(RiskExperimentError):
        RiskExperimentSpec(D("10000"), risk_fraction=None)


def test_invalid_trade_input_denied():
    with pytest.raises(RiskExperimentError):
        TradeOutcome(D("1"), cost_r=D("-0.1"))
    with pytest.raises(RiskExperimentError):
        TradeOutcome(D("1"), signal_confidence=D("1.1"))
    with pytest.raises(RiskExperimentError):
        TradeOutcome(D("1"), concurrent_reserved_risk=D("-1"))


def test_empty_outcomes_and_scenarios_denied():
    with pytest.raises(RiskExperimentError):
        run_experiment([], RiskExperimentSpec(D("10000")))
    with pytest.raises(RiskExperimentError):
        compare_scenarios([TradeOutcome(D("1"))], {})


def test_ruin_boundary_remains_true_after_later_recovery():
    outcomes = [TradeOutcome(D("-1")) for _ in range(6)] + [TradeOutcome(D("2"))]
    result = run_experiment(
        outcomes,
        RiskExperimentSpec(D("10000"), risk_fraction=None, fixed_trade_loss_cap=D("1000")),
    )
    assert result.final_equity == D("6000")
    assert result.reached_50pct_ruin_boundary is True
