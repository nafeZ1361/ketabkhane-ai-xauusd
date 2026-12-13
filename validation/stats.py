"""Statistical validation layer for A2.5 (DEC-2026-025/031/032).

Standard library only (AGENTS.md dependency rule). All Sharpe inputs are
per-period, NON-annualized (Bailey & Lopez de Prado 2014 convention: never
mix annualized Sharpe with per-period T).

Formulas (pinned sources):

- PSR  = Phi( (SR - SR*) * sqrt(T-1) / sqrt(1 - g3*SR + ((g4-1)/4)*SR^2) )
  where g3 = sample skewness, g4 = Pearson (non-excess) kurtosis,
  Phi = standard normal CDF, T = number of return observations.

- E[max SR] over N null trials = mu + sigma * [ (1-gamma)*Z^-1(1-1/N)
  + gamma*Z^-1(1-1/(N*e)) ], gamma = Euler-Mascheroni (0.5772156649),
  mu/sigma = mean/std of the trial Sharpe estimates (null: mu = 0).
  For N <= 1 there is no selection effect: SR0 = mu.

- DSR = PSR evaluated at SR0 = E[max SR] (the deflation benchmark).

- PBO via Combinatorially Symmetric Cross-Validation (Bailey, Borwein,
  Lopez de Prado & Zhu 2017): cut T x N return matrix into S contiguous
  equal blocks; for each of C(S, S/2) ways to pick half the blocks as
  in-sample, select the IS-best strategy (by Sharpe), record its OOS rank
  (rank 1 = WORST OOS Sharpe, ties averaged), w = rank/(N+1),
  lambda = log(w/(1-w)); PBO = share of splits with lambda <= 0
  (i.e. the IS winner lands at or below the OOS median).
  Trailing T % S rows are dropped. Only per-block sums/sums of squares
  are needed, so the sweep stays cheap in pure Python.

- Moving-block bootstrap percentile CIs (config/gates.yaml:
  bootstrap.block_size=60, alpha=0.05, decision_rule=lower_ci_bound;
  prereg DEC-2026-027 requires PF and Sharpe CIs for gap sensitivity).

Fail-closed guards: empty series, invalid parameters, non-positive
denominators and undefined configurations raise ValueError instead of
returning a plausible-looking number.
"""

from __future__ import annotations

import math
from itertools import combinations
from pathlib import Path

EULER_GAMMA = 0.5772156649015329
DEFAULT_GATES_PATH = Path(__file__).resolve().parents[1] / "config" / "gates.yaml"

