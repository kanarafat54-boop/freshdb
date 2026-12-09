"""Experimental append-only FreshDB storage prototype.

This is an executable research prototype, not a production database.
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import threading
from pathlib import Path
from typing import Any

_MAGIC = b"FRESHDB1"
_LENGTH = struct.Struct(">I")
_CHECKSUM_SIZE = hashlib.sha256().digest_size
_MAX_RECORD_BYTES = 16 * 1024 * 1024


class FreshDBError(Exception):
    """Base exception for the FreshDB prototype."""


class CorruptionError(FreshDBError):
    """Raised when committed database bytes fail integrity checks."""


class ClosedError(FreshDBError):
    """Raised when an operation is attempted after close()."""


class FreshDBStore:
    """Small single-process key/value store backed by a checksummed append log.

    Values must be JSON-serializable. Every acknowledged mutation is flushed
    and fsync'd before the in-memory view is changed. A partial final frame is
    treated as an interrupted append and truncated during recovery. A complete
    frame with an invalid checksum is treated as corruption and is never
    silently discarded.
    """

    def __init__(self, path: str | os.PathLike[str]):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._data: dict[str, Any] = {}
        self._sequence = 0
        self._closed = False

        if not self.path.exists():
            with self.path.open("xb") as handle:
                handle.write(_MAGIC)
                handle.flush()
                os.fsync(handle.fileno())

        self._handle = self.path.open("r+b")
        self._recover()

    def _ensure_open(self) -> None:
        if self._closed:
            raise ClosedError("FreshDB store is closed")

    @staticmethod
    def _encode_record(record: dict[str, Any]) -> bytes:
        payload = json.dumps(
            record, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
        if len(payload) > _MAX_RECORD_BYTES:
            raise ValueError("record exceeds the 16 MiB prototype limit")
        return _LENGTH.pack(len(payload)) + payload + hashlib.sha256(payload).digest()

    def _recover(self) -> None:
        self._handle.seek(0)
        if self._handle.read(len(_MAGIC)) != _MAGIC:
            raise CorruptionError("invalid FreshDB file header")

        valid_end = len(_MAGIC)
        while True:
            frame_start = self._handle.tell()
            length_bytes = self._handle.read(_LENGTH.size)
            if not length_bytes:
                break
            if len(length_bytes) != _LENGTH.size:
                self._truncate_torn_tail(valid_end)
                break

            (length,) = _LENGTH.unpack(length_bytes)
            if length == 0 or length > _MAX_RECORD_BYTES:
                raise CorruptionError(f"invalid record length at byte {frame_start}")

            payload = self._handle.read(length)
            checksum = self._handle.read(_CHECKSUM_SIZE)
            if len(payload) != length or len(checksum) != _CHECKSUM_SIZE:
                self._truncate_torn_tail(valid_end)
                break
            if hashlib.sha256(payload).digest() != checksum:
                raise CorruptionError(f"checksum mismatch at byte {frame_start}")

            try:
                record = json.loads(payload.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise CorruptionError(f"invalid record payload at byte {frame_start}") from exc

            self._apply_recovered_record(record, frame_start)
            valid_end = self._handle.tell()

        self._handle.seek(0, os.SEEK_END)

    def _truncate_torn_tail(self, valid_end: int) -> None:
        self._handle.seek(valid_end)
        self._handle.truncate()
        self._handle.flush()
        os.fsync(self._handle.fileno())

    def _apply_recovered_record(self, record: Any, offset: int) -> None:
        if not isinstance(record, dict):
            raise CorruptionError(f"record is not an object at byte {offset}")
        sequence = record.get("sequence")
        operation = record.get("operation")
        key = record.get("key")
        if sequence != self._sequence + 1:
            raise CorruptionError(f"non-contiguous sequence at byte {offset}")
        if operation not in ("put", "delete") or not isinstance(key, str) or not key:
            raise CorruptionError(f"invalid operation or key at byte {offset}")
        if operation == "put":
            if "value" not in record:
                raise CorruptionError(f"put record has no value at byte {offset}")
            self._data[key] = record["value"]
        else:
            if "value" in record:
                raise CorruptionError(f"delete record contains a value at byte {offset}")
            self._data.pop(key, None)
        self._sequence = sequence

    def _append(self, operation: str, key: str, value: Any = None) -> None:
        record: dict[str, Any] = {
            "sequence": self._sequence + 1,
            "operation": operation,
            "key": key,
        }
        if operation == "put":
            record["value"] = value
        frame = self._encode_record(record)
        self._handle.seek(0, os.SEEK_END)
        self._handle.write(frame)
        self._handle.flush()
        os.fsync(self._handle.fileno())

        # Publish the mutation only after its frame has been durably handed to
        # the operating system according to the platform's fsync contract.
        self._sequence += 1
        if operation == "put":
            self._data[key] = value
        else:
            self._data.pop(key, None)

    def put(self, key: str, value: Any) -> None:
        with self._lock:
            self._ensure_open()
            if not isinstance(key, str) or not key:
                raise ValueError("key must be a non-empty string")
            json.dumps(value, allow_nan=False)
            self._append("put", key, value)

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            self._ensure_open()
            return self._data.get(key, default)

    def delete(self, key: str) -> bool:
        with self._lock:
            self._ensure_open()
            if not isinstance(key, str) or not key:
                raise ValueError("key must be a non-empty string")
            if key not in self._data:
                return False
            self._append("delete", key)
            return True

    def items(self) -> list[tuple[str, Any]]:
        with self._lock:
            self._ensure_open()
            return sorted(self._data.items())

    @property
    def sequence(self) -> int:
        with self._lock:
            self._ensure_open()
            return self._sequence

    def close(self) -> None:
        with self._lock:
            if not self._closed:
                self._handle.flush()
                os.fsync(self._handle.fileno())
                self._handle.close()
                self._closed = True

    def __enter__(self) -> "FreshDBStore":
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()
