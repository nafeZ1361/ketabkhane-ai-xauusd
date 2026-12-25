set -euo pipefail
mkdir -p evidence
OIDC_JSON="$(curl --fail --silent --show-error \
  -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" \
  "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=guardian-phase6-inspector")"
export GITHUB_OIDC_TOKEN="$(python -c 'import json,sys; print(json.load(sys.stdin)["value"])' <<< "$OIDC_JSON")"
python - <<'PY'
import json, os, re
from pathlib import Path
import importlib.util

repo = "nafeZ1361/ketabkhane-ai-xauusd"
ref = "refs/heads/inspector/trusted-20261201"
workflow_ref = f"{repo}/.github/workflows/guardian-phase6-trusted-inspector.yml@{ref}"
inspect_result = os.environ.get("INSPECT_RESULT", "")
target_sha = os.environ.get("TARGET_SHA", "")
protected = os.environ.get("GITHUB_REF_PROTECTED", "").lower() == "true"

spec = importlib.util.spec_from_file_location(
    "trusted_inspector", ".github/scripts/guardian_phase6_trusted_inspector.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
identity = module.verify_workload_identity(
    expected_repository=repo,
    expected_ref=ref,
    expected_workflow_ref=workflow_ref,
    expected_sha=os.environ.get("GITHUB_WORKFLOW_SHA", ""),
)

pinned = Path(".github/inspector-target.txt").read_text(encoding="utf-8").strip()
pin_ok = bool(re.fullmatch(r"[0-9a-f]{40}", pinned)) and pinned == target_sha
source_ok = (
    os.environ.get("GITHUB_WORKFLOW_REF", "") == workflow_ref
    and protected
    and identity.get("verified") is True
)
technical_ok = inspect_result == "success"
accepted = technical_ok and source_ok and pin_ok

report = {
    "schema": "guardian-phase6-final-acceptance/v2",
    "acceptance_gate": "ACCEPTED" if accepted else "NOT_ESTABLISHED",
    "verdict": "PASS" if accepted else "BLOCK",
    "technical_verdict": "PASS" if technical_ok else "BLOCK",
    "technical_basis": "GITHUB_ACTIONS_INSPECT_JOB_CONCLUSION",
    "inspect_job_result": inspect_result,
    "inspect_job_target_sha": target_sha,
    "trusted_target_pin": pinned,
    "target_pin_verified": pin_ok,
    "trusted_workflow_ref_expected": workflow_ref,
    "trusted_workflow_ref_actual": os.environ.get("GITHUB_WORKFLOW_REF", ""),
    "trusted_ref_protected": protected,
    "publisher_identity": identity,
    "publisher_workflow_sha": os.environ.get("GITHUB_WORKFLOW_SHA", ""),
    "publisher_run_id": os.environ.get("GITHUB_RUN_ID", ""),
    "evidence_integrity_model": (
        "Candidate-runner report/JUnit/artifact files are NOT acceptance inputs. "
        "Technical acceptance is anchored to the completed GitHub inspect-job "
        "conclusion; publisher identity and trusted source are independently "
        "verified on a fresh runner."
    ),
}
blockers = []
if not technical_ok:
    blockers.append("INSPECT_JOB_NOT_SUCCESS")
if not pin_ok:
    blockers.append("TRUSTED_TARGET_PIN_MISMATCH")
if not source_ok:
    blockers.append("TRUSTED_PUBLISHER_IDENTITY_OR_SOURCE_NOT_VERIFIED")
report["acceptance_blockers"] = blockers
Path("evidence/report.json").write_text(
    json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
Path("evidence/evidence-index.json").write_text(
    json.dumps({
        "report.json": __import__("hashlib").sha256(
            Path("evidence/report.json").read_bytes()
        ).hexdigest()
    }, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)
print("inspect_job_result =", inspect_result)
print("target_pin_verified =", pin_ok)
print("publisher_identity_verified =", identity.get("verified"))
print("trusted_ref_protected =", protected)
print("acceptance_gate =", report["acceptance_gate"])
with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
    fh.write("### Phase 6 trusted inspection\n")
    fh.write(f"- inspect job result: **{inspect_result}**\n")
    fh.write(f"- target pin verified: **{pin_ok}**\n")
    fh.write(f"- publisher identity: **{identity.get('verified')}**\n")
    fh.write(f"- trusted ref protected: **{protected}**\n")
    fh.write(f"- acceptance: **{report['acceptance_gate']}**\n")
    for blocker in blockers:
        fh.write(f"- blocker: {blocker}\n")
if not accepted:
    raise SystemExit(1)
PY
