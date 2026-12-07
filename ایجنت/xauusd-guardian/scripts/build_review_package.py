"""Assemble a blind-review package for Phase 12 and run the four author-side passes.

Two products, both regenerated from the tree rather than written by hand:

``review/phase12_blind/``
    Everything a reviewer needs and nothing about the author's opinion: the exact
    commit, a requirement-to-evidence map, the authorization records with their
    digests, the live gate output, the known blockers, and a manifest with hashes.
    A reviewer who distrusts this document can recompute every row.

``FOUR_PASS_INSPECTION.md`` + ``artifacts/four_pass/findings.json``
    The four mandated passes (contradictions, scope, security, evidence) executed
    as checks. Each row states what was inspected, the command used, the observed
    result, and a disposition. These are **author-side** inspections: running your
    own checks is not independent review, and the report says so.

Usage::

    python scripts/build_review_package.py
    python scripts/build_review_package.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "review" / "phase12_blind"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

SCHEMA_PACKAGE = "guardian.phase12_review_package.v1"
SCHEMA_FINDINGS = "guardian.four_pass.v1"

#: Phase 12 requirements, each with the artefact that is supposed to satisfy it.
#: Every path is existence-checked at run time; a missing one becomes a finding,
#: never a silent pass.
REQUIREMENTS = [
    ("R-01", "DEMO-only execution boundary, no LIVE/CONTEST/SIMULATED path",
     ["scripts/phase12_boundary.py", "tests/unit/test_phase12_boundary.py"], "boundary denies by construction"),
    ("R-02", "Authorization is recomputed from records, not asserted by the caller",
     ["scripts/phase12_records.py", "tests/unit/test_phase12_records.py"], "no caller booleans remain"),
    ("R-03", "Complete approval chain integrity, every link verified",
     ["scripts/phase12_gate.py", "approvals/A-09.json"], "chain check covers all present records"),
    ("R-04", "Risk-authorization record required and named as a prerequisite",
     ["scripts/phase12_risk_contract.py", "tests/unit/test_phase12_risk_contract.py"], "A-04-bound risk path"),
    ("R-05", "Account snapshot contract bound to the A-04 record",
     ["scripts/phase12_account_snapshot_contract.py", "tests/unit/test_phase12_account_snapshot_contract.py"], "snapshot provenance"),
    ("R-06", "Event ledger is append-only and hash-anchored",
     ["scripts/phase12_event_ledger.py", "tests/unit/test_phase12_event_ledger.py"], "ledger head anchoring"),
    ("R-07", "Exposure reconciliation covers pending and correlated positions",
     ["scripts/phase12_exposure_reconciliation.py", "tests/unit/test_phase12_exposure_reconciliation.py"], "aggregate exposure"),
    ("R-08", "Deterministic artifact/risk manifest with regenerable hashes",
     ["scripts/phase12_manifest.py", "evidence/phase12/risk-manifest.json"], "manifest --check passes"),
    ("R-09", "Fail-closed gate reports every unmet prerequisite",
     ["scripts/phase12_gate.py"], "live gate output captured below"),
    ("R-10", "Independent Inspector workflow exists and is pinned",
     ["../../.github/workflows/guardian-phase12-independent-inspector.yml",
      "../../.github/guardian-inspector/phase12_inspector.py"], "pinned harness"),
    ("R-11", "Execution authorization record exists and verifies",
     ["approvals/A-09.json"], "single-use, conditional"),
    ("R-12", "Account-data authorization exists",
     ["approvals/A-04.json"], "expected ABSENT — this is blocker B-01"),
]

#: Requirements that are supposed to be unmet at this commit. Their absence is the
#: blocker, not a packaging defect, so it must not be reported as a scope failure.
EXPECTED_UNSATISFIED = {"R-12"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(args: list[str], *, cwd: Path | None = None, timeout: int = 600) -> tuple[int, str]:
    try:
        completed = subprocess.run(
            args, cwd=str(cwd or ROOT), capture_output=True, text=True, timeout=timeout
        )
        return completed.returncode, (completed.stdout or "") + (completed.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, f"{type(error).__name__}: {error}"


def git(*args: str) -> str:
    code, out = run(["git", *args])
    return out.strip() if code == 0 else ""


def requirement_rows() -> list[dict]:
    rows = []
    for req_id, text, paths, note in REQUIREMENTS:
        missing = [path for path in paths if not (ROOT / path).exists()]
        rows.append(
            {
                "id": req_id,
                "requirement": text,
                "evidence_paths": paths,
                "missing": missing,
                "satisfied": not missing,
                "expected_missing": req_id in EXPECTED_UNSATISFIED and bool(missing),
                "note": note,
            }
        )
    return rows


def authorization_rows() -> list[dict]:
    import phase12_records as records

    rows = []
    for path in sorted((ROOT / "approvals").glob("A-*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        ok, reason = records.verify_integrity(record)
        rows.append(
            {
                "approval_id": record.get("approval_id"),
                "file": f"approvals/{path.name}",
                "sha256": sha256_file(path),
                "record_digest": record.get("record_sha256"),
                "integrity": ok,
                "integrity_reason": reason,
                "granted_utc": record.get("granted_utc"),
                "expires": record.get("expires"),
                "scope": record.get("scope"),
            }
        )
    return rows


def gate_snapshot() -> dict:
    code, out = run([sys.executable, str(ROOT / "scripts" / "phase12_gate.py"), str(ROOT)])
    blockers = [line.split("blocker:", 1)[1].strip() for line in out.splitlines() if "blocker:" in line]
    return {"exit_code": code, "blockers": blockers, "raw": out}


def four_pass(commit: str) -> dict:
    """Run the four passes as checks and record each observation."""

    findings: list[dict] = []

    def record(pass_name: str, check_id: str, description: str, ok: bool, evidence: str,
               severity: str = "LOW", disposition: str | None = None) -> None:
        findings.append(
            {
                "id": check_id,
                "pass": pass_name,
                "description": description,
                "ok": ok,
                "severity": "INFO" if ok else severity,
                "evidence": evidence,
                "disposition": disposition or ("PASS" if ok else "OPEN"),
                "independently_verified": False,
            }
        )

    # Pass 1 — contradictions
    state = (ROOT / "PROJECT_STATE.md").read_text(encoding="utf-8")
    decisions = (ROOT / "DECISIONS_LOG.md").read_text(encoding="utf-8")
    accepted_rows = re.findall(r"\|\s*(\d+)\s[^|]*\|\s*\*\*ACCEPTED[^|]*\|", state)
    decision_ids = set(re.findall(r"D-(\d{3})", decisions))
    claimed = set(re.findall(r"D-(\d{3})", "\n".join(re.findall(r"\*\*ACCEPTED[^|]*\|", state))))
    missing_refs = sorted(claimed - decision_ids)
    record("1-contradictions", "C-01",
           "every phase row that claims ACCEPTED cites a decision that exists in the log",
           not missing_refs, f"accepted rows={len(accepted_rows)}; unresolved decision refs={missing_refs}",
           severity="HIGH")

    # Pass 1 — the generated ledger must match its own generator
    code, out = run([sys.executable, str(ROOT / "scripts" / "build_completion_ledger.py"), "--check"])
    record("1-contradictions", "C-02", "completion ledger is reproduced exactly by its generator",
           code == 0, f"exit={code}; {out.strip()[:200]}", severity="HIGH")

    # Pass 1 — gate state must not be silently 'PASS'
    gate = gate_snapshot()
    record("1-contradictions", "C-03", "live gate does not report PASS while A-04 is absent",
           gate["exit_code"] != 0, f"gate exit={gate['exit_code']}; blockers={gate['blockers']}", severity="CRITICAL")

    # Pass 2 — scope
    requirements = requirement_rows()
    missing = [row["id"] for row in requirements if not row["satisfied"] and not row["expected_missing"]]
    record("2-scope", "S-01", "every mapped Phase 12 requirement artefact exists (expected-missing blockers excluded)",
           not missing, f"requirements={len(requirements)}; unexpected misses={missing}; "
           f"expected misses={[row['id'] for row in requirements if row['expected_missing']]}", severity="HIGH")

    dirty = git("status", "--porcelain")
    # The inspection writes its own outputs; those files cannot make the reviewed
    # tree dirty, or the check could never pass. Everything else must be clean.
    generated = (
        "FOUR_PASS_INSPECTION.md",
        "artifacts/four_pass/",
        "review/phase12_blind/",
        # outputs of scripts/build_completion_ledger.py: generated, not source
        "PROJECT_COMPLETION_MASTER.md",
        "PROJECT_COMPLETION_LEDGER.json",
        "AUTHORIZATION_REGISTER.md",
        "PHASE_COMPLETION_MATRIX.md",
        "OPEN_BLOCKERS.md",
        "checklist_",
        "FINAL_SHA256SUMS.txt",
        "FINAL_EVIDENCE_MANIFEST.json",
    )
    source_dirty = [
        line for line in dirty.splitlines()
        if line.strip() and not any(marker in line for marker in generated)
    ]
    record("2-scope", "S-02", "no source file is modified at the reviewed commit",
           not source_dirty, f"modified source files={[line[:80] for line in source_dirty]}", severity="MEDIUM")

    # Pass 3 — security
    mt5_imports = []
    for path in ROOT.rglob("*.py"):
        if "adapters" in path.parts or ".venv" in path.parts or "legacy" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if re.search(r"^\s*(import|from)\s+MetaTrader5", text, re.MULTILINE):
            mt5_imports.append(str(path.relative_to(ROOT)))
    record("3-security", "X-01", "MetaTrader5 is imported only inside adapters",
           not mt5_imports, f"offending files={mt5_imports}", severity="CRITICAL")

    order_calls = []
    for path in ROOT.rglob("*.py"):
        rel = path.relative_to(ROOT)
        if str(rel).startswith("tests/") or ".venv" in path.parts or "legacy" in path.parts:
            continue
        if rel.name == "build_review_package.py":
            # this file is a scanner: the markers below are its own search terms
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for call in ("order_send(", "order_check("):
            if call in text and "firewall" not in str(rel):
                order_calls.append(f"{rel}:{call}")
    record("3-security", "X-02", "no order call exists outside the firewall package",
           not order_calls, f"offending sites={order_calls}", severity="CRITICAL")

    code, out = run([sys.executable, "-m", "pytest", "tests/security", "-q", "-p", "no:cacheprovider"], timeout=900)
    record("3-security", "X-03", "boundary security tests pass on this commit",
           code == 0, f"exit={code}; {out.strip().splitlines()[-1] if out.strip() else ''}", severity="HIGH")

    a04 = (ROOT / "approvals" / "A-04.json").is_file()
    record("3-security", "X-04", "missing A-04 is treated as a blocker, not as implied consent",
           not a04 and "ACCOUNT_DATA_AUTHORIZATION_MISSING" in gate["blockers"],
           f"A-04 present={a04}; gate blockers={gate['blockers']}", severity="CRITICAL")

    # Pass 4 — evidence
    code, out = run([sys.executable, str(ROOT / "scripts" / "phase12_manifest.py"), "--check", "--root", str(ROOT)])
    record("4-evidence", "E-01", "Phase 12 artifact manifest re-verifies against the tree",
           code == 0, f"exit={code}; {out.strip()[:160]}", severity="HIGH")

    sums = ROOT / "FINAL_SHA256SUMS.txt"
    mismatched = []
    if sums.is_file():
        for line in sums.read_text(encoding="ascii").splitlines():
            if not line.strip():
                continue
            expected, name = line.split("  ", 1)
            target = ROOT / name
            if not target.is_file() or sha256_file(target) != expected:
                mismatched.append(name)
    record("4-evidence", "E-02", "FINAL_SHA256SUMS matches the files it lists",
           sums.is_file() and not mismatched, f"mismatches={mismatched}", severity="HIGH")

    head = git("rev-parse", "HEAD")
    record("4-evidence", "E-03", "the reviewed commit is the commit that was inspected",
           head == commit, f"expected={commit}; actual={head}", severity="CRITICAL")

    record("4-evidence", "E-04", "independent inspection has occurred",
           False, "no separate reviewer context exists in this environment", severity="HIGH",
           disposition="PENDING_INDEPENDENT_REVIEW")

    return {
        "schema": SCHEMA_FINDINGS,
        "commit": commit,
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "author_side": True,
        "note": "these passes were executed by the implementation agent; that is not independent review",
        "findings": findings,
        "summary": {
            "total": len(findings),
            "pass": sum(1 for item in findings if item["ok"]),
            "open": sum(1 for item in findings if not item["ok"] and item["disposition"] == "OPEN"),
            "pending_independent": sum(1 for item in findings if item["disposition"] == "PENDING_INDEPENDENT_REVIEW"),
        },
    }


def findings_markdown(payload: dict) -> str:
    lines = [
        "# FOUR-PASS INSPECTION — author-side",
        "",
        f"Commit `{payload['commit']}` · generated {payload['generated_utc']}",
        "",
        "**Not independent review.** These checks were written and run by the implementation agent. A reviewer",
        "who wants to falsify a row can re-run the command in its evidence cell; a row that says PASS here is",
        "only as good as that command.",
        "",
        f"Totals: {payload['summary']['total']} checks · {payload['summary']['pass']} pass · "
        f"{payload['summary']['open']} open · {payload['summary']['pending_independent']} pending independent review.",
        "",
        "| ID | Pass | Check | Result | Severity | Evidence | Disposition |",
        "|---|---|---|---|---|---|---|",
    ]
    for item in payload["findings"]:
        result = "PASS" if item["ok"] else "**FAIL**"
        lines.append(
            f"| {item['id']} | {item['pass']} | {item['description']} | {result} | {item['severity']} | "
            f"{item['evidence'][:180]} | {item['disposition']} |"
        )
    lines += [
        "",
        "## Open items",
        "",
    ]
    open_items = [item for item in payload["findings"] if not item["ok"]]
    if open_items:
        for item in open_items:
            lines.append(f"- **{item['id']}** ({item['severity']}, {item['disposition']}): {item['description']} — {item['evidence']}")
    else:
        lines.append("- none")
    lines += [
        "",
        "The only item that cannot be closed by engineering is `E-04` (independent inspection). It stays",
        "`PENDING_INDEPENDENT_REVIEW` until a genuinely separate reviewer runs on this exact commit.",
        "",
    ]
    return "\n".join(lines)


def package_files(commit: str, requirements: list[dict], approvals: list[dict], gate: dict, blockers: list[dict]) -> dict[str, str]:
    readme = f"""# Phase 12 blind-review package

