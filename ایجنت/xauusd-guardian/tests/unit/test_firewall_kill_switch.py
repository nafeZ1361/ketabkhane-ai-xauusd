"""F5 persistent fail-safe kill-switch tests."""

from __future__ import annotations

import json
import multiprocessing
from pathlib import Path

import pytest

from guardian.firewall.kill_switch import KillSwitchError, KillSwitchStore


def _activate_in_process(path: str, start, results) -> None:
    start.wait()
    state = KillSwitchStore(path).activate()
    results.put(state.generation)


def test_missing_state_fails_closed(tmp_path: Path):
    store = KillSwitchStore(tmp_path / "kill-switch.json")
    assert store.is_active() is True
    assert store.read().state == "ACTIVE"


def test_activation_persists_across_new_store(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    first = KillSwitchStore(path)
    state = first.activate()
    second = KillSwitchStore(path)
    assert state.active is True
    assert second.read() == state
    assert second.is_active() is True


def test_recovery_is_explicit_and_survives_restart(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    cleared = store.recover(expected_generation=active.generation)
    assert cleared.active is False
    assert KillSwitchStore(path).is_active() is False


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"{}\n",
        b'{"version":2,"state":"CLEAR","generation":1,"updated_at_utc":"2026-01-01T00:00:00Z"}\n',
        b'{"version":1,"state":"BOGUS","generation":1,"updated_at_utc":"2026-01-01T00:00:00Z"}\n',
        b'{"version":1,"state":"CLEAR","generation":0,"updated_at_utc":"2026-01-01T00:00:00Z"}\n',
        b'{"version":1,"state":"CLEAR","generation":1,"updated_at_utc":"2026-01-01T00:00:00Z","extra":1}\n',
    ],
)
def test_corrupt_or_ambiguous_state_fails_closed(tmp_path: Path, raw: bytes):
    path = tmp_path / "kill-switch.json"
    path.write_bytes(raw)
    assert KillSwitchStore(path).is_active() is True


def test_recovery_requires_current_generation(tmp_path: Path):
    store = KillSwitchStore(tmp_path / "kill-switch.json")
    active = store.activate()
    with pytest.raises(KillSwitchError, match="stale recovery generation"):
        store.recover(expected_generation=active.generation - 1)
    assert store.is_active() is True


