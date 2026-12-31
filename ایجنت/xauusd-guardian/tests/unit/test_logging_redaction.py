from __future__ import annotations

import io
import json
import logging

import pytest

from guardian.observability.logging_setup import redact, scrub_mapping, setup_logging


def test_credentials_are_redacted():
    text = "login=12345678 password=hunter2 token=abc123 api_key=zzz"
    cleaned = redact(text)
    assert "12345678" not in cleaned
    assert "hunter2" not in cleaned
    assert "abc123" not in cleaned
    assert "zzz" not in cleaned
    assert "<redacted>" in cleaned


def test_long_identifiers_are_masked():
    assert "1234567890" not in redact("account 1234567890 refused")


def test_prices_survive_redaction():
    text = "entry=2650.35 sl=2649.90 spread=10"
    assert redact(text) == text


def test_formatter_emits_json_with_utc_timestamp_and_redacts():
    stream = io.StringIO()
    logger = setup_logging("INFO", stream=stream)
    logger.info("order rejected for login=99887766")
    payload = json.loads(stream.getvalue().strip())
    assert payload["level"] == "INFO"
    assert payload["service"] == "guardian"
    assert payload["ts_utc"].endswith("+00:00")
    assert "99887766" not in payload["message"]


def test_setup_logging_has_no_redaction_disable_parameter():
    import inspect
    assert "redact_output" not in inspect.signature(setup_logging).parameters


def test_formatter_cannot_disable_redaction():
    from guardian.observability.logging_setup import RedactingJsonFormatter
    with pytest.raises(TypeError):
        RedactingJsonFormatter(redaction=False)


def test_scrub_mapping_drops_sensitive_account_fields_recursively():
    cleaned = scrub_mapping({
        "trade_mode": "DEMO",
        "nested": {"server": "AronMarkets-Demo", "balance": 1000.0},
        "items": [{"equity": 1000.0, "symbol": "XAUUSD."}],
    })
    assert cleaned == {
        "trade_mode": "DEMO",
        "nested": {"server": "AronMarkets-Demo"},
        "items": [{"symbol": "XAUUSD."}],
    }


def test_logger_does_not_propagate_to_root():
    logger = setup_logging("INFO", stream=io.StringIO())
    assert logger.propagate is False
    assert logging.getLogger("guardian") is logger


def test_scrub_mapping_recurses_through_nested_lists_tuples_margin_and_credentials():
    cleaned = scrub_mapping({
        "envelope": [
            [
                {
                    "BALANCE": 1000.0,
                    "margin_used": 250.0,
                    "symbol": "XAUUSD.",
                    "note": "login=99887766",
                }
            ],
            (
                {
                    "equity": 900.0,
                    "margin_initial": 100.0,
                    "session_token": "top-secret",
                    "direction": "BUY",
                },
            ),
        ],
        "trade_mode": "DEMO",
    })
    assert cleaned == {
        "envelope": [
            [
                {
                    "symbol": "XAUUSD.",
                    "note": "login=<redacted>",
                }
            ],
            (
                {
                    "direction": "BUY",
                },
            ),
        ],
        "trade_mode": "DEMO",
    }


def test_scrub_mapping_does_not_fail_on_non_string_mapping_keys():
    cleaned = scrub_mapping({
        1: {"balance": 1000.0, "safe": "kept"},
    })
    assert cleaned == {1: {"safe": "kept"}}


def test_formatter_redacts_structured_run_id():
    stream = io.StringIO()
    logger = setup_logging("INFO", stream=stream)
    logger.info("run started", extra={"run_id": "login=99887766 token=hidden"})
    payload = json.loads(stream.getvalue().strip())
    assert "99887766" not in payload["run_id"]
    assert "hidden" not in payload["run_id"]
    assert "login=<redacted>" in payload["run_id"]
    assert "token=<redacted>" in payload["run_id"]


@pytest.mark.parametrize(
    ("raw", "leaked"),
    [
        ('{"password": "my secret"}', "my secret"),
        ('password="my secret phrase"', "my secret phrase"),
        ("account 12345678 refused", "12345678"),
        ("acct 7654321 disconnected", "7654321"),
        ('{"login": "12345678"}', "12345678"),
        ("Authorization: Bearer abc.def.ghi", "abc.def.ghi"),
    ],
)
def test_redact_masks_quoted_multitoken_credentials_and_short_account_ids(raw, leaked):
    cleaned = redact(raw)
    assert leaked not in cleaned


@pytest.mark.parametrize(
    ("raw", "leaked"),
    [
        ("password=correct horse battery staple", "horse battery staple"),
        ("PassWord: Mixed Case Phrase", "Mixed Case Phrase"),
        ("PASSWORD   =   spaced out value", "spaced out value"),
        ("password: 'single quoted token'", "single quoted token"),
        ("investor password=alpha beta gamma", "alpha beta gamma"),
        ("INVESTOR PASSWORD: shouty hidden value", "shouty hidden value"),
        ("investor password is a multi word phrase", "multi word phrase"),
        ("login rejected for 99887766", "99887766"),
    ],
)
def test_redact_masks_unquoted_multitoken_and_case_variant_credentials(raw, leaked):
    cleaned = redact(raw)
    assert leaked not in cleaned


def test_logger_redacts_serialized_exception_data():
    stream = io.StringIO()
    logger = setup_logging("INFO", stream=stream)
    try:
        raise RuntimeError("connect failed password=multi word secret login=99887766")
    except RuntimeError:
        logger.exception("strategy run failed")

    payload = json.loads(stream.getvalue().strip())
    assert "multi word secret" not in payload["message"]
    assert "99887766" not in payload["message"]
    assert "Traceback" in payload["message"]


def test_scrub_mapping_drops_investor_password_field_and_redacts_embedded_text():
    cleaned = scrub_mapping({
        "INVESTOR_PASSWORD": "alpha beta",
        "Password": "hunter2",
        "nested": {"note": "investor password=alpha beta", "symbol": "XAUUSD."},
    })
    assert cleaned == {"nested": {"note": "investor_password=<redacted>", "symbol": "XAUUSD."}}
