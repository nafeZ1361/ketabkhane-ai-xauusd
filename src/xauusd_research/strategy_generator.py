"""Minimal strategy generator (A4): deterministic search-space sampling.

Only MA-crossover specs are executable by the current backtester; other types
are declared for future engines and marked not executable here.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from .strategies import StrategySpec

SPACE = {
    "ma": ((5, 20), (10, 50), (20, 100), (50, 200), (100, 400)),
    # Donchian breakout (N=fast, M=slow): the 9 locked combinations of the
    # pre-registration validation/prereg/a3_grid_rerun.md.
    "breakout": tuple((n, m) for n in (20, 50, 100) for m in (10, 20, 50)),
    "mean_reversion": ((20, 2.0), (50, 2.5), (100, 3.0)),
    "momentum": ((10, 30), (20, 60), (40, 120)),
    "volatility_breakout": ((20, 40), (50, 100), (100, 200)),
    "mean_reversion_zscore": ((30, 2.0), (60, 2.5), (120, 3.0)),
    "trend_following_ema": ((20, 50), (50, 200), (100, 400)),
}
EXECUTABLE_FAMILIES = ("ma", "breakout")


@dataclass(frozen=True)
class GeneratedStrategy:
    spec: StrategySpec
    family: str
    executable: bool


def generate(count: int = 5, seed: int = 0) -> list[GeneratedStrategy]:
    rng = random.Random(seed)
    out: list[GeneratedStrategy] = []
    families = EXECUTABLE_FAMILIES + ("mean_reversion",)
    for i in range(count):
        family = "ma" if i % 2 == 0 else rng.choice(families[1:])
        params = rng.choice(SPACE[family])
        if family == "ma":
            spec = StrategySpec(f"gen_ma_{params[0]}_{params[1]}", params[0], params[1])
        elif family == "breakout":
            spec = StrategySpec(f"gen_bo_{params[0]}_{params[1]}", params[0], params[1], kind="breakout")
        else:
            spec = StrategySpec(f"gen_{family}_{params[0]}", params[0], 0)
        out.append(GeneratedStrategy(spec=spec, family=family, executable=family in EXECUTABLE_FAMILIES))
    return out


def generate_and_evaluate(n: int = 10, seed: int = 0, candles=None,
                          ledger_path=None, data_sha256=None):
    """Generate n strategies, backtest them, record in ledger and return verdicts.

    `ledger_path` selects the ledger file; None appends to the project's
    evidence ledger (validation.ledger.PATH). Tests must pass a temporary
    path — committed evidence files must never be mutated by test runs.

    Every ledger row carries provenance (DEC-2026-035): `seed`, `data_sha256`
    (when the caller knows it), `gates_sha256` and the code `commit`. The
    verdict thresholds are read from the pinned `config/gates.yaml`.
    """
    from .backtest import run_backtest
    from validation.ledger import append, gates_sha256, git_commit
    from validation.verdict import evaluate

    if candles is None:
        raise ValueError("candles are required for evaluation")

    gates_pin = gates_sha256()
    commit = git_commit()
    results = []
    for item in generate(n, seed=seed):
        if not item.executable:
            continue
        result = run_backtest(candles, item.spec)
        verdict = evaluate(result.metrics)
        record = {"spec": item.spec.name, "family": item.family,
                  "metrics": result.metrics, "verdict": verdict,
                  "seed": seed, "gates_sha256": gates_pin, "commit": commit}
        if data_sha256 is not None:
            record["data_sha256"] = data_sha256
        append(record, path=ledger_path)
        results.append({"spec": item.spec, "metrics": result.metrics, "verdict": verdict})
    return results