**Candidate commit:** `{commit}`
**Generated:** {datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")}
**Assembled by:** `scripts/build_review_package.py` (implementation agent)

## What you are reviewing

Whether Phase 12's technical controls are adequate and whether the authorization gate is being applied
correctly. You are **not** being asked to approve execution; only the owner can do that.

## Reading order

1. `requirements_map.json` — every Phase 12 requirement with the artefact that satisfies it, and whether
   that artefact exists at this commit.
2. `authorization_snapshot.json` — each approval record with its SHA-256 and recomputed record digest.
   Read the scope text yourself; do not accept a summary of it.
3. `gate_output.txt` — the gate's own output at this commit, including its exit code.
4. `blockers.json` — what is known to be missing, stated as fact.
5. `manifest.json` — SHA-256 of every file in this directory.

## How to reproduce

```powershell
git fetch origin
git checkout --detach {commit}
python -m pytest -q -p no:cacheprovider          # full suite
python scripts/phase12_gate.py .                 # gate: expect BLOCKED, exit 2
python scripts/phase12_manifest.py --check       # manifest: expect OK
python scripts/build_review_package.py           # regenerate this package byte-for-byte
```

## What the package deliberately omits

- The author's verdict, preference or narrative.
- Any claim of independent acceptance.
- Any secret, credential or account identifier.

## Known limits of this package

- The gate's `OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED` blocker means no cryptographic owner identity
  exists; a valid record digest proves only that the record was not altered after sealing.
- Historical broker time/DST and the DEMO commission schedule are unverified, so session- and
  cost-dependent conclusions are provisional.
"""
    rows = {
        "README.md": readme,
        "requirements_map.json": json.dumps(
            {"schema": SCHEMA_PACKAGE, "commit": commit, "requirements": requirements}, indent=2, sort_keys=True
        ) + "\n",
        "authorization_snapshot.json": json.dumps(
            {"commit": commit, "records": approvals,
             "absent": [row for row in ("A-04", "A-05") if not (ROOT / "approvals" / f"{row}.json").is_file()],
             "note": "digests recomputed with scripts/phase12_records.py; integrity is not identity"},
            indent=2, sort_keys=True,
        ) + "\n",
        "gate_output.txt": gate["raw"] if gate["raw"].endswith("\n") else gate["raw"] + "\n",
        "blockers.json": json.dumps({"commit": commit, "blockers": blockers}, indent=2, sort_keys=True) + "\n",
    }
    return rows


def build() -> tuple[dict, dict]:
    commit = git("rev-parse", "HEAD")
    requirements = requirement_rows()
    approvals = authorization_rows()
    gate = gate_snapshot()
    a04 = (ROOT / "approvals" / "A-04.json").is_file()
    blockers = [
        {"id": "B-01", "blocker": "A-04 (account financial fields) not granted", "state": "OPEN",
         "evidence": f"approvals/A-04.json present={a04}"},
        {"id": "B-02", "blocker": "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED", "state": "OPEN",
         "evidence": "phase12 gate blocker list"},
        {"id": "B-03", "blocker": "historical server clock / DST rule unverified", "state": "OPEN",
         "evidence": "reports/BROKER_OFFICIAL_CONDITIONS_RESEARCH_20261204.md"},
        {"id": "B-04", "blocker": "DEMO commission schedule unverified", "state": "OPEN",
         "evidence": "reports/BROKER_SPECIFICATION_REPORT.md"},
        {"id": "B-06", "blocker": "no independent reviewer context in this environment", "state": "OPEN",
         "evidence": "this package cannot close itself"},
    ]
    files = package_files(commit, requirements, approvals, gate, blockers)
    manifest = {
        "schema": SCHEMA_PACKAGE,
        "commit": commit,
        "files": [],
    }
    package = {"commit": commit, "gate": gate, "requirements": requirements, "files": files, "manifest": manifest}
    findings = four_pass(commit)
    return package, findings


def write_package(package: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in package["files"].items():
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    entries = []
    for name in sorted(package["files"]):
        entries.append(f"{sha256_file(OUT / name)}  {name}")
    (OUT / "SHA256SUMS.txt").write_text("\n".join(entries) + "\n", encoding="ascii", newline="\n")
    manifest = {
        "schema": SCHEMA_PACKAGE,
        "commit": package["commit"],
        "files": [
            {"path": name, "sha256": sha256_file(OUT / name), "bytes": (OUT / name).stat().st_size}
            for name in sorted(package["files"])
        ],
        "independent_review": "PENDING",
        "note": "hashes prove content identity only",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the Phase 12 blind-review package and run four passes")
    parser.add_argument("--check", action="store_true", help="verify the package matches the tree")
    args = parser.parse_args(argv)

    package, findings = build()

    if args.check:
        problems = []
        for name, text in package["files"].items():
            path = OUT / name
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                problems.append(f"drift:{name}")
        findings_path = ROOT / "artifacts" / "four_pass" / "findings.json"
        if not findings_path.is_file():
            problems.append("missing:findings.json")
        print(json.dumps({"ok": not problems, "problems": problems}, indent=2))
        return 0 if not problems else 2

    write_package(package)
    (ROOT / "artifacts" / "four_pass").mkdir(parents=True, exist_ok=True)
    (ROOT / "artifacts" / "four_pass" / "findings.json").write_text(
        json.dumps(findings, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    (ROOT / "FOUR_PASS_INSPECTION.md").write_text(findings_markdown(findings) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(
        {
            "package": str(OUT),
            "files": len(package["files"]),
            "gate_exit": package["gate"]["exit_code"],
            "gate_blockers": package["gate"]["blockers"],
            "four_pass": findings["summary"],
        },
        indent=2,
    ))
    return 0 if findings["summary"]["open"] == 0 else 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
