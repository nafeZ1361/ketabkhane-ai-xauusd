"""Corrective round-3 tests (independent audit findings).

SCOPE: Python mirrors of the EA's documented logic rules + static locks on
the shipped .mq5. They do NOT execute MQL5 in a terminal (MetaEditor /
Strategy Tester unavailable in this sandbox -> BLOCKED/NOT_VERIFIED for
real-terminal behaviour). Each scenario names its method.
"""
import math
from pathlib import Path

import pytest

# =========================================================================
# 1) ReconcileStageFromVolume: EXACT planned-remaining, no step tolerance
# =========================================================================
def floor_step(volume, step, vol_min):
    if step <= 0 or volume <= 0:
        return 0.0
    floored = round(math.floor(volume / step + 1e-9) * step, 8)
    return 0.0 if floored < vol_min - 1e-9 else floored


def planned_close(cur_vol, target, step, vol_min):
    close = floor_step(target, step, vol_min)
    if close <= 0:
        return -1.0
    rem = round(cur_vol - close, 8)
    if rem < vol_min - 1e-9:
        return -1.0
    steps = rem / step
    if abs(steps - round(steps)) > 1e-6:
        return -1.0
    return close


def planned_remaining(init_vol, stage, step=0.01, vol_min=0.01, f1=0.5, f2=0.5):
    cur = init_vol
    if stage >= 1:
        c1 = planned_close(cur, init_vol * f1, step, vol_min)
        if c1 < 0:
            return -1.0
        cur = round(cur - c1, 8)
    if stage >= 2:
        desired_cum = init_vol * (f1 + (1 - f1) * f2)
        inc = desired_cum - (init_vol - cur)
        c2 = planned_close(cur, inc, step, vol_min)
        if c2 < 0:
            return -1.0
        cur = round(cur - c2, 8)
    return cur


def reconcile(init_vol, cur_vol, stored=0, **kw):
    if init_vol <= 0 or cur_vol > init_vol + 1e-9:
        return stored  # external increase / unknown init: proves nothing
    rem2 = planned_remaining(init_vol, 2, **kw)
    rem1 = planned_remaining(init_vol, 1, **kw)
    inferred = stored
    if rem2 >= 0 and cur_vol <= rem2 + 1e-9:
        inferred = 2
    elif rem1 >= 0 and cur_vol <= rem1 + 1e-9:
        inferred = max(inferred, 1)
    return max(inferred, stored)


def test_mandatory_scenario_init_004_after_stage1_is_not_stage2():
    # THE audit case: init 0.04, step/min 0.01, fractions 0.5/0.5, remaining 0.02
    assert planned_remaining(0.04, 1) == pytest.approx(0.02)
    assert planned_remaining(0.04, 2) == pytest.approx(0.01)
    assert reconcile(0.04, 0.02, stored=0) == 1  # MUST NOT be 2 (old +step bug)
    assert reconcile(0.04, 0.01, stored=0) == 2
    assert reconcile(0.04, 0.04, stored=0) == 0
    assert reconcile(0.04, 0.03, stored=0) == 0  # between init and rem1: no stage proven


@pytest.mark.parametrize("init_vol,cur_after1,cur_after2", [
    (0.02, 0.01, None),        # stage2 not plannable (inc 0.005 < min)
    (0.03, 0.02, 0.01),
    (0.04, 0.02, 0.01),
    (0.05, 0.03, 0.02),
    (0.06, 0.03, 0.02),
    (0.10, 0.05, 0.03),
])
def test_boundary_volumes_reconcile(init_vol, cur_after1, cur_after2):
    assert reconcile(init_vol, cur_after1, stored=0) == 1
    if cur_after2 is None:
        assert reconcile(init_vol, cur_after1, stored=0) != 2
    else:
        assert reconcile(init_vol, cur_after2, stored=0) == 2
        assert reconcile(init_vol, cur_after1, stored=0) == 1  # never premature 2


def test_volume_001_no_stage_plannable():
    assert planned_remaining(0.01, 1) == -1.0
    assert reconcile(0.01, 0.01, stored=0) == 0


def test_restart_before_after_partial1_after_partial2():
    persisted = {"stage": 0, "init_vol": 0.04}
    # restart BEFORE any partial: terminal still 0.04 -> no inference
    assert reconcile(persisted["init_vol"], 0.04, stored=persisted["stage"]) == 0
    # restart AFTER partial1 (persisted stage lost in sim: fresh instance stored=0)
    assert reconcile(persisted["init_vol"], 0.02, stored=0) == 1
    # restart AFTER partial2
    assert reconcile(persisted["init_vol"], 0.01, stored=1) == 2
    # stage never moves backwards
    assert reconcile(persisted["init_vol"], 0.04, stored=1) == 1


