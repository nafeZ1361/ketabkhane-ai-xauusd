"""Structured logging with mandatory, non-configurable redaction."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

REDACTION_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    # ``key = value`` / ``key: value`` pairs; ``["']?`` after the key tolerates
    # JSON-quoted keys (``"login": ...``) which the previous pattern missed.
    (re.compile(r"(?i)\b(login|account|acct|account_number)\b[\"']?\s*[=:]\s*[\"']?[-\w]+"), r"\1=<redacted>"),
    (re.compile(r"(?i)\b(password|passwd|pwd|token|secret|api[_-]?key|apikey)\b[\"']?\s*[=:]\s*[\"']?[^\s}\"']+"),
     r"\1=<redacted>"),
    # Bare ``Bearer <token>`` (HTTP auth values carry no '=' or ':'). Runs before
    # the authorization rule so ``Authorization: Bearer xyz`` loses the token too.
    (re.compile(r"(?i)\bbearer\b\s+[\"']?[^\s}\"']+"), "Bearer=<redacted>"),
    (re.compile(r"(?i)\bauthorization\b[\"']?\s*[=:]?\s*[\"']?[^\s}\"']+"), "authorization=<redacted>"),
    (re.compile(r"(?i)\binvestor\s*password\b\s*[=:]?\s*[\"']?[^\s}\"']*"), "investor_password=<redacted>"),
    (re.compile(r"\b\d{9,}\b"), "<redacted-id>"),
)

SENSITIVE_ACCOUNT_FIELDS = frozenset(
    {"balance", "equity", "margin", "margin_free", "margin_level", "profit", "credit"}
)


def redact(text: str) -> str:
    """Return text with credentials and account identifiers masked."""
    for pattern, replacement in REDACTION_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


class RedactingJsonFormatter(logging.Formatter):
    def __init__(self, *, service: str = "guardian") -> None:
        super().__init__()
        self._service = service

    def format(self, record: logging.LogRecord) -> str:
        message = record.getMessage()
        if record.exc_info:
            message = f"{message} | {self.formatException(record.exc_info)}"
        message = redact(message)
        payload: dict[str, Any] = {
            "ts_utc": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "service": self._service,
            "message": message,
        }
        if record.__dict__.get("run_id"):
            payload["run_id"] = record.__dict__["run_id"]
        return json.dumps(payload, ensure_ascii=False, sort_keys=True)


def setup_logging(level: str = "INFO", *, stream: Any = None) -> logging.Logger:
    """Configure the guardian logger; redaction cannot be disabled."""
    logger = logging.getLogger("guardian")
    logger.setLevel(level.upper())
    logger.handlers.clear()
    logger.propagate = False
    handler = logging.StreamHandler(stream)
    handler.setFormatter(RedactingJsonFormatter())
    logger.addHandler(handler)
    return logger


def scrub_mapping(data: dict[str, Any]) -> dict[str, Any]:
    """Recursively drop sensitive account fields from mappings and sequences."""
    cleaned: dict[str, Any] = {}
    for key, value in data.items():
        if key.lower() in SENSITIVE_ACCOUNT_FIELDS:
            continue
        if isinstance(value, dict):
            cleaned[key] = scrub_mapping(value)
        elif isinstance(value, list):
            cleaned[key] = [
                scrub_mapping(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            cleaned[key] = value
    return cleaned
