from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import multiprocessing
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import traceback


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(source: pathlib.Path):
    spec = importlib.util.spec_from_file_location("f5_candidate_kill_switch", source)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load candidate kill_switch module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run_case(name, fn, results):
    try:
        fn()
        results[name] = {"status": "PASS"}
    except Exception:
        results[name] = {"status": "FAIL", "traceback": traceback.format_exc()}


def inspect(args):
    root = pathlib.Path(args.project_root).resolve()
    source = root / "src/guardian/firewall/kill_switch.py"
    tests = root / "tests/unit/test_firewall_kill_switch.py"
    if not source.is_file() or not tests.is_file():
        raise RuntimeError("candidate F5 source or tests missing")
    if not re.fullmatch(r"[0-9a-f]{40}", args.target_commit):
        raise RuntimeError("target commit must be a full lowercase SHA-1")
    if not re.fullmatch(r"[0-9a-f]{40}", args.tree):
        raise RuntimeError("target tree must be a full lowercase SHA-1")

    candidate_root = root.parents[1]
    head = subprocess.check_output(
        ["git", "-C", str(candidate_root), "rev-parse", "HEAD"], text=True
    ).strip()
    tree = subprocess.check_output(
        ["git", "-C", str(candidate_root), "show", "-s", "--format=%T", "HEAD"], text=True
    ).strip()
    if head != args.target_commit or tree != args.tree:
        raise RuntimeError("candidate commit/tree changed after freeze")

    module = load_module(source)
    result = {
        "schema": "guardian-f5-trusted-inspection/v1",
        "verdict": "BLOCK",
        "target_commit": head,
        "tree": tree,
        "source_sha256": sha256(source),
        "candidate_test_sha256": sha256(tests),
        "python": sys.version,
        "platform": sys.platform,
        "checks": {},
    }

    def missing_is_active():
        with tempfile.TemporaryDirectory() as td:
            store = module.KillSwitchStore(pathlib.Path(td) / "state.json")
            assert store.is_active()
            assert store.read().state == "ACTIVE"

    def activate_recover_restart():
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td) / "state.json"
            store = module.KillSwitchStore(path)
            active = store.activate()
            assert active.active
            assert module.KillSwitchStore(path).read() == active
            cleared = store.recover(expected_generation=active.generation)
            assert not cleared.active
            assert not module.KillSwitchStore(path).is_active()

    def corrupt_marker_is_active():
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td) / "state.json"
            store = module.KillSwitchStore(path)
            active = store.activate()
            store.recover(expected_generation=active.generation)
            marker = path.with_name(f".{path.name}.active")
            marker.write_bytes(b"partial/corrupt")
            assert module.KillSwitchStore(path).is_active()

    def activation_failure_from_valid_clear():
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td) / "state.json"
            store = module.KillSwitchStore(path)
            active = store.activate()
            store.recover(expected_generation=active.generation)
            original_replace = module.os.replace

            def fail_replace(*a, **kw):
                raise OSError("injected replace failure")

            module.os.replace = fail_replace
            try:
                try:
                    store.activate()
                except module.KillSwitchError:
                    pass
                else:
                    raise AssertionError("activate must report persistence failure")
            finally:
                module.os.replace = original_replace
            assert store.is_active()
            assert module.KillSwitchStore(path).is_active()

    def marker_creation_failure_fallback():
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td) / "state.json"
            store = module.KillSwitchStore(path)
            active = store.activate()
            store.recover(expected_generation=active.generation)
            marker = path.with_name(f".{path.name}.active")
            marker.unlink()
            original_open = module.os.open

            def fail_marker(file, flags, *a, **kw):
                if pathlib.Path(file) == marker:
                    raise OSError("injected marker create failure")
                return original_open(file, flags, *a, **kw)

            module.os.open = fail_marker
            try:
                state = store.activate()
            finally:
                module.os.open = original_open
            assert state.active
            assert module.KillSwitchStore(path).is_active()

    def recovery_replace_failure_keeps_active():
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td) / "state.json"
            store = module.KillSwitchStore(path)
            active = store.activate()
            original_replace = module.os.replace

            def fail_replace(*a, **kw):
                raise OSError("injected recovery replace failure")

            module.os.replace = fail_replace
            try:
                try:
                    store.recover(expected_generation=active.generation)
                except module.KillSwitchError:
                    pass
                else:
                    raise AssertionError("recover must report persistence failure")
            finally:
                module.os.replace = original_replace
            assert store.is_active()
            assert module.KillSwitchStore(path).is_active()

    def recovery_generation_cas():
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td) / "state.json"
            store = module.KillSwitchStore(path)
            active = store.activate()
            try:
                store.recover(expected_generation=active.generation - 1)
            except module.KillSwitchError:
                pass
            else:
                raise AssertionError("stale generation must be rejected")
            assert store.is_active()

    def concurrent_process_activation():
        with tempfile.TemporaryDirectory() as td:
            path = pathlib.Path(td) / "state.json"
            code = (
                "import sys; from guardian.firewall.kill_switch import KillSwitchStore; "
                "s=KillSwitchStore(sys.argv[1]).activate(); print(s.generation)"
            )
            env = dict(os.environ)
            env["PYTHONPATH"] = str(root / "src")
            processes = [
                subprocess.Popen(
                    [sys.executable, "-c", code, str(path)],
                    cwd=str(root),
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                for _ in range(4)
            ]
            outputs = []
            for process in processes:
                out, err = process.communicate(timeout=20)
                if process.returncode != 0:
                    raise AssertionError(f"child failed: {err}")
                outputs.append(int(out.strip()))
            assert sorted(outputs) == [1, 2, 3, 4], outputs
            assert module.KillSwitchStore(path).is_active()

    cases = [
        ("missing_state", missing_is_active),
        ("activate_recover_restart", activate_recover_restart),
        ("corrupt_marker", corrupt_marker_is_active),
        ("activation_failure_from_valid_clear", activation_failure_from_valid_clear),
        ("marker_creation_failure_fallback", marker_creation_failure_fallback),
        ("recovery_replace_failure", recovery_replace_failure_keeps_active),
        ("recovery_generation_cas", recovery_generation_cas),
        ("concurrent_process_activation", concurrent_process_activation),
    ]
    for name, fn in cases:
        run_case(name, fn, result["checks"])

    # Candidate tests are evidence of coverage only; they are not executed or
    # trusted as the inspector's test oracle.
    static = source.read_text(encoding="utf-8")
    forbidden = ("order_send(", "order_check(", "MetaTrader5", "READ_BALANCE", "LIVE_EXECUTION")
    findings = [token for token in forbidden if token in static]
    result["checks"]["forbidden_surface"] = {
        "status": "PASS" if not findings else "FAIL",
        "findings": findings,
    }
    failed = [name for name, item in result["checks"].items() if item.get("status") != "PASS"]
    result["failed_checks"] = failed
    result["verdict"] = "PASS" if not failed else "BLOCK"
    pathlib.Path(args.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    return 0 if result["verdict"] == "PASS" else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--target-commit", required=True)
    parser.add_argument("--tree", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    return inspect(args)


if __name__ == "__main__":
    raise SystemExit(main())