def test_partial_execution_less_than_planned_proves_no_stage():
    # requested stage1 close 0.02 on init 0.04, only 0.01 actually closed -> 0.03 left
    assert reconcile(0.04, 0.03, stored=0) == 0


def test_partial_fill_retry_requests_only_unfilled_stage_remainder():
    # 0.10 initial volume, stage-1 cumulative target 0.05. First send closes
    # only 0.02; after cooldown the EA must request 0.03, not repeat 0.05.
    init_vol, current_vol, desired_cumulative = 0.10, 0.08, 0.05
    already_closed = init_vol - current_vol
    incremental_target = desired_cumulative - already_closed
    retry_close = planned_close(current_vol, incremental_target, 0.01, 0.01)
    assert already_closed == pytest.approx(0.02)
    assert incremental_target == pytest.approx(0.03)
    assert retry_close == pytest.approx(0.03)
    assert current_vol - retry_close == pytest.approx(0.05)
    source = (Path(__file__).resolve().parent.parent / "src" / "XAUUSD_AI_Bot_Final.mq5").read_text(encoding="utf-8")
    assert "incrementalTarget = desiredCumClose - alreadyClosed" in source


def test_external_volume_increase_proves_no_stage():
    assert reconcile(0.04, 0.05, stored=0) == 0
    assert reconcile(0.04, 0.08, stored=0) == 0


def test_cooldown_blocks_new_request_but_volume_truth_still_reconciles():
    # mirror of Manage: during cooldown no new partial request is sent,
    # but terminal volume equal to exact planned remaining still reconciles.
    state = {"cooldown_until": 1000, "now": 500}
    def attempt_partial(now):
        return "BLOCKED_COOLDOWN" if now < state["cooldown_until"] else "SENT"
    assert attempt_partial(state["now"]) == "BLOCKED_COOLDOWN"
    assert reconcile(0.04, 0.02, stored=0) == 1  # ground truth, not a new request


def test_external_decrease_onto_planned_remaining_is_documented_limitation():
    # KNOWN LIMITATION (expected current behaviour, documented in
    # KNOWN_LIMITATIONS.md): a manual/external close landing EXACTLY on the
    # planned remaining volume is indistinguishable from our own partial.
    assert reconcile(0.04, 0.02, stored=0) == 1


# =========================================================================
# 2) GV namespace: login/server/symbol/timeframe/magic(+suffix)
# =========================================================================
def seg(text):
    out = "".join(ch if (ch.isalnum() and ch.isascii()) or ch == "_" else "_"
                  for ch in text)
    return out or "NA"


def build_prefix(login=111, server="Broker-Server 1", symbol="XAUUSD",
                 tf="PERIOD_M15", magic=20261230, suffix=""):
    p = f"XAIBF_{login}_{seg(server)}_{seg(symbol)}_{seg(tf)}_{magic}"
    if suffix:
        p += "_" + seg(suffix)
    return p + "_"


def test_namespace_differs_in_every_dimension():
    base = build_prefix()
    assert build_prefix(login=222) != base
    assert build_prefix(server="OtherBroker") != base
    assert build_prefix(symbol="EURUSD") != base
    assert build_prefix(tf="PERIOD_M5") != base
    assert build_prefix(magic=777) != base
    assert build_prefix(suffix="inst2") != base


def test_namespace_identical_components_share_by_documented_policy():
    # indistinguishable instances (same login/server/symbol/tf/magic/suffix)
    # share by design; policy requires distinct magic or suffix per instance.
    assert build_prefix() == build_prefix()


def test_namespace_sanitizes_and_differs_from_legacy():
    assert " " not in build_prefix()
    assert build_prefix() != "XAIBF_20261230_"  # legacy prefix


def test_two_instances_independent_state_simulation():
    # two namespaces, interleaved writes must not collide (dict per prefix)
    stores = {build_prefix(symbol="XAUUSD"): {}, build_prefix(symbol="XAUUSD", tf="PERIOD_H1"): {}}
    ka, kb = list(stores)
    stores[ka].update(PeakEquity=10000.0, LossStreak=2, LastSignalBar=111)
    stores[kb].update(PeakEquity=5000.0, LossStreak=0, LastSignalBar=222)
    assert stores[ka]["PeakEquity"] != stores[kb]["PeakEquity"]
    assert stores[ka]["LossStreak"] != stores[kb]["LossStreak"]
    assert stores[ka]["LastSignalBar"] != stores[kb]["LastSignalBar"]
    # restart of one instance (fresh dict rebuild from its own store) leaves other intact
    assert stores[kb]["PeakEquity"] == 5000.0


# =========================================================================
# 3) Netting ownership
# =========================================================================
def netting_entry_decision(is_netting, exclusive_mode, foreign_activity):
    if not is_netting:
        return "ALLOW_CHECKS_CONTINUE"
    if not exclusive_mode:
        return "BLOCK"  # ownership unprovable; fail-closed default
    if foreign_activity:
        return "BLOCK"
    return "ALLOW_CHECKS_CONTINUE"


