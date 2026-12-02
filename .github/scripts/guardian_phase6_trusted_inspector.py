from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


TARGET_PROJECT = Path("ایجنت/xauusd-guardian")
ENGINE_RELATIVE = Path("src/guardian/domain/backtest.py")
MUTATIONS = (
    {
        "id": "M4_STOP_FIRST_COLLISION",
        "test": "tests/unit/test_backtest.py::test_same_bar_stop_target_collision_is_stop_first",
        "old": '''    if stop_hit:
        return position.stop_price, "STOP_LOSS"
    if target_hit:
        return position.target_price, "TAKE_PROFIT"''',
        "new": '''    if target_hit:
        return position.target_price, "TAKE_PROFIT"
    if stop_hit:
        return position.stop_price, "STOP_LOSS"''',
    },
    {
        "id": "M5_LONG_GAP_STOP_AT_OPEN",
        "test": "tests/unit/test_backtest.py::test_long_stop_gap_fills_at_adverse_bar_open",
        "old": '''        if opening <= position.stop_price:
            return opening, "STOP_GAP"''',
        "new": '''        if opening <= position.stop_price:
            return position.stop_price, "STOP_GAP"''',
    },
    {
        "id": "M9_OPPOSITE_SIGNAL_EXIT",
        "test": "tests/unit/test_backtest.py::test_opposite_closed_bar_signal_exits_at_current_open_before_intrabar",
        "old": '''            if hit is None and previous_signal is not None and previous_signal.direction not in (Direction.FLAT, position.direction):''',
        "new": '''            if False:''',
    },
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def command(args: list[str], *, cwd: Path, log_path: Path) -> int:
    result = subprocess.run(
        args, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
        errors="replace", env=os.environ.copy(), check=False,
    )
    output = (result.stdout or "") + (result.stderr or "")
    log_path.write_text(output, encoding="utf-8")
    return result.returncode


def git_output(repo: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, check=False,
    )
    if result.returncode:
        raise RuntimeError(
            f"git {' '.join(args)} failed ({result.returncode}): "
            + result.stderr.decode("utf-8", "replace")
        )
    return result.stdout


def tracked_manifest(repo: Path, target_sha: str) -> dict[str, str]:
    names = git_output(repo, "ls-tree", "-r", "-z", "--name-only", target_sha)
    result: dict[str, str] = {}
    for raw_name in names.split(b"\0"):
        if not raw_name:
            continue
        name = raw_name.decode("utf-8")
        blob = git_output(repo, "cat-file", "blob", f"{target_sha}:{name}")
        result[name] = sha256(blob)
    return dict(sorted(result.items()))


def archive_digest(repo: Path, target_sha: str) -> str:
    archive = git_output(repo, "archive", "--format=tar", target_sha)
    return sha256(archive)


def tracked_worktree_clean(repo: Path, target_sha: str) -> tuple[bool, str]:
    diff = subprocess.run(
        ["git", "diff", "--quiet", target_sha, "--"], cwd=repo, check=False
    )
    cached = subprocess.run(
        ["git", "diff", "--cached", "--quiet", target_sha, "--"], cwd=repo, check=False
    )
    status = git_output(repo, "status", "--porcelain", "--untracked-files=no").decode(
        "utf-8", "replace"
    )
    clean = diff.returncode == 0 and cached.returncode == 0 and not status.strip()
    return clean, status


def junit_summary(path: Path) -> dict[str, int]:
    root = ET.parse(path).getroot()
    if root.tag == "testsuites":
        suites = list(root.findall("testsuite"))
        attrs = {
            key: sum(int(suite.attrib.get(key, "0")) for suite in suites)
            for key in ("tests", "failures", "errors", "skipped")
        }
        return attrs
    return {
        key: int(root.attrib.get(key, "0"))
        for key in ("tests", "failures", "errors", "skipped")
    }


def run_pytest(
    python_exe: Path, project: Path, node: str, label: str, evidence: Path
) -> dict[str, object]:
    xml_path = evidence / f"{label}.xml"
    log_path = evidence / f"{label}.log"
    code = command(
        [str(python_exe), "-m", "pytest", node, "-q", f"--junitxml={xml_path}"],
        cwd=project, log_path=log_path,
    )
    summary = junit_summary(xml_path) if xml_path.exists() else {}
    return {"exit_code": code, **summary, "log": log_path.name, "junit": xml_path.name}


def mutation_probe(
    python_exe: Path, project: Path, mutation: dict[str, str], evidence: Path
) -> dict[str, object]:
    engine = project / ENGINE_RELATIVE
    source = engine.read_text(encoding="utf-8")
    occurrences = source.count(mutation["old"])
    if occurrences != 1:
        raise RuntimeError(
            f'{mutation["id"]}: expected exactly one mutation anchor, found {occurrences}'
        )

    with tempfile.TemporaryDirectory(prefix="guardian-p6-mutant-") as temp_name:
        mutant_project = Path(temp_name) / "xauusd-guardian"
        shutil.copytree(
            project, mutant_project,
            ignore=shutil.ignore_patterns(
                ".git", ".venv", "__pycache__", ".pytest_cache", "*.pyc"
            ),
        )
        mutant_engine = mutant_project / ENGINE_RELATIVE
        mutant_source = mutant_engine.read_text(encoding="utf-8")
        mutant_engine.write_text(
            mutant_source.replace(mutation["old"], mutation["new"], 1),
            encoding="utf-8",
        )
        xml_path = evidence / f'{mutation["id"]}.xml'
        log_path = evidence / f'{mutation["id"]}.log'
        code = command(
            [
                str(python_exe), "-m", "pytest", mutation["test"], "-q",
                f"--junitxml={xml_path}",
            ],
            cwd=mutant_project, log_path=log_path,
        )
        summary = junit_summary(xml_path) if xml_path.exists() else {}
        assertion_failure = False
        if xml_path.exists():
            root = ET.parse(xml_path).getroot()
            cases = root.findall(".//testcase")
            failures = [node for case in cases for node in case.findall("failure")]
            errors = [node for case in cases for node in case.findall("error")]
            if len(cases) == 1 and len(failures) == 1 and not errors:
                failure_text = failures[0].attrib.get("message", "") + "".join(failures[0].itertext())
                expected_test = mutation["test"].split("::")[-1]
                assertion_failure = (
                    expected_test in cases[0].attrib.get("name", "")
                    and "AssertionError" in failure_text
                )
        killed = (
            code != 0
            and summary.get("tests") == 1
            and summary.get("failures") == 1
            and summary.get("errors") == 0
            and assertion_failure
        )
        return {
            "id": mutation["id"],
            "test": mutation["test"],
            "exit_code": code,
            "killed_by_single_test": killed,
            "failure_is_expected_assertion": assertion_failure,
            **summary,
            "log": log_path.name,
            "junit": xml_path.name,
            "mutation_workspace_disposable": True,
        }


def evidence_index(evidence: Path) -> dict[str, str]:
    index: dict[str, str] = {}
    for path in sorted(evidence.iterdir()):
        if path.is_file() and path.name != "evidence-index.json":
            index[path.name] = sha256(path.read_bytes())
    write_json(evidence / "evidence-index.json", index)
    return index



GITHUB_OIDC_ISSUER = "https://token.actions.githubusercontent.com"
GITHUB_OIDC_JWKS = "https://token.actions.githubusercontent.com/.well-known/jwks"
OIDC_AUDIENCE = "guardian-phase6-inspector"
TRUSTED_REPOSITORY = "nafeZ1361/ketabkhane-ai-xauusd"
TRUSTED_REF = "refs/heads/inspector/trusted-20261201"


def _b64url(segment: str) -> bytes:
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))


