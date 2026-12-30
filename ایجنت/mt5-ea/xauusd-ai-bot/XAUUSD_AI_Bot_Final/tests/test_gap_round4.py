"""Round-4 gap-analysis tests.

Scope: Python mirrors + static locks (same validity limits as the other
test files: no MQL5 execution in this sandbox -> terminal behaviour
BLOCKED/NOT_VERIFIED).
"""
import hashlib
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parent.parent
SRC = PKG / "src" / "XAUUSD_AI_Bot_Final.mq5"


def src():
    return SRC.read_text(encoding="utf-8")


# --- G1: correlation aligned by timestamp, not by index -------------------
def align_pairs(times_a, closes_a, times_b, closes_b, period):
    ia = ib = 0
    pa, pb = [], []
    while ia < len(times_a) and ib < len(times_b) and len(pa) < period:
        if times_a[ia] == times_b[ib]:
            pa.append(closes_a[ia]); pb.append(closes_b[ib]); ia += 1; ib += 1
        elif times_a[ia] > times_b[ib]:
            ia += 1
        else:
            ib += 1
    return pa, pb


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
    vx = sum((a - mx) ** 2 for a in x)
    vy = sum((b - my) ** 2 for b in y)
    return cov / (vx * vy) ** 0.5 if vx > 0 and vy > 0 else None


def test_correlation_alignment_ignores_extra_unmatched_bar():
    # B has one extra newest bar (different session start): index pairing
    # would misalign every subsequent pair; time alignment recovers corr=1.
    ta = [5, 4, 3, 2, 1]
    ca = [50.0, 40.0, 30.0, 20.0, 10.0]
    tb = [6, 5, 4, 3, 2, 1]
    cb = [999.0, 50.0, 40.0, 30.0, 20.0, 10.0]
    pa, pb = align_pairs(ta, ca, tb, cb, period=5)
    assert pearson(pa, pb) == pytest.approx(1.0)
    index_corr = pearson(ca, cb[:5])
    assert index_corr != pytest.approx(1.0)


def test_correlation_insufficient_aligned_pairs_blocks():
    pa, pb = align_pairs([3, 2, 1], [3.0, 2.0, 1.0], [9, 8, 7], [9.0, 8.0, 7.0], period=3)
    assert pa == []  # no common timestamps -> caller must BLOCK (fail-closed)


# --- G2: unreadable news event -> NOT_VERIFIED -----------------------------
def news_filter_v2(enabled, count, unreadable=False, has_high=False):
    if not enabled:
        return "OFF"
    if count < 0:
        return "BLOCK"
    if count == 0:
        return "NOT_VERIFIED"
    if unreadable:
        return "NOT_VERIFIED"
    return "BLOCK" if has_high else "PASS"


def test_news_unreadable_event_is_not_verified_not_pass():
    assert news_filter_v2(True, 2, unreadable=True) == "NOT_VERIFIED"
    assert news_filter_v2(True, 2, has_high=True) == "BLOCK"
    assert news_filter_v2(True, 2) == "PASS"
    assert news_filter_v2(False, 2, unreadable=True) == "OFF"


# --- G5: OrderCheck passes only on DONE -----------------------------------
def check_ok(retcode):
    # MQL5 OrderCheck's documented successful check result is numeric 0.
    # TRADE_RETCODE_DONE (10009) is an OrderSend execution result.
    return retcode == 0


def test_ordercheck_accepts_only_zero_success_code():
    assert check_ok(0) is True
    assert check_ok(10009) is False  # TRADE_RETCODE_DONE is not OrderCheck success
    assert check_ok(10008) is False  # PLACED is not OrderCheck success
    assert check_ok(10006) is False


# --- G3: pending-origin trusted transfer ----------------------------------
def transfer_pending(pend_records, pos_records, order_ticket, identifier):
    rec = pend_records.pop(order_ticket, None)
    if rec is None or identifier in pos_records:
        return False
    risk, vol = rec
    pos_records[identifier] = {"risk": risk, "vol": vol}
    return True


