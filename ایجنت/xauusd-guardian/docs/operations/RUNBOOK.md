# Guardian Operations Runbook — Offline Engineering / Release Evidence

## 1. Purpose and safety boundary

This runbook covers repository verification and release-evidence generation only. It does not authorize broker access, account-data access, DEMO execution, order construction/submission, or LIVE trading.

Do not run \`scripts/preflight.py\` as part of this offline runbook: that program attaches to an already-running MT5 terminal and resolves account identity. Do not invoke MT5, \`order_check\`, \`order_send\`, or any position operation.

## 2. Verify repository state

Run from the repository root in PowerShell:

\`\`\`powershell
git status --short
git branch --show-current
git rev-parse HEAD
git diff --check
git ls-files --error-unmatch "ایجنت/xauusd-guardian/scripts/build_release_manifest.py"
\`\`\`

Expected branch:

\`\`\`text
work/guardian-indicator-port-phase11-accepted-20261210
\`\`\`

Record the exact HEAD. Stop if the branch differs, the worktree contains unexpected changes, or the expected source files are missing. Never reset, force-push, or discard another operator's work.

## 3. Python environment and tests

Use the Guardian's approved Python 3.11 environment. From \`ایجنت/xauusd-guardian/\`:

\`\`\`powershell
.\\.venv\\Scripts\\python.exe --version
.\\.venv\\Scripts\\python.exe -m pytest -q
.\\.venv\\Scripts\\python.exe -m pytest -q tests\\unit\\test_build_release_manifest.py
.\\.venv\\Scripts\\python.exe -m compileall -q src scripts tests
\`\`\`

**Important:** \`scripts/preflight.py\` attaches to an already-running MT5 terminal. It is intentionally excluded from this offline command block and must remain NOT RUN unless the owner separately authorizes a broker/terminal read-only probe and all required safeguards are confirmed. The offline test and compile commands do not need MT5.

Record exact command, interpreter version, exit code, test counts and raw output. Do not label a local pass as CI or independent acceptance.

## 4. Build and verify the tracked-file manifest

From the Guardian project directory:

\`\`\`powershell
.\\.venv\\Scripts\\python.exe scripts\\build_release_manifest.py
Get-FileHash .work\\guardian-completion\\release-manifest.json -Algorithm SHA256
.\\.venv\\Scripts\\python.exe scripts\\build_release_manifest.py
Get-FileHash .work\\guardian-completion\\release-manifest.json -Algorithm SHA256
.\\.venv\\Scripts\\python.exe scripts\\build_release_manifest.py --check
\`\`\`

The two printed SHA-256 values must match exactly, and \`--check\` must exit 0. The output is deterministic JSON over tracked files beneath the Guardian subtree; it contains no timestamps or absolute paths. A missing file, symlink, invalid UTF-8 Git path, dirty tracked Guardian tree, or tracked file above 5 MiB causes a fail-closed result.

The manifest output is generated under \`.work/guardian-completion/\` and should remain untracked unless a separate evidence policy explicitly requires otherwise. Do not add market data or secrets to the manifest output.

## 5. Verify the unapplied defect patch

The review candidate is \`.work/guardian-completion/defect-patches.patch\`. Inspect it before use:

\`\`\`powershell
Get-Content -Raw .work\\guardian-completion\\defect-patches.patch
git apply --check .work\\guardian-completion\\defect-patches.patch
\`\`\`

\`git apply --check\` is a dry-run validation only. Do not run \`git apply\`. The candidate corrects the QQE Mod short-side leading assignment in the supplied Pine source. It must remain unapplied until separately approved and accompanied by adapter/parity tests.

## 6. Verify mirrored logs

The authoritative log locations are at repository root:

- \`docs/agent-log/\`
- \`ایجنت/agent-log/\`

For each new session entry, compare the two files by SHA-256:

\`\`\`powershell
Get-FileHash docs\\agent-log\\2026-12-11-guardian-completion-audit.md -Algorithm SHA256
Get-FileHash ایجنت\\agent-log\\2026-12-11-guardian-completion-audit.md -Algorithm SHA256
\`\`\`

The hashes must be identical. Preserve prior entries; append a new dated entry rather than rewriting historical evidence.

## 7. Release and acceptance boundaries

A complete engineering handoff requires all of the following on the exact same frozen commit:

- local tests and compile checks with raw outputs;
- CI workflow success;
- deterministic manifest reproduction;
- mirrored log equality;
- patch review with the patch still unapplied;
- independent read-only Inspector verdict;
- owner decisions for any approval-dependent scope.

CI success is not independent acceptance. A technical readiness PASS is not DEMO authorization. DEMO remains disabled while A-04, the numeric risk policy and valid current execution authorization are absent. LIVE remains forbidden.
