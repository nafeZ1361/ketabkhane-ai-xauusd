# Release Manifest — exact-head CI result

- CI: `guardian-ci` run `48973738886`, event `push`, attempt 1.
- Head: `d36a3a65da50d7587449d7b3d2f998f16793face` on
  `work/guardian-indicator-port-phase11-accepted-20261210`.
- Timing: created 2026-12-12T12:23:02Z, completed 2026-12-12T12:23:50Z.
- Conclusion: **success**.
- Job `test`: success. Steps: checkout, setup-python 3.11, install
  `requirements.lock`, Tests (`pytest -q -x --durations=20`), Compile
  (`python -m compileall -q src scripts tests`) — all success.
- URL: https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/48973738886

This covers the regression-test commit `d36a3a6` only. It is not an
independent Inspector verdict and does not constitute formal acceptance.