def test_recovery_never_auto_clears(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    assert KillSwitchStore(path).read().generation == active.generation
    assert KillSwitchStore(path).is_active() is True


def test_persistence_failure_from_missing_state_fails_closed(tmp_path: Path, monkeypatch):
    store = KillSwitchStore(tmp_path / "kill-switch.json")

    def fail_replace(*args, **kwargs):
        raise OSError("simulated replace failure")

    monkeypatch.setattr("guardian.firewall.kill_switch.os.replace", fail_replace)
    with pytest.raises(KillSwitchError):
        store.activate()
    assert store.is_active() is True
    assert KillSwitchStore(store.path).is_active() is True


def test_activation_failure_from_valid_clear_never_exposes_old_clear(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    cleared = store.recover(expected_generation=active.generation)
    assert cleared.active is False
    assert KillSwitchStore(path).is_active() is False

    original_replace = __import__("os").replace

    def fail_replace(source, destination, *args, **kwargs):
        if Path(destination) == path:
            raise OSError("simulated canonical replace failure after a valid CLEAR")
        return original_replace(source, destination, *args, **kwargs)

    monkeypatch.setattr("guardian.firewall.kill_switch.os.replace", fail_replace)
    with pytest.raises(KillSwitchError):
        store.activate()

    assert store.is_active() is True
    assert KillSwitchStore(path).is_active() is True


def test_corrupt_active_marker_fails_closed_even_if_main_record_is_clear(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    store.recover(expected_generation=active.generation)
    marker = path.with_name(f".{path.name}.active")
    marker.write_bytes(b"corrupt")
    assert KillSwitchStore(path).is_active() is True


def test_recovery_keeps_marker_when_clear_persistence_fails(tmp_path: Path, monkeypatch):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()

    def fail_replace(*args, **kwargs):
        raise OSError("simulated recovery replace failure")

    monkeypatch.setattr("guardian.firewall.kill_switch.os.replace", fail_replace)
    with pytest.raises(KillSwitchError):
        store.recover(expected_generation=active.generation)

    assert store.is_active() is True
    assert KillSwitchStore(path).is_active() is True


def test_concurrent_process_activations_are_serialized(tmp_path: Path):
    path = str(tmp_path / "kill-switch.json")
    context = multiprocessing.get_context("spawn")
    start = context.Event()
    results = context.Queue()
    workers = [
        context.Process(target=_activate_in_process, args=(path, start, results))
        for _ in range(4)
    ]
    for worker in workers:
        worker.start()
    start.set()
    generations = sorted(results.get(timeout=15) for _ in workers)
    for worker in workers:
        worker.join(timeout=15)
        assert worker.exitcode == 0
    assert generations == [1, 2, 3, 4]
    assert KillSwitchStore(path).is_active() is True


def test_canonical_record_is_rejected_if_rewritten_noncanonically(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    store.activate()
    value = json.loads(path.read_text())
    path.write_text(json.dumps(value, indent=2) + "\n")
    assert store.is_active() is True


def test_sidecar_creation_failure_uses_direct_active_fallback_from_clear(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    cleared = store.recover(expected_generation=active.generation)
    assert cleared.active is False

    marker_path = path.with_name(f".{path.name}.active")
    # Simulate a legacy CLEAR record with no sidecar yet.
    marker_path.unlink()
    real_open = __import__("os").open

    def fail_marker_open(file, flags, *args, **kwargs):
        if Path(file) == marker_path:
            raise OSError("simulated sidecar creation failure")
        return real_open(file, flags, *args, **kwargs)

    monkeypatch.setattr("guardian.firewall.kill_switch.os.open", fail_marker_open)
    activated = store.activate()

    assert activated.active is True
    assert KillSwitchStore(path).is_active() is True
    assert KillSwitchStore(path).read().generation == activated.generation


def test_recovery_rejects_marker_older_than_canonical_active_generation(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()

    canonical = json.loads(path.read_text(encoding="utf-8"))
    canonical["generation"] = active.generation + 1
    path.write_bytes(
        (json.dumps(canonical, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    )

    with pytest.raises(KillSwitchError, match="canonical ACTIVE generation is newer"):
        store.recover(expected_generation=active.generation)
    assert store.is_active() is True
    assert KillSwitchStore(path).is_active() is True


def test_recovery_retains_matching_clear_marker(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    cleared = store.recover(expected_generation=active.generation)
    marker = path.with_name(f".{path.name}.active")

    assert marker.exists()
    assert json.loads(marker.read_text(encoding="utf-8"))["state"] == "CLEAR"
    assert KillSwitchStore(path).read() == cleared
    assert not KillSwitchStore(path).is_active()


def test_clear_marker_mismatch_with_canonical_record_fails_closed(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    store.recover(expected_generation=active.generation)

    canonical = json.loads(path.read_text(encoding="utf-8"))
    canonical["generation"] += 1
    path.write_bytes(
        (json.dumps(canonical, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    )
    assert KillSwitchStore(path).is_active()


def test_recovery_marker_commit_failure_keeps_effective_state_active(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    marker_path = path.with_name(f".{path.name}.active")
    original_replace = __import__("os").replace

    def fail_marker_replace(source, destination, *args, **kwargs):
        if Path(destination) == marker_path:
            raise OSError("simulated CLEAR marker commit failure")
        return original_replace(source, destination, *args, **kwargs)

    monkeypatch.setattr("guardian.firewall.kill_switch.os.replace", fail_marker_replace)
    with pytest.raises(KillSwitchError):
        store.recover(expected_generation=active.generation)

    assert store.is_active()
    assert KillSwitchStore(path).is_active()


def test_total_activation_storage_failure_latches_current_store_active(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    store.recover(expected_generation=active.generation)

    marker_path = path.with_name(f".{path.name}.active")
    marker_path.unlink()

    def fail_marker_open(file, flags, *args, **kwargs):
        if Path(file) == marker_path:
            raise OSError("simulated marker storage failure")
        return real_open(file, flags, *args, **kwargs)

    real_open = __import__("os").open
    monkeypatch.setattr("guardian.firewall.kill_switch.os.open", fail_marker_open)
    monkeypatch.setattr(
        store,
        "_persist_active_fallback",
        lambda state: (_ for _ in ()).throw(KillSwitchError("simulated fallback failure")),
    )

    with pytest.raises(KillSwitchError, match="both failed"):
        store.activate()
    assert store.is_active()



def test_missing_marker_after_clear_fails_closed_in_fresh_store(tmp_path: Path):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    cleared = store.recover(expected_generation=active.generation)
    assert cleared.active is False

    marker = path.with_name(f".{path.name}.active")
    assert marker.exists()
    marker.unlink()

    # A fresh process/store must not infer CLEAR from the canonical file alone.
    fresh = KillSwitchStore(path)
    assert fresh.read().active is True
    assert fresh.is_active() is True


def test_failed_marker_replace_and_fallback_cannot_retain_clear_for_fresh_store(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "kill-switch.json"
    store = KillSwitchStore(path)
    active = store.activate()
    cleared = store.recover(expected_generation=active.generation)
    assert cleared.active is False

    marker_path = path.with_name(f".{path.name}.active")
    assert KillSwitchStore(path).read() == cleared
    original_replace = __import__("os").replace

    def fail_marker_replace(source, destination, *args, **kwargs):
        if Path(destination) == marker_path:
            raise OSError("simulated ACTIVE marker replacement failure")
        return original_replace(source, destination, *args, **kwargs)

    monkeypatch.setattr("guardian.firewall.kill_switch.os.replace", fail_marker_replace)
    monkeypatch.setattr(
        store,
        "_persist_active_fallback",
        lambda state: (_ for _ in ()).throw(KillSwitchError("simulated fallback failure")),
    )

    with pytest.raises(KillSwitchError, match="both failed"):
        store.activate()

    # The old CLEAR marker must have been durably invalidated before replacement.
    assert marker_path.exists()
    assert marker_path.read_bytes() == b""
    assert store.is_active() is True
    fresh = KillSwitchStore(path)
    assert fresh.read().active is True
    assert fresh.is_active() is True
