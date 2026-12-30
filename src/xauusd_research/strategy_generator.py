"""Minimal strategy generator (A4): deterministic search-space sampling.

Only MA-crossover specs are executable by the current backtester; other
families are declared for future engines and marked not executable here.
Non-executable items carry ``spec=None`` (audit F19): previously they were
built as ``StrategySpec(..., slow=0)``, a spec that would raise if ever
executed — safety must not depend on remembering to check a flag.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

from .strategies import StrategySpec

SPACE = {
    "ma": ((5, 20), (10, 50), (20, 100), (50, 200), (100, 400)),
    "breakout": ((20, 10), (50, 20), (100, 40), (200, 60)),
    "mean_reversion": ((20, 2.0), (50, 2.5), (100, 3.0)),
    "momentum": ((10, 30), (20, 60), (40, 120)),
    "volatility_breakout": ((20, 40), (50, 100), (100, 200)),
    "mean_reversion_zscore": ((30, 2.0), (60, 2.5), (120, 3.0)),
    "trend_following_ema": ((20, 50), (50, 200), (100, 400)),
}


@dataclass(frozen=True)
class GeneratedStrategy:
    spec: StrategySpec | None  # None for non-executable families
    family: str
    executable: bool
    params: tuple = ()


def count_families() -> int:
    return len(SPACE)


def generate(count: int = 5, seed: int = 0) -> list[GeneratedStrategy]:
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("count must be a non-negative integer")
    rng = random.Random(seed)
    out: list[GeneratedStrategy] = []
    for i in range(count):
        family = "ma" if i % 2 == 0 else rng.choice(["breakout", "mean_reversion"])
        params = rng.choice(SPACE[family])
        if family == "ma":
            spec = StrategySpec(f"gen_ma_{params[0]}_{params[1]}", params[0], params[1])
            out.append(GeneratedStrategy(spec=spec, family=family, executable=True, params=params))
        else:
            # No current engine can execute this family: spec stays None.
            out.append(GeneratedStrategy(spec=None, family=family, executable=False, params=params))
    return out


def generate_and_evaluate(n: int = 10, seed: int = 0, candles=None, ledger_path: Path | None = None):
    """Generate n strategies, backtest them, record in ledger and return verdicts.

    ``ledger_path`` is injectable so tests write to a temporary ledger and
    never dirty the tracked evidence file (audit F23); the default remains
    the production evidence ledger.
    """
    from .backtest import run_backtest
    from validation.ledger import append
    from validation.verdict import evaluate

    if candles is None:
        raise ValueError("candles are required for evaluation")

    results = []
    for item in generate(n, seed=seed):
        if not item.executable or item.spec is None:
            continue
        result = run_backtest(candles, item.spec)
        verdict = evaluate(result.metrics)
        append({"spec": item.spec.name, "family": item.family,
                "metrics": result.metrics, "verdict": verdict}, path=ledger_path)
        results.append({"spec": item.spec, "metrics": result.metrics, "verdict": verdict})
    return results