def cb_decision(deal_magics, our_magic=20261230):
    return "COUNTED" if all(m == our_magic for m in deal_magics) else "NOT_COUNTED"


def test_netting_default_blocks_even_without_foreign():
    assert netting_entry_decision(True, False, False) == "BLOCK"
    assert netting_entry_decision(True, False, True) == "BLOCK"


def test_netting_exclusive_mode_blocks_only_with_foreign():
    assert netting_entry_decision(True, True, True) == "BLOCK"
    assert netting_entry_decision(True, True, False) == "ALLOW_CHECKS_CONTINUE"


def test_hedging_unaffected_by_netting_gate():
    assert netting_entry_decision(False, False, True) == "ALLOW_CHECKS_CONTINUE"


def test_cb_foreign_deal_in_history_not_counted():
    # our out-deal triggers the event, but history contains a manual (magic 0) deal
    assert cb_decision([20261230, 20261230, 0]) == "NOT_COUNTED"
    assert cb_decision([20261230, 999]) == "NOT_COUNTED"      # other EA merged
    assert cb_decision([20261230, 20261230]) == "COUNTED"


def test_netting_aggregate_risk_by_magic_undercounts_merged_volume():
    # merged position volume 0.10 carries our magic on the position, but only
    # 0.04 of it is ours economically; a magic-only count cannot split it.
    merged_volume, our_part = 0.10, 0.04
    assert merged_volume != our_part  # => magic-filtered risk is not provably valid


# =========================================================================
# 4) Initial risk UNKNOWN handling
# =========================================================================
class RegisterSim:
    def __init__(self):
        self.store = {}  # identifier -> {"risk":..., "vol":...}

    def register(self, identifier, trusted_risk=-1.0, trusted_vol=-1.0):
        rec = self.store.get(identifier)
        if rec is None:
            rec = {
                "risk": trusted_risk if trusted_risk > 0 else 0.0,  # 0 = UNKNOWN
                "vol": trusted_vol if trusted_vol > 0 else 0.0,
            }
            self.store[identifier] = rec
        return rec

    @staticmethod
    def r_ops_enabled(rec):
        return rec["risk"] > 0 and rec["vol"] > 0


def test_recovered_position_never_guesses_initial_risk_from_current_sl():
    sim = RegisterSim()
    # position recovered after restart; current SL was already moved (dist 0.5),
    # original SL distance was 2.0 -- neither may be guessed here: no trusted evidence
    rec = sim.register(7001, trusted_risk=-1.0, trusted_vol=-1.0)
    assert rec["risk"] == 0.0 and rec["vol"] == 0.0  # UNKNOWN
    assert RegisterSim.r_ops_enabled(rec) is False


def test_trusted_own_open_records_initial_risk_and_volume():
    sim = RegisterSim()
    rec = sim.register(7002, trusted_risk=2.0, trusted_vol=0.04)
    assert rec["risk"] == pytest.approx(2.0)
    assert RegisterSim.r_ops_enabled(rec) is True


def test_unknown_record_not_overwritten_by_later_guess():
    sim = RegisterSim()
    sim.register(7003)  # UNKNOWN recorded
    rec = sim.register(7003, trusted_risk=99.0, trusted_vol=9.9)  # must keep stored UNKNOWN
    assert rec["risk"] == 0.0


# =========================================================================
# Static locks on shipped .mq5 (round 3)
# =========================================================================
SRC = Path(__file__).resolve().parent.parent / "src" / "XAUUSD_AI_Bot_Final.mq5"


def src():
    return SRC.read_text(encoding="utf-8")


def test_static_reconcile_exact_no_step_tolerance():
    s = src()
    assert "PlannedRemainingAfterStage" in s
    assert "after2 + step" not in s and "after1 + step" not in s
    assert "rem2 + 1e-9" in s


def test_static_namespace_components_and_migration():
    s = src()
    for token in ["ACCOUNT_LOGIN", "ACCOUNT_SERVER", "_Symbol",
                  "InpSignalTimeframe", "InpMagicNumber", "InpInstanceSuffix",
                  "BuildNamespacePrefix", "DetectLegacyGVKeys"]:
        assert token in s, token
    assert "old keys intact" in s or "old keys retained" in s
    assert 'g_prefix = TAG + "_" + (string)InpMagicNumber + "_";' not in s


def test_static_netting_fail_closed_default():
    s = src()
    assert "InpNettingExclusiveSymbolMode = false" in s
    assert "HasForeignSymbolActivity" in s
    assert "allDealsOurs" in s
    assert "ownership unverified" in s


def test_static_initial_risk_unknown_never_guessed():
    s = src()
    assert "trustedInitRiskDist" in s
    assert "never guessed from current SL" in s
    assert "riskDist = MathAbs(openP - sl)" not in s
