"""Pinned Phase 11 read-only readiness Inspector.

Uses the previously pinned Phase 10 primitives for manifesting, ACL probing,
static safety review, focused/full tests and mutation probes. Phase 11-specific
checks deliberately keep DEMO disabled and validate the recorded Phase 1 owner acceptance
without treating the Inspector as the source of that approval.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, sys
from datetime import datetime, timezone
from pathlib import Path
import phase10_inspector as base

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def phase11_docs(root: Path):
    findings = []
    required = {
        "PHASE11_PLAN.md": ["NOT DEMO-READY", "PHASE11_CONTROL_EVIDENCE_MATRIX.md", "PHASE11_RECOVERY_RUNBOOK.md"],
        "PHASE11_READINESS_GAP_REGISTER.md": ["TECHNICAL READINESS PASS", "D-055", "independent read-only Inspector PASS"],
        "PHASE11_RECOVERY_RUNBOOK.md": ["pytest", "tmp_path", "does not authorize clearing a real kill switch"],
        "PHASE11_CONTROL_EVIDENCE_MATRIX.md": ["110 existing test functions", "test_firewall_policy.py", "test_firewall_risk.py", "test_monitoring.py", "test_config.py"],
        "PROJECT_STATE.md": ["TECHNICAL READINESS PASS — ACCEPTANCE RECHECK PENDING", "DEMO remains disabled"],
    }
    for name, tokens in required.items():
        p = root / name
        if not p.is_file():
            findings.append({"severity":"BLOCKER","id":"PHASE11-MISSING-"+name,"detail":"Required Phase 11 evidence document is missing."})
            continue
        text = p.read_text(encoding="utf-8")
        for token in tokens:
            if token not in text:
                findings.append({"severity":"BLOCKER","id":"PHASE11-DOC-"+name+"-"+sha(token.encode())[:8],"detail":name+" is missing a required status/safety/evidence statement."})
    plan = (root/"PHASE11_PLAN.md").read_text(encoding="utf-8")
    if re.search(r"(?im)^Status:\\s*ACCEPTED\\b", plan):
        findings.append({"severity":"BLOCKER","id":"PHASE11-PREMATURE-ACCEPTANCE","detail":"Phase 11 plan claims acceptance before all gates are independently satisfied."})
    state = (root/"PROJECT_STATE.md").read_text(encoding="utf-8")
    if "PRE-REGISTERED / NOT STARTED" in state and "| 11 DEMO readiness |" in state:
        findings.append({"severity":"BLOCKER","id":"PHASE11-STATE-STALE","detail":"Project state has a stale Phase 11 status."})
    # This is intentionally a blocker, not an automated waiver.
    settings_path = root/"src/guardian/config/settings.py"
    schemas_path = root/"src/guardian/contracts/schemas.py"
    config_test_path = root/"tests/unit/test_config.py"
    if not settings_path.is_file() or not schemas_path.is_file() or not config_test_path.is_file():
        findings.append({"severity":"BLOCKER","id":"CONFIG-SCHEMA-SOURCE-MISSING","detail":"Strict config/schema implementation or tests are missing."})
    else:
        settings_source = settings_path.read_text(encoding="utf-8")
        schema_source = schemas_path.read_text(encoding="utf-8")
        config_tests = config_test_path.read_text(encoding="utf-8")
        for token in ("SUPPORTED_SCHEMA_VERSION = 1", "schema_version != SUPPORTED_SCHEMA_VERSION", "if mode is ExecutionMode.DEMO", "unknown top-level key(s)"):
            if token not in settings_source:
                findings.append({"severity":"BLOCKER","id":"CONFIG-FAIL-CLOSED-"+sha(token.encode())[:8],"detail":"Strict configuration loader is missing an expected fail-closed guard."})
        if "SCHEMA_VERSION = 2" not in schema_source:
            findings.append({"severity":"BLOCKER","id":"CONTRACT-SCHEMA-VERSION","detail":"Cross-boundary contract schema version is not explicit."})
        for token in ("test_unsupported_schema_version_is_rejected", "test_expectation_schema_version_is_enforced", "test_demo_execution_mode_is_rejected_without_approval", "test_fail_closed_switch_cannot_be_disabled"):
            if token not in config_tests:
                findings.append({"severity":"BLOCKER","id":"CONFIG-TEST-MISSING-"+sha(token.encode())[:8],"detail":"A required fail-closed configuration/schema test is missing."})
    decision_log = (root/"DECISIONS_LOG.md").read_text(encoding="utf-8")
    phase1_report = (root/"reports/AUDIT-PHASE1-F7F8.md").read_text(encoding="utf-8-sig").lower()
    marker = "## D-055 — Phase 1 owner acceptance"
    d055 = decision_log.split(marker, 1)[1] if marker in decision_log else ""
    owner_acceptance_valid = all(token in d055 for token in (
        "**Decision: Phase 1 ACCEPTED.**",
        "**Owner authorization provenance:** explicit approval was given by the project owner in the ChatGPT conversation on 2026-12-02.",
        "**W1:**", "**W2:**", "**W3:**",
        "does not claim a GitHub review, cryptographic signature",
    )) and all(token in phase1_report for token in (
        "all seven checks pass", "93 passed", "no must-fix finding remains",
        "phase 1 can be accepted", "**w1", "**w2", "**w3",
    ))
    if not owner_acceptance_valid:
        findings.append({"severity":"BLOCKER","id":"PHASE1-DISPOSITION-MISSING","detail":"D-055 owner acceptance or its independent Phase 1 evidence/residual-risk record is missing or incomplete."})
    return findings

def main():
    ap = argparse.ArgumentParser()
    for name in ("project-root","evidence-root","output-json","output-md","target-commit","harness-commit","inspector-sid","runner-sid"):
        ap.add_argument("--"+name, required=True)
    a = ap.parse_args()
    root = Path(a.project_root).resolve()
    evidence = Path(a.evidence_root).resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    result = {
        "schema":"guardian-phase11-independent-readiness/v1",
        "verdict":"READINESS_BLOCKED",
        "acceptance_gate":"BLOCKED",
        "target_commit":a.target_commit,
        "harness_commit":a.harness_commit,
        "started_at_utc":datetime.now(timezone.utc).isoformat(),
        "inspector_identity":{"inspector_sid":a.inspector_sid,"runner_sid":a.runner_sid,"distinct":bool(a.inspector_sid and a.runner_sid and a.inspector_sid != a.runner_sid)},
        "checks":{},
        "findings":[],
    }
    blockers=[]
    if not result["inspector_identity"]["distinct"]:
        blockers.append({"severity":"BLOCKER","id":"IDENTITY","detail":"Inspector identity is not distinct from runner."})
    if not re.fullmatch(r"[0-9a-f]{40}",a.target_commit):
        blockers.append({"severity":"BLOCKER","id":"TARGET-SHA","detail":"Target SHA is not a full lowercase commit SHA."})
    before=base.manifest(root)
    before_hash=sha(json.dumps(before,sort_keys=True,separators=(",",":")).encode())
    result["checks"]["manifest_before"]={"file_count":len(before),"sha256":before_hash}
    ro=base.readonly_probe(root)
    result["checks"]["read_only_probe"]=ro
    if not ro["passed"]:
        blockers.append({"severity":"BLOCKER","id":"READ-ONLY","detail":"Inspector identity could write to frozen source."})
    env=dict(os.environ)
    env["PYTEST_ADDOPTS"]="-p no:cacheprovider"
    env["PYTHONDONTWRITEBYTECODE"]="1"
    focused=base.run([sys.executable,"-m","pytest","-o","addopts=","-q","-x"]+base.FOCUSED,root,900,env)
    focused_n=base.passed(focused["stdout"]+focused["stderr"])
    result["checks"]["focused"]={"exit_code":focused["exit_code"],"passed":focused_n,"logs":focused}
    if focused["exit_code"] or focused_n < 286:
        blockers.append({"severity":"BLOCKER","id":"FOCUSED-TESTS","detail":"Focused security/control tests failed or regressed below 286."})
    phase11_files=[
        "tests/unit/test_firewall_kill_switch.py",
        "tests/unit/test_firewall_policy.py",
        "tests/unit/test_firewall_risk.py",
        "tests/unit/test_audit_trail.py",
        "tests/unit/test_monitoring.py",
        "tests/unit/test_logging_redaction.py",
        "tests/unit/test_config.py",
    ]
    control=base.run([sys.executable,"-m","pytest","-o","addopts=","-q","-x"]+phase11_files,root,600,env)
    control_n=base.passed(control["stdout"]+control["stderr"])
    result["checks"]["phase11_control_fixtures"]={"exit_code":control["exit_code"],"passed":control_n,"logs":control}
    if control["exit_code"] or control_n < 110:
        blockers.append({"severity":"BLOCKER","id":"PHASE11-CONTROLS","detail":"The six Phase 11 control fixture suites failed or produced fewer than 110 passing cases."})
    full=base.run([sys.executable,"-m","pytest","-o","addopts=","-q","-x"],root,1800,env)
    full_n=base.passed(full["stdout"]+full["stderr"])
    result["checks"]["full_suite"]={"exit_code":full["exit_code"],"passed":full_n,"logs":full}
    if full["exit_code"] or full_n < 647:
        blockers.append({"severity":"BLOCKER","id":"FULL-SUITE","detail":"Full Guardian test suite failed or regressed below 647."})
    compile_env=dict(env)
    compile_env["PYTHONPYCACHEPREFIX"]=str(evidence/"compile-cache")
    comp=base.run([sys.executable,"-m","compileall","-q","src","scripts","tests"],root,300,compile_env)
    result["checks"]["compileall"]={"exit_code":comp["exit_code"],"logs":comp}
    if comp["exit_code"]:
        blockers.append({"severity":"BLOCKER","id":"COMPILEALL","detail":"compileall failed."})
    static_findings,static_summary=base.static_audit(root)
    result["checks"]["static_safety"]=static_summary
    blockers.extend(x for x in static_findings if x["severity"]=="BLOCKER")
    result["findings"].extend(x for x in static_findings if x["severity"]!="BLOCKER")
    doc_findings=phase11_docs(root)
    result["findings"].extend(x for x in doc_findings if x["id"] == "PHASE1-PROVISIONAL")
    blockers.extend(x for x in doc_findings if x["id"] != "PHASE1-PROVISIONAL")
    mutations=[
        base.mutate(root,evidence,sys.executable,"src/guardian/firewall/policy.py",'return PolicyDecision(False, "DEMO_EXECUTION_DISABLED_IN_PHASE_5")','return PolicyDecision(True, "MUTANT")',"tests/unit/test_firewall_execution_disabled.py","phase5-policy"),
        base.mutate(root,evidence,sys.executable,"src/guardian/audit/trail.py",'if value["record_sha256"] != _hash_record(base):','if False and value["record_sha256"] != _hash_record(base):',"tests/unit/test_audit_trail.py","phase5-audit"),
        base.mutate(root,evidence,sys.executable,"src/guardian/monitoring.py",'if age < 0 or age > timeout_s or not raw["restricted"] or not raw["ipc_authenticated"]:','if age < -1 or not raw["restricted"] or not raw["ipc_authenticated"]:',"tests/unit/test_monitoring.py::test_stale_worker_heartbeat_blocks","phase7-heartbeat"),
        base.mutate(root,evidence,sys.executable,"src/guardian/monitoring.py","count = TamperEvidentAuditTrail(audit_path).verify()","count = 1","tests/unit/test_monitoring.py::test_tampered_audit_trail_blocks","phase7-audit"),
    ]
    result["checks"]["mutation_probes"]=mutations
    for m in mutations:
        if not m["detected"]:
            blockers.append({"severity":"BLOCKER","id":"MUTATION-"+m["name"],"detail":"Safety mutation was not detected."})
    after=base.manifest(root)
    after_hash=sha(json.dumps(after,sort_keys=True,separators=(",",":")).encode())
    unchanged=before==after and before_hash==after_hash
    result["checks"]["manifest_after"]={"file_count":len(after),"sha256":after_hash}
    result["checks"]["source_unchanged"]=unchanged
    if not unchanged:
        blockers.append({"severity":"BLOCKER","id":"SOURCE-CHANGED","detail":"Frozen source changed during inspection."})
    result["findings"].extend(blockers)
    result["finished_at_utc"]=datetime.now(timezone.utc).isoformat()
    result["process_gate_pass"]=not blockers
    # The Inspector validates the recorded owner decision but does not create or impersonate it.
    result["technical_readiness"]="PASS" if result["process_gate_pass"] else "BLOCKED"
    result["acceptance_gate"]="BLOCKED" if blockers else "ELIGIBLE_FOR_OWNER_ACCEPTANCE"
    result["verdict"]="READINESS_BLOCKED" if blockers else "READINESS_EVIDENCE_COMPLETE"
    jb=(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
    jp=Path(a.output_json); jp.parent.mkdir(parents=True,exist_ok=True); jp.write_bytes(jb)
    jh=sha(jb); jp.with_suffix(jp.suffix+".sha256").write_text(f"{jh}  {jp.name}\n",encoding="ascii")
    lines=[
        "# Guardian Phase 11 — Independent Readiness Inspection","",
        f"Verdict: {result['verdict']}",
        f"Technical readiness: {result['technical_readiness']}",
        f"Acceptance gate: {result['acceptance_gate']}",
        f"Target commit: {a.target_commit}",
        f"Pinned harness: {a.harness_commit}",
        f"Distinct Inspector identity: {result['inspector_identity']['distinct']}",
        f"Source files: {len(before)}",
        f"Manifest SHA-256: {before_hash}",
        f"Source unchanged: {unchanged}",
        f"Read-only probe: {ro['passed']}",
        f"Focused tests: {focused_n} (exit {focused['exit_code']})",
        f"Phase 11 control fixtures: {control_n} (exit {control['exit_code']})",
        f"Full tests: {full_n} (exit {full['exit_code']})",
        f"compileall exit: {comp['exit_code']}",
        f"Mutation probes: {sum(1 for x in mutations if x['detected'])}/{len(mutations)}",
        "",
        "## Findings",
    ]
    lines += [f"- {x['severity']} — {x['id']}: {x['detail']}" for x in result["findings"]] or ["- No findings."]
    lines += ["","Inspector did not modify the frozen source. This is not human sign-off, DEMO/LIVE authorization, a trading permission, or a profitability assessment.",f"Machine report SHA-256: {jh}",""]
    mb="\n".join(lines).encode()
    mp=Path(a.output_md); mp.write_bytes(mb); mp.with_suffix(mp.suffix+".sha256").write_text(f"{sha(mb)}  {mp.name}\n",encoding="ascii")
    print(json.dumps({"verdict":result["verdict"],"technical_readiness":result["technical_readiness"],"acceptance_gate":result["acceptance_gate"],"target":a.target_commit,"manifest_sha256":before_hash,"source_unchanged":unchanged,"read_only":ro["passed"],"focused":focused_n,"phase11_controls":control_n,"full":full_n,"compileall":comp["exit_code"],"mutations":[{"name":m["name"],"detected":m["detected"],"exit_code":m["exit_code"]} for m in mutations],"findings":result["findings"]},sort_keys=True))
    return 0 if result["process_gate_pass"] else 1

if __name__=="__main__":
    raise SystemExit(main())