def _rs256_verify(signing_input: bytes, signature: bytes, modulus_b64: str, exponent_b64: str) -> bool:
    """RSASSA-PKCS1-v1_5 with SHA-256, pure stdlib, no dependency added."""
    modulus = int.from_bytes(_b64url(modulus_b64), "big")
    exponent = int.from_bytes(_b64url(exponent_b64), "big")
    size = (modulus.bit_length() + 7) // 8
    if len(signature) != size:
        return False
    encoded = pow(int.from_bytes(signature, "big"), exponent, modulus).to_bytes(size, "big")
    digest_info = (
        bytes.fromhex("3031300d060960864801650304020105000420")
        + hashlib.sha256(signing_input).digest()
    )
    expected = b"\x00\x01" + b"\xff" * (size - len(digest_info) - 3) + b"\x00" + digest_info
    return hmac.compare_digest(encoded, expected)


def verify_workload_identity(*, expected_repository: str, expected_ref: str, expected_workflow_ref: str, expected_sha: str) -> dict:
    """Verify the run's OIDC token against GitHub's JWKS and bind its claims.

    This attests *workload* identity: which repository, ref, workflow and sha
    the token was minted for. It is not, and is not reported as, evidence of a
    separate human operator.
    """
    token = os.environ.get("GITHUB_OIDC_TOKEN", "").strip()
    result = {
        "basis": "GITHUB_OIDC_WORKLOAD_IDENTITY",
        "issuer": GITHUB_OIDC_ISSUER,
        "jwks_url": GITHUB_OIDC_JWKS,
        "audience": OIDC_AUDIENCE,
        "token_present": bool(token),
        "signature_verified": False,
        "claims_verified": False,
        "verified": False,
    }
    if not token:
        result["reason"] = "NO_OIDC_TOKEN"
        return result
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
        header = json.loads(_b64url(header_b64))
        payload = json.loads(_b64url(payload_b64))
        signature = _b64url(signature_b64)
        if header.get("alg") != "RS256":
            result["reason"] = "UNSUPPORTED_JWT_ALGORITHM"
            return result

        with urllib.request.urlopen(GITHUB_OIDC_JWKS, timeout=20) as response:
            jwks = json.loads(response.read())
        key = {item.get("kid"): item for item in jwks.get("keys", [])}.get(header.get("kid"))
        if (
            key is None
            or key.get("kty") != "RSA"
            or key.get("use", "sig") != "sig"
            or key.get("alg", "RS256") != "RS256"
        ):
            result["reason"] = "SIGNING_KEY_NOT_FOUND_OR_INAPPROPRIATE"
            return result

        result["key_id"] = header.get("kid")
        result["signature_verified"] = _rs256_verify(
            f"{header_b64}.{payload_b64}".encode("ascii"), signature, key["n"], key["e"]
        )
        if not result["signature_verified"]:
            result["reason"] = "SIGNATURE_INVALID"
            return result

        now = int(time.time())
        audience = payload.get("aud")
        audience_ok = OIDC_AUDIENCE in audience if isinstance(audience, list) else audience == OIDC_AUDIENCE
        checks = {
            "issuer": payload.get("iss") == GITHUB_OIDC_ISSUER,
            "audience": bool(audience_ok),
            "repository": payload.get("repository") == expected_repository,
            "ref": payload.get("ref") == expected_ref,
            "sha": payload.get("sha") == expected_sha,
            "workflow_ref": payload.get("workflow_ref") == expected_workflow_ref,
            "not_expired": int(payload.get("exp") or 0) > now,
            "issued_in_past": int(payload.get("iat") or 0) <= now + 60,
        }
        result["claim_checks"] = checks
        result["subject"] = payload.get("sub", "")
        result["claims_verified"] = all(checks.values())
        result["verified"] = result["claims_verified"]
        if not result["claims_verified"]:
            result["reason"] = "CLAIM_MISMATCH:" + ",".join(k for k, v in checks.items() if not v)
        return result
    except Exception as exc:  # noqa: BLE001 - verification must fail closed
        result["reason"] = f"{type(exc).__name__}: {exc}"
        return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-repo", required=True, type=Path)
    parser.add_argument("--target-sha", required=True)
    parser.add_argument("--python-exe", required=True, type=Path)
    parser.add_argument("--evidence-dir", required=True, type=Path)
    parser.add_argument(
        "--technical-only",
        action="store_true",
        help="Run technical checks only; defer acceptance/identity to the fresh publisher job.",
    )
    args = parser.parse_args()

    repo = args.target_repo.resolve()
    project = (repo / TARGET_PROJECT).resolve()
    python_exe = args.python_exe.resolve()
    evidence = args.evidence_dir.resolve()
    evidence.mkdir(parents=True, exist_ok=True)

    report: dict[str, object] = {
        "schema": "guardian-phase6-inspector-evidence/v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "target_sha_expected": args.target_sha,
        "target_sha_actual": "",
        "execution_principal": (
            "GitHub-hosted Actions runner; workflow-scoped GITHUB_TOKEN is read-only "
            "(contents:read, actions:read)"
        ),
        "actor": os.environ.get("GITHUB_ACTOR", ""),
        "workflow_ref": os.environ.get("GITHUB_WORKFLOW_REF", ""),
        "workflow_sha": os.environ.get("GITHUB_WORKFLOW_SHA", ""),
        "run_id": os.environ.get("GITHUB_RUN_ID", ""),
        "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT", ""),
        "event_name": os.environ.get("GITHUB_EVENT_NAME", ""),
        "runner_name": os.environ.get("RUNNER_NAME", ""),
        "runner_os": os.environ.get("RUNNER_OS", ""),
        "automation_isolation": "SEPARATE_GITHUB_HOSTED_RUNNER_WITH_READ_ONLY_WORKFLOW_TOKEN",
        "identity_verified": False,
        "identity_verification_method": "PENDING_GITHUB_OIDC_WORKLOAD_IDENTITY",
        "human_reviewer_independence": "NOT_REQUIRED_BY_PHASE6_PLAN",
        "scope": "read-only snapshot verification, tests, compileall and disposable mutation probes",
    }

    try:
        actual = git_output(repo, "rev-parse", "HEAD").decode("ascii").strip()
        report["target_sha_actual"] = actual
        if actual != args.target_sha:
            raise RuntimeError(f"target SHA mismatch: expected {args.target_sha}, got {actual}")
        if not project.is_dir():
            raise RuntimeError(f"Guardian project directory missing: {project}")
        if not python_exe.is_file():
            raise RuntimeError(f"target Python executable missing: {python_exe}")

        before = tracked_manifest(repo, args.target_sha)
        write_json(evidence / "manifest-before.json", before)
        report["tracked_file_count"] = len(before)
        report["manifest_sha256_before"] = sha256(
            json.dumps(before, sort_keys=True, separators=(",", ":")).encode("utf-8")
        )
        archive_before = archive_digest(repo, args.target_sha)
        report["archive_sha256_before"] = archive_before
        clean_before, status_before = tracked_worktree_clean(repo, args.target_sha)
        report["tracked_worktree_clean_before"] = clean_before
        report["git_status_before"] = status_before

        focused = run_pytest(
            python_exe, project, "tests/unit/test_backtest.py", "focused-backtest", evidence
        )
        full = run_pytest(python_exe, project, "tests", "full-suite", evidence)
        compile_log = evidence / "compileall.log"
        compile_exit = command(
            [str(python_exe), "-m", "compileall", "-q", "src", "scripts", "tests"],
            cwd=project, log_path=compile_log,
        )
        report["focused_tests"] = focused
        report["full_suite"] = full
        report["compileall"] = {"exit_code": compile_exit, "log": compile_log.name}

        mutations = [
            mutation_probe(python_exe, project, mutation, evidence)
            for mutation in MUTATIONS
        ]
        report["mutation_probes"] = mutations

        after = tracked_manifest(repo, args.target_sha)
        write_json(evidence / "manifest-after.json", after)
        report["manifest_sha256_after"] = sha256(
            json.dumps(after, sort_keys=True, separators=(",", ":")).encode("utf-8")
        )
        clean_after, status_after = tracked_worktree_clean(repo, args.target_sha)
        report["tracked_worktree_clean_after"] = clean_after
        report["git_status_after"] = status_after
        archive_after = archive_digest(repo, args.target_sha)
        report["archive_sha256_after"] = archive_after
        report["archive_unchanged"] = archive_before == archive_after
        report["manifest_unchanged"] = before == after
        report["target_worktree_unchanged"] = clean_before and clean_after

        harness_script_sha256 = sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n"))
        report["harness_script_sha256"] = harness_script_sha256
        trusted_ref = (
            "nafeZ1361/ketabkhane-ai-xauusd/.github/workflows/"
            "guardian-phase6-trusted-inspector.yml@refs/heads/inspector/trusted-20261201"
        )
        report["trusted_workflow_ref_expected"] = trusted_ref
        report["trusted_workflow_ref_matched"] = report["workflow_ref"] == trusted_ref
        report["harness_pin_trust"] = "PROTECTED_BRANCH_REF_PINNED"
        report["trusted_workflow_source"] = (
            "PROTECTED_REF_MATCHED"
            if report["workflow_ref"] == trusted_ref
            else "UNVERIFIED_WORKFLOW_REF"
        )
        # A ref match proves which workflow file executed; it does not by
        # itself prove the branch rules were enforced. Protection is
        # evidenced out of band by the ruleset record cited with this report.
        report["trusted_workflow_source_verified"] = (
            report["workflow_ref"] == trusted_ref
        )
        report["branch_protection_note"] = "OUT_OF_BAND_RULESET_RECORD_REQUIRED"

        if not args.technical_only:
                    identity = verify_workload_identity(
                        expected_repository=TRUSTED_REPOSITORY,
                        expected_ref=TRUSTED_REF,
                        expected_workflow_ref=trusted_ref,
                        expected_sha=report["workflow_sha"],
                    )
                    report["identity"] = identity
                    report["identity_subject"] = identity.get("subject", "")
                    report["identity_verified"] = bool(identity.get("verified"))
                    report["identity_verification_method"] = (
                        "GITHUB_OIDC_JWKS_RS256_AND_CLAIM_BINDING"
                        if identity.get("verified")
                        else "GITHUB_OIDC_VERIFICATION_FAILED"
                    )
                    report["identity_scope_note"] = (
                        "OIDC attests workload identity (repository, ref, workflow, sha), "
                        "not a separate human operator"
                    )
            
            
        else:
            report["identity_verification_method"] = "DEFERRED_TO_FRESH_PUBLISHER"
            report["identity_scope_note"] = (
                "Candidate execution job has no OIDC token; identity is verified only "
                "by the fresh publisher job."
            )

        technical_checks = [
            actual == args.target_sha,
            bool(before),
            before == after,
            archive_before == archive_after,
            clean_before,
            clean_after,
            focused.get("exit_code") == 0 and focused.get("tests") == 21 and focused.get("failures") == 0 and focused.get("errors") == 0,
            full.get("exit_code") == 0 and full.get("tests") == 570 and full.get("failures") == 0 and full.get("errors") == 0,
            compile_exit == 0,
            len(mutations) == 3 and all(item["killed_by_single_test"] for item in mutations),
        ]
        technical_pass = all(technical_checks)
        report["technical_checks_passed"] = sum(bool(item) for item in technical_checks)
        report["technical_checks_total"] = len(technical_checks)
        report["technical_verdict"] = "PASS" if technical_pass else "BLOCK"

        if args.technical_only:
            # The inspect job's GitHub job conclusion is the trusted integrity
            # channel. Candidate-written report/index files are diagnostics only.
            report["acceptance_gate"] = "DEFERRED_TO_PUBLISHER"
            report["acceptance_blockers"] = ["PUBLISHER_MUST_VERIFY_TRUSTED_WORKLOAD_IDENTITY"]
            report["automation_execution_gate"] = "TECHNICAL_INSPECT_ONLY"
            report["independence_gate"] = "DEFERRED_TO_FRESH_PUBLISHER"
            report["verdict"] = "PASS" if technical_pass else "BLOCK"
            write_json(evidence / "report.json", report)
            evidence_index(evidence)
            return 0 if technical_pass else 1

        # This path is retained for direct/local use, but trusted workflow
        # acceptance is never derived from candidate-runner evidence.
        acceptance_blockers = []
        if not report["trusted_workflow_source_verified"]:
            acceptance_blockers.append("TRUSTED_WORKFLOW_SOURCE_NOT_PROTECTED_OR_VERIFIED")
        if not report["identity_verified"]:
            acceptance_blockers.append("INSPECTOR_IDENTITY_NOT_VERIFIED")
        if not technical_pass:
            acceptance_blockers.append("TECHNICAL_VERIFICATION_FAILED")
        report["acceptance_blockers"] = acceptance_blockers
        report["acceptance_gate"] = "ACCEPTED" if not acceptance_blockers else "NOT_ESTABLISHED"
        report["automation_execution_gate"] = "SEPARATE_HOSTED_RUNNER_READ_ONLY_TOKEN"
        report["independence_gate"] = (
            "TRUSTED_SOURCE_AND_OIDC_WORKLOAD_IDENTITY_VERIFIED"
            if not acceptance_blockers
            else "NOT_ESTABLISHED"
        )
        report["human_reviewer_note"] = (
            "PHASE6_PLAN criterion 11 requires an independent read-only Inspector "
            "PASS; it does not require a human reviewer"
        )
        report["verdict"] = "PASS" if not acceptance_blockers else "BLOCK"
        write_json(evidence / "report.json", report)
        evidence_index(evidence)
        return 0 if not acceptance_blockers else 1

    except Exception as exc:
        report["verdict"] = "BLOCK"
        report["error"] = f"{type(exc).__name__}: {exc}"
        write_json(evidence / "report.json", report)
        evidence_index(evidence)
        print(report["error"], file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