# ----------------------------------------------------------------- helpers


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """Inverse standard normal CDF (Acklam's rational approximation + one
    Newton refinement; |error| < 1e-9 on the working interval)."""
    if not 0.0 < p < 1.0:
        raise ValueError(f"norm_ppf requires p in (0, 1), got {p}")
    a = (-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00)
    b = (-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01)
    c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343529e+00, 4.374664141464968e+00, 2.938163982698783e+00)
    d = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00)
    p_low, p_high = 0.02425, 1.0 - 0.02425
    if p < p_low:
        q = math.sqrt(-2.0 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
    elif p <= p_high:
        q = p - 0.5
        r = q * q
        x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
            (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
    else:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
    # one Newton step against the exact CDF
    density = math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)
    x -= (_norm_cdf(x) - p) / density
    return x


def _mean(values) -> float:
    return sum(values) / len(values)


def _sample_std(values) -> float:
    n = len(values)
    mu = _mean(values)
    return math.sqrt(sum((v - mu) ** 2 for v in values) / (n - 1))


def _moments(values):
    """(mean, sample_std, skewness, Pearson kurtosis) of a return series."""
    n = len(values)
    mu = _mean(values)
    m2 = sum((v - mu) ** 2 for v in values) / n
    if m2 <= 0.0:
        return mu, 0.0, 0.0, 0.0
    m3 = sum((v - mu) ** 3 for v in values) / n
    m4 = sum((v - mu) ** 4 for v in values) / n
    std1 = math.sqrt(sum((v - mu) ** 2 for v in values) / (n - 1))
    skew = m3 / m2 ** 1.5
    kurt = m4 / m2 ** 2  # Pearson, not excess: normal == 3
    return mu, std1, skew, kurt


def sharpe(returns) -> float:
    """Per-period Sharpe (mean / sample std).

    Zero-volatility series: 0.0 when the mean is also 0, otherwise the
    limiting value +/-inf (a constant positive drift ranks above any
    finite Sharpe — needed for correct CSCV selection).
    """
    values = list(returns)
    if len(values) < 2:
        raise ValueError("sharpe needs at least 2 observations")
    mu = _mean(values)
    std = _sample_std(values)
    if std == 0.0:
        return 0.0 if mu == 0.0 else math.copysign(float("inf"), mu)
    return mu / std


def profit_factor(returns) -> float:
    """Gross profits / |gross losses| of a return series (inf if no losses)."""
    values = list(returns)
    if not values:
        raise ValueError("profit_factor needs at least 1 observation")
    gains = sum(v for v in values if v > 0)
    losses = abs(sum(v for v in values if v < 0))
    if losses == 0.0:
        return float("inf") if gains > 0 else 0.0
    return gains / losses


# -------------------------------------------------------------------- PSR


def psr(returns, benchmark: float = 0.0) -> float:
    """Probabilistic Sharpe Ratio: P(true Sharpe > benchmark)."""
    values = list(returns)
    if len(values) < 2:
        raise ValueError("psr needs at least 2 observations")
    mu, std1, skew, kurt = _moments(values)
    if std1 == 0.0:
        raise ValueError("psr: zero-volatility series is undefined")
    sr = mu / std1
    denom_sq = 1.0 - skew * sr + ((kurt - 1.0) / 4.0) * sr * sr
    if denom_sq <= 0.0:
        raise ValueError("psr: non-positive variance term (check inputs)")
    stat = (sr - benchmark) * math.sqrt(len(values) - 1) / math.sqrt(denom_sq)
    return _norm_cdf(stat)


def expected_max_sharpe(n_trials: int, sr_std: float, sr_mean: float = 0.0) -> float:
    """E[max SR] across N trials (extreme-value approximation).

    Null construction uses sr_mean=0. For N <= 1 there is no selection
    effect and the benchmark collapses to sr_mean.
    """
    if n_trials < 1:
        raise ValueError("n_trials must be >= 1")
    if sr_std < 0.0:
        raise ValueError("sr_std must be non-negative")
    if n_trials == 1 or sr_std == 0.0:
        return sr_mean
    z1 = _norm_ppf(1.0 - 1.0 / n_trials)
    z2 = _norm_ppf(1.0 - 1.0 / (n_trials * math.e))
    return sr_mean + sr_std * ((1.0 - EULER_GAMMA) * z1 + EULER_GAMMA * z2)


def dsr(returns, trial_sharpes) -> float:
    """Deflated Sharpe Ratio = PSR at the expected-maximum benchmark.

    `returns`     : return series of the SELECTED (best) trial.
    `trial_sharpes`: per-period Sharpe of EVERY trial in the search
                     (including discarded/failed ones — honest N).
    """
    values = list(returns)
    trials = list(trial_sharpes)
    if len(trials) < 1:
        raise ValueError("trial_sharpes must not be empty")
    sr_std = math.sqrt(sum((s - _mean(trials)) ** 2 for s in trials) / len(trials))
    sr0 = expected_max_sharpe(len(trials), sr_std)
    return psr(values, benchmark=sr0)


# -------------------------------------------------------------------- PBO


def _rank_ascending_averaged(value: float, others) -> float:
    """1-based rank where 1 = smallest, ties get the average rank."""
    less = sum(1 for v in others if v < value)
    equal = sum(1 for v in others if v == value)
    return less + (equal + 1) / 2.0


def pbo_cscv(matrix, n_splits: int = 16) -> dict:
    """Probability of Backtest Overfitting via CSCV.

    matrix    : list of T rows, each row = per-period returns of N strategies.
    n_splits  : S contiguous equal blocks (even, >= 2, <= 24).
    returns   : {"pbo", "selected_lost_share", "n_combinations"}

    The literature's optional "degradation slope" (OOS on IS across splits)
    is deliberately NOT reported: for complementary IS/OOS splits the sample
    means are mechanically anti-correlated, so a naive regression is
    misleading. Shipping an ambiguous number would violate the project's
    no-delusion rule; add it only together with a pinned reference
    implementation.
    """
    rows = [list(r) for r in matrix]
    if not rows or not rows[0]:
        raise ValueError("matrix must be non-empty")
    n_strategies = len(rows[0])
    if n_strategies < 2:
        raise ValueError("PBO needs at least 2 strategies (M >= 2)")
    if any(len(r) != n_strategies for r in rows):
        raise ValueError("matrix rows must have equal length")
    if n_splits < 2 or n_splits % 2 != 0 or n_splits > 24:
        raise ValueError("n_splits must be even, 2..24")
    t_total = len(rows) - len(rows) % n_splits  # drop trailing remainder
    if t_total < n_splits * 2:
        raise ValueError("matrix too short for the requested n_splits")
    rows = rows[:t_total]
    block_len = t_total // n_splits

    # per-block, per-strategy aggregates -> exact SR from sums
    block_sum = [[0.0] * n_strategies for _ in range(n_splits)]
    block_sumsq = [[0.0] * n_strategies for _ in range(n_splits)]
    for b in range(n_splits):
        for t in range(b * block_len, (b + 1) * block_len):
            row = rows[t]
            for j in range(n_strategies):
                block_sum[b][j] += row[j]
                block_sumsq[b][j] += row[j] * row[j]

    def sr_from_blocks(block_ids) -> list[float]:
        n = len(block_ids) * block_len
        out = []
        for j in range(n_strategies):
            s = sum(block_sum[b][j] for b in block_ids)
            sq = sum(block_sumsq[b][j] for b in block_ids)
            var = (sq - s * s / n) / (n - 1)
            if var <= 0.0:
                mean = s / n
                out.append(0.0 if mean == 0.0 else math.copysign(float("inf"), mean))
            else:
                out.append((s / n) / math.sqrt(var))
        return out

    all_blocks = range(n_splits)
    lambdas: list[float] = []
    lost = 0
    for is_blocks in combinations(all_blocks, n_splits // 2):
        is_set = set(is_blocks)
        oos_blocks = [b for b in all_blocks if b not in is_set]
        is_sr = sr_from_blocks(is_blocks)
        oos_sr = sr_from_blocks(oos_blocks)
        selected = max(range(n_strategies), key=lambda j: (is_sr[j], -j))
        rank = _rank_ascending_averaged(oos_sr[selected],
                                        [v for k, v in enumerate(oos_sr) if k != selected]
                                        + [oos_sr[selected]])
        w = rank / (n_strategies + 1.0)
        lambdas.append(math.log(w / (1.0 - w)))
        if oos_sr[selected] <= 0.0:
            lost += 1

    n_comb = len(lambdas)
    return {
        "pbo": sum(1 for lam in lambdas if lam <= 0.0) / n_comb,
        "selected_lost_share": lost / n_comb,
        "n_combinations": n_comb,
    }


# -------------------------------------------------------------- bootstrap


def _percentile(sorted_values, q: float) -> float:
    """Linear-interpolation percentile on a pre-sorted list (q in [0,1])."""
    if not sorted_values:
        raise ValueError("empty sample")
    if len(sorted_values) == 1:
        return sorted_values[0]
    pos = q * (len(sorted_values) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_values[lo]
    frac = pos - lo
    return sorted_values[lo] * (1.0 - frac) + sorted_values[hi] * frac


def moving_block_bootstrap_ci(values, stat_fn=None, block_size: int = 60,
                              alpha: float = 0.05, n_boot: int = 1000,
                              seed: int | None = None) -> tuple[float, float]:
    """Percentile CI from a moving-block bootstrap of a scalar statistic.

    Blocks are drawn uniformly with replacement and concatenated until at
    least T samples are gathered, then truncated to T. Default statistic:
    per-period Sharpe. alpha=0.05 -> 95% CI (config/gates.yaml bootstrap).
    """
    import random

    series = list(values)
    t_total = len(series)
    if t_total < 2:
        raise ValueError("bootstrap needs at least 2 observations")
    if not 1 <= block_size <= t_total:
        raise ValueError("block_size must be in [1, len(values)]")
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be in (0, 1)")
    if n_boot < 1:
        raise ValueError("n_boot must be >= 1")
    stat = stat_fn or sharpe
    rng = random.Random(seed)
    n_blocks = math.ceil(t_total / block_size)
    starts_max = t_total - block_size  # inclusive last valid start
    samples = []
    for _ in range(n_boot):
        drawn = []
        for _ in range(n_blocks):
            start = rng.randint(0, starts_max)
            drawn.extend(series[start:start + block_size])
        samples.append(float(stat(drawn[:t_total])))
    samples.sort()
    return _percentile(samples, alpha / 2.0), _percentile(samples, 1.0 - alpha / 2.0)


def intervals_overlap(a: tuple[float, float], b: tuple[float, float]) -> bool:
    """True iff two [low, high] intervals intersect (prereg DEC-2026-027)."""
    return max(a[0], b[0]) <= min(a[1], b[1])


# ----------------------------------------------------------------- gates


def load_gates(path: Path | None = None) -> dict:
    """Minimal parser for the repo's own gates.yaml subset.

    Supports exactly the file's shape: top-level `key:` blocks with
    2-space-indented `sub: value` pairs, `#` comments, quoted strings,
    ints/floats, `null`. Anything else raises ValueError (fail closed)
    so silent format drift cannot pass as a valid gate.
    """
    path = path or DEFAULT_GATES_PATH
    gates: dict = {}
    current: dict | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        body = line.strip()
        if ":" not in body:
            raise ValueError(f"gates parser: cannot parse line {raw!r}")
        key, _, value = body.partition(":")
        key = key.strip()
        value = value.strip()
        if indent == 0:
            if value:
                gates[key] = _parse_scalar(value)  # top-level scalar (e.g. version)
                current = None
            else:
                current = {}
                gates[key] = current
        else:
            if current is None:
                raise ValueError(f"gates parser: orphan indented line {raw!r}")
            if not value:
                raise ValueError(f"gates parser: missing value {raw!r}")
            current[key] = _parse_scalar(value)
    if not gates:
        raise ValueError(f"gates parser: no content in {path}")
    return gates


def _parse_scalar(text: str):
    if text.startswith('"') and text.endswith('"') and len(text) >= 2:
        return text[1:-1]
    if text.startswith("'") and text.endswith("'") and len(text) >= 2:
        return text[1:-1]
    if text == "null":
        return None
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        pass
    return text  # bare token (e.g. ACTIVE)


def gates_report(n_trials: int, m_families: int,
                 dsr_value: float | None = None,
                 pbo_value: float | None = None,
                 gates: dict | None = None) -> dict:
    """Apply pre-registered gates to observed numbers (fail-closed).

    A value that is not computable under the gate's own activation rule is
    reported as None with status INSUFFICIENT — never as a number.
    """
    g = gates if gates is not None else load_gates()
    out: dict = {"n_trials": n_trials, "m_families": m_families}

    # Threshold-gated statuses (INACTIVE_N_TOO_SMALL / INACTIVE_M_LESS_THAN_2)
    # re-activate automatically once the pre-registered threshold is met —
    # the threshold IS the pre-registered rule (DEC-2026-025). Any other
    # non-ACTIVE status (DEFERRED*, UNKNOWN) is a human deferral and stays
    # inactive regardless of the numbers (fail closed).
    dsr_cfg = g.get("dsr", {})
    dsr_status = dsr_cfg.get("status", "UNKNOWN")
    dsr_min = dsr_cfg.get("activation_threshold", 10)
    if dsr_status not in ("ACTIVE", "INACTIVE_N_TOO_SMALL"):
        out["dsr"] = {"status": dsr_status, "value": None, "pass": None}
    elif n_trials < dsr_min:
        out["dsr"] = {"status": "INACTIVE_N_TOO_SMALL", "value": None, "pass": None}
    elif dsr_value is None:
        out["dsr"] = {"status": "ACTIVE", "value": None, "pass": None}
    else:
        out["dsr"] = {"status": "ACTIVE", "value": dsr_value,
                      "pass": dsr_value >= float(dsr_cfg.get("min_allowed", 0.95))}

    pbo_cfg = g.get("pbo", {})
    pbo_status = pbo_cfg.get("status", "UNKNOWN")
    pbo_min = pbo_cfg.get("activation_threshold", 2)
    if pbo_status not in ("ACTIVE", "INACTIVE_M_LESS_THAN_2"):
        out["pbo"] = {"status": pbo_status, "value": None, "pass": None}
    elif m_families < pbo_min:
        out["pbo"] = {"status": "INACTIVE_M_LESS_THAN_2", "value": None, "pass": None}
    elif pbo_value is None:
        out["pbo"] = {"status": "ACTIVE", "value": None, "pass": None}
    else:
        out["pbo"] = {"status": "ACTIVE", "value": pbo_value,
                      "pass": pbo_value <= float(pbo_cfg.get("max_allowed", 0.20))}

    out["oos"] = {"status": g.get("oos", {}).get("status", "UNKNOWN")}
    return out