def test_pending_origin_position_gets_trusted_risk_vol():
    pend = {555001: (3.50, 0.25)}
    pos = {}
    assert transfer_pending(pend, pos, 555001, 7001) is True
    assert pos[7001] == {"risk": 3.50, "vol": 0.25}
    assert pend == {}  # consumed (deleted in EA)


def test_pending_transfer_never_overwrites_existing_record():
    pend = {1: (9.9, 9.9)}
    pos = {7001: {"risk": 2.0, "vol": 0.10}}
    assert transfer_pending(pend, pos, 1, 7001) is False
    assert pos[7001]["risk"] == 2.0


# --- G4: prune collect-first vs delete-while-enumerating ------------------
def prune_old(names_iter_live, is_dead):
    names = list(names_iter_live)
    i = 0
    while i < len(names):
        if is_dead(names[i]):
            names.pop(i)  # live list shifts: next element skipped
        i += 1
    return names


def prune_new(names, is_dead):
    collected = list(names)
    return [nm for nm in collected if not is_dead(nm)]


def test_prune_collect_first_removes_all_dead():
    names = ["POS1_InitRisk", "POS2_InitRisk", "POS3_InitRisk", "POS4_InitRisk"]
    dead = {"POS1_InitRisk", "POS2_InitRisk", "POS3_InitRisk", "POS4_InitRisk"}
    assert prune_new(names, dead.__contains__) == []
    assert prune_old(names, dead.__contains__) != []  # old bug demonstrably skips


# --- G6: SHA256SUMS coverage (drift regression) ---------------------------
def test_sha256sums_covers_package_exactly():
    sums_file = PKG / "SHA256SUMS.txt"
    listed = {}
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, _, name = line.partition("  ")
        listed[name.strip()] = digest.strip()
    actual = {}
    for path in PKG.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(PKG)
        if "__pycache__" in rel.parts or ".pytest_cache" in rel.parts:
            continue
        if rel.as_posix() == "SHA256SUMS.txt" or path.suffix == ".pyc":
            continue
        actual["./" + rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    assert listed == actual


# --- static locks ----------------------------------------------------------
def test_static_correlation_time_aligned():
    s = src()
    assert "CopyTime(InpCorrelationSymbol" in s
    assert "timesA[ia] == timesB[ib]" in s
    assert "insufficient ALIGNED pairs" in s


def test_static_news_unreadable_not_verified():
    s = src()
    assert "unreadable calendar event id=" in s
    assert "ignore single bad record" not in s


def test_static_ordercheck_zero_only():
    s = src()
    assert "if(chk.retcode != 0)" in s
    assert "chk.retcode != TRADE_RETCODE_DONE" not in s
    assert "chk.retcode != TRADE_RETCODE_PLACED" not in s


def test_static_pending_uses_return_filling():
    s = src()
    block = s[s.index("bool OpenPendingOrder("):s.index("// Partial close addressed")]
    assert "req.type_filling = ORDER_FILLING_RETURN;" in block
    assert "req.type_filling = SelectFilling(spec);" not in block


def test_static_pending_trusted_transfer():
    s = src()
    assert '"PEND" + (string)res.order + "_InitRisk"' in s
    assert "DEAL_ORDER" in s
    assert "pending-origin trusted risk transferred" in s
    assert "GVDel(" in s


def test_static_prune_collect_first():
    s = src()
    assert "COLLECTED FIRST" in s
    assert '"PEND") == 0' in s  # stale pending records pruned too

def test_static_netting_always_fails_closed():
    s = src()
    assert "if(IsNettingAccount())" in s
    assert "NETTING account (unconditional fail-closed policy)" in s
    assert "NETTING: management BLOCKED unconditionally" in s
    assert "if(IsNettingAccount() && InpNettingExclusiveSymbolMode" not in s


def test_static_legacy_state_is_quarantined_not_migrated():
    s = src()
    assert "bool DetectLegacyGVKeys()" in s
    assert "MigrateLegacyGVKeys" not in s
    assert "LEGACY STATE QUARANTINED" in s
    assert "legacy persisted state has no symbol/timeframe identity" in s
