"""Persistent fail-safe kill-switch state for the Phase 5 firewall.

The kill switch is a safety state boundary, not an execution authorization API.
Any state ambiguity is interpreted as ACTIVE.
"""

from __future__ import annotations

import json
import os
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


_VERSION = 1
_ACTIVE = "ACTIVE"
_CLEAR = "CLEAR"
_STATES = frozenset({_ACTIVE, _CLEAR})
_FIELDS = ("version", "state", "generation", "updated_at_utc")


class KillSwitchError(RuntimeError):
    """Raised when a requested state transition cannot be persisted safely."""


@dataclass(frozen=True, slots=True)
class KillSwitchState:
    version: int
    state: str
    generation: int
    updated_at_utc: str

    @property
    def active(self) -> bool:
        return self.state == _ACTIVE


def _now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _canonical_bytes(state: KillSwitchState) -> bytes:
    value = {
        "version": state.version,
        "state": state.state,
        "generation": state.generation,
        "updated_at_utc": state.updated_at_utc,
    }
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def _invalid() -> KillSwitchState:
    return KillSwitchState(_VERSION, _ACTIVE, 0, "INVALID")


def _parse(raw: bytes) -> KillSwitchState:
    try:
        value = json.loads(raw.decode("utf-8"))
        if type(value) is not dict or set(value) != set(_FIELDS):
            return _invalid()
        version = value["version"]
        state = value["state"]
        generation = value["generation"]
        updated = value["updated_at_utc"]
        if type(version) is not int or version != _VERSION:
            return _invalid()
        if type(state) is not str or state not in _STATES:
            return _invalid()
        if type(generation) is not int or generation < 1:
            return _invalid()
        if type(updated) is not str or not updated.endswith("Z"):
            return _invalid()
        candidate = KillSwitchState(version, state, generation, updated)
        if _canonical_bytes(candidate) != raw:
            return _invalid()
        return candidate
    except Exception:
        return _invalid()


def _safe_read(path: Path) -> KillSwitchState:
    try:
        return _parse(path.read_bytes())
    except Exception:
        return _invalid()


def _fsync_parent(path: Path) -> None:
    """Persist directory-entry changes where directory fsync is supported."""
    if os.name == "nt":
        # The standard Windows API exposed by Python does not provide a portable
        # directory-fsync operation. File contents are still flushed with fsync.
        return
    descriptor = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


@contextmanager
def _transition_lock(path: Path) -> Iterator[None]:
    """Serialize state transitions across processes without third-party packages."""
    lock_path = path.with_name(f".{path.name}.lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


class KillSwitchStore:
    """Persistent kill switch with fail-safe activation and CAS recovery."""

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self.path = Path(path)
        if not self.path.name or self.path.name in {".", ".."}:
            raise ValueError("invalid kill-switch path")
        self._marker_path = self.path.with_name(f".{self.path.name}.active")
        self._latched_active = False

    def read(self) -> KillSwitchState:
        if self._latched_active:
            return _invalid()
        try:
            marker = self._marker_path.read_bytes()
        except FileNotFoundError:
            # A standalone canonical ACTIVE record is safe to honor because it
            # can only deny. A standalone CLEAR record is ambiguous and must
            # never be trusted after sidecar loss, including after restart.
            canonical = _safe_read(self.path)
            return canonical if canonical.active else _invalid()
        except Exception:
            return _invalid()
        marker_state = _parse(marker)
        if marker_state.active:
            # ACTIVE marker always denies, including malformed marker bytes
            # represented by the synthetic ACTIVE invalid state.
            return marker_state

        # A durable CLEAR marker is accepted only when the canonical record is
        # byte-semantically identical. A missing, corrupt, stale, or mismatched
        # canonical record turns the combined state back to ACTIVE.
        if marker_state.state == _CLEAR:
            canonical = _safe_read(self.path)
            if canonical == marker_state:
                return marker_state
        return _invalid()

    def is_active(self) -> bool:
        return self.read().active

    def _persist(self, path: Path, state: KillSwitchState) -> None:
        parent = path.parent
        try:
            parent.mkdir(parents=True, exist_ok=True)
            fd, temp_name = tempfile.mkstemp(
                prefix=f".{path.name}.", suffix=".tmp", dir=str(parent)
            )
            try:
                data = _canonical_bytes(state)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(data)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temp_name, path)
                _fsync_parent(path)
                if _safe_read(path) != state:
                    raise KillSwitchError("kill-switch persistence verification failed")
            finally:
                try:
                    os.unlink(temp_name)
                except FileNotFoundError:
                    pass
        except KillSwitchError:
            raise
        except Exception as exc:
            raise KillSwitchError("kill-switch persistence failed") from exc

    def _create_active_marker(self, state: KillSwitchState) -> None:
        """Create the deny marker before changing the canonical state record."""
        try:
            self._marker_path.parent.mkdir(parents=True, exist_ok=True)
            descriptor = os.open(
                self._marker_path,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                0o600,
            )
            try:
                with os.fdopen(descriptor, "wb") as handle:
                    handle.write(_canonical_bytes(state))
                    handle.flush()
                    os.fsync(handle.fileno())
                _fsync_parent(self._marker_path)
            except Exception:
                # The marker may already exist, possibly partially written. Its
                # mere presence is fail-closed for every subsequent reader.
                raise
        except FileExistsError:
            # A pre-existing marker may be a valid CLEAR decision. Invalidate it
            # durably before attempting atomic replacement, so a failed replace
            # cannot leave the old CLEAR marker paired with the old CLEAR record.
            # Readers treat an empty/malformed marker as ACTIVE during this window.
            try:
                with self._marker_path.open("wb") as handle:
                    handle.flush()
                    os.fsync(handle.fileno())
                _fsync_parent(self._marker_path)
            except Exception as exc:
                self._latched_active = True
                raise KillSwitchError(
                    "cannot invalidate prior marker before ACTIVE transition"
                ) from exc
            self._persist(self._marker_path, state)
        except Exception as exc:
            self._latched_active = True
            raise KillSwitchError("cannot establish durable ACTIVE marker") from exc

    def _persist_active_fallback(self, state: KillSwitchState) -> None:
        """Best-effort direct ACTIVE write if the sidecar cannot be established.

        A direct write is intentionally non-atomic: interruption can leave a
        malformed record, which readers interpret as ACTIVE. This fallback is
        only used after sidecar creation fails; total storage failure remains
        an operational stop condition.
        """
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("wb") as handle:
                handle.write(_canonical_bytes(state))
                handle.flush()
                os.fsync(handle.fileno())
            _fsync_parent(self.path)
            if _safe_read(self.path) != state:
                raise KillSwitchError("direct ACTIVE fallback verification failed")
        except KillSwitchError:
            raise
        except Exception as exc:
            raise KillSwitchError("direct ACTIVE fallback persistence failed") from exc

    def _ensure_active_marker(self, state: KillSwitchState) -> None:
        try:
            self._marker_path.read_bytes()
        except FileNotFoundError:
            self._create_active_marker(state)
        except Exception as exc:
            self._latched_active = True
            raise KillSwitchError("cannot verify ACTIVE marker") from exc
        else:
            marker_state = _safe_read(self._marker_path)
            if not marker_state.active or marker_state != state:
                self._latched_active = True
                raise KillSwitchError("existing ACTIVE marker is invalid or stale")

            # A marker may legitimately be ahead of the canonical record after
            # an interrupted activation, or behind a CLEAR record after an
            # interrupted recovery. It must never authorize clearing a newer
            # canonical ACTIVE generation.
            canonical = _safe_read(self.path)
            if canonical.active and canonical.generation > marker_state.generation:
                self._latched_active = True
                raise KillSwitchError("canonical ACTIVE generation is newer than marker")
            if (
                canonical.state == _CLEAR
                and canonical.generation > marker_state.generation + 1
            ):
                self._latched_active = True
                raise KillSwitchError("canonical CLEAR generation is inconsistent with marker")

    def activate(self) -> KillSwitchState:
        with _transition_lock(self.path):
            current = self.read()
            generation = max(0, current.generation) + 1
            candidate = KillSwitchState(_VERSION, _ACTIVE, generation, _now_utc())
            try:
                self._create_active_marker(candidate)
            except KillSwitchError:
                # The sidecar could not be established. Attempt a direct write
                # of canonical ACTIVE so a separate reader does not continue
                # observing a previously valid CLEAR record.
                try:
                    self._persist_active_fallback(candidate)
                except KillSwitchError as fallback_error:
                    self._latched_active = True
                    raise KillSwitchError(
                        "sidecar and direct ACTIVE fallback both failed; stop required"
                    ) from fallback_error
                self._latched_active = False
                return candidate

            # If this write fails after a valid CLEAR existed, the marker still
            # forces every reader to ACTIVE rather than exposing the old CLEAR.
            self._persist(self.path, candidate)
            return candidate

    def recover(self, *, expected_generation: int) -> KillSwitchState:
        with _transition_lock(self.path):
            current = self.read()
            if current.active is False:
                return current
            if type(expected_generation) is not int:
                raise KillSwitchError("invalid recovery generation")
            if current.generation != expected_generation:
                raise KillSwitchError("stale recovery generation")

            if current.generation == 0:
                # Preserve the explicit generation-zero recovery contract for a
                # missing/corrupt main record, but never clear an ambiguous
                # pre-existing marker. First establish a valid ACTIVE marker;
                # a crash from this point onward therefore remains fail-closed.
                try:
                    self._marker_path.read_bytes()
                except FileNotFoundError:
                    marker_state = KillSwitchState(_VERSION, _ACTIVE, 1, _now_utc())
                    self._create_active_marker(marker_state)
                    current = marker_state
                except Exception as exc:
                    self._latched_active = True
                    raise KillSwitchError("cannot inspect invalid ACTIVE marker") from exc
                else:
                    self._latched_active = True
                    raise KillSwitchError("invalid ACTIVE marker; manual review required")

            self._ensure_active_marker(current)
            candidate = KillSwitchState(
                _VERSION, _CLEAR, expected_generation + 1, _now_utc()
            )
            # Persist canonical CLEAR first, then commit a matching CLEAR
            # marker. The marker is retained permanently as the durable
            # decision record; no unlink window can expose stale CLEAR state.
            self._persist(self.path, candidate)
            self._persist(self._marker_path, candidate)
            self._latched_active = False
            return candidate
