"""HMAC signature verification tests, including the shared known vector."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from arquivix_notas import WEBHOOK_EVENTS, ArquivixWebhooks

BODY = b'{"type":"nfse.invoice.authorized","data":{"id":"inv_1"}}'
SECRET = "whsec_test_123"
EXPECTED = "sha256=8f9bd040d8f717b19618ab3395ddfa4b8c176b8dc863195227b88dd85426bbbc"

legacy = pytest.mark.filterwarnings("ignore::DeprecationWarning")


@legacy
def test_known_vector() -> None:
    assert ArquivixWebhooks.verify_signature(BODY, EXPECTED, SECRET) is True


@legacy
def test_known_vector_str_body() -> None:
    assert ArquivixWebhooks.verify_signature(BODY.decode("utf-8"), EXPECTED, SECRET) is True


@legacy
def test_header_whitespace_tolerated() -> None:
    assert ArquivixWebhooks.verify_signature(BODY, f"  {EXPECTED} ", SECRET) is True


@legacy
def test_tampered_body() -> None:
    tampered = BODY.replace(b"inv_1", b"inv_2")
    assert ArquivixWebhooks.verify_signature(tampered, EXPECTED, SECRET) is False


@legacy
def test_wrong_secret() -> None:
    assert ArquivixWebhooks.verify_signature(BODY, EXPECTED, "whsec_wrong") is False


@legacy
def test_malformed_header() -> None:
    assert ArquivixWebhooks.verify_signature(BODY, "sha256=zz", SECRET) is False
    assert ArquivixWebhooks.verify_signature(BODY, "md5=abc", SECRET) is False
    assert ArquivixWebhooks.verify_signature(BODY, EXPECTED.upper(), SECRET) is False


@legacy
def test_missing_or_empty_inputs() -> None:
    assert ArquivixWebhooks.verify_signature(BODY, None, SECRET) is False
    assert ArquivixWebhooks.verify_signature(BODY, "", SECRET) is False
    assert ArquivixWebhooks.verify_signature(BODY, EXPECTED, "") is False
    assert ArquivixWebhooks.verify_signature(BODY, EXPECTED, None) is False  # type: ignore[arg-type]


def test_webhook_events_constant() -> None:
    assert len(WEBHOOK_EVENTS) == 51
    assert "nfse.invoice.authorized" in WEBHOOK_EVENTS
    assert "nfse.invoice.fiscal_discrepancy" in WEBHOOK_EVENTS
    assert "nfse.invoice.cancelled" in WEBHOOK_EVENTS
    assert "nfse.invoice.cancellation_rejected" in WEBHOOK_EVENTS
    assert "webhook.test" not in WEBHOOK_EVENTS


def test_verify_signature_is_deprecated() -> None:
    with pytest.deprecated_call():
        assert ArquivixWebhooks.verify_signature(BODY, EXPECTED, SECRET) is True


V1_SECRET = "whsec_test_123"
V1_TIMESTAMP = "1797528000"
V1_BODY = b'{"id":"evt_1","type":"nfse.invoice.authorized"}'
V1_SIGNATURE = "v1=426d10cefb4f5edfa3120727c67d6553affe160f8a5a86551f93e20c04b7f2a5"
V1_NOW = 1797528000


def verify_v1(
    body: bytes | str = V1_BODY,
    timestamp: str | None = V1_TIMESTAMP,
    signature: str | None = V1_SIGNATURE,
    secret: str = V1_SECRET,
    now: float | datetime = V1_NOW,
    tolerance: int = 300,
) -> bool:
    return ArquivixWebhooks.verify_signature_v1(
        body, timestamp, signature, secret, now=now, tolerance=tolerance
    )


def test_v1_known_vector() -> None:
    assert verify_v1() is True
    assert verify_v1(body=V1_BODY.decode("utf-8")) is True
    assert verify_v1(now=datetime.fromtimestamp(V1_NOW, tz=timezone.utc)) is True


def test_v1_tolerance_both_directions() -> None:
    assert verify_v1(now=V1_NOW + 300) is True
    assert verify_v1(now=V1_NOW - 300) is True
    assert verify_v1(now=V1_NOW + 360) is False
    assert verify_v1(now=V1_NOW - 360) is False
    assert verify_v1(now=V1_NOW + 360, tolerance=600) is True


def test_v1_tampered_body_or_wrong_secret() -> None:
    assert verify_v1(body=V1_BODY.replace(b"evt_1", b"evt_2")) is False
    assert verify_v1(secret="whsec_other") is False
    assert verify_v1(secret="") is False


def test_v1_missing_or_malformed_timestamp() -> None:
    assert verify_v1(timestamp=None) is False
    assert verify_v1(timestamp="") is False
    assert verify_v1(timestamp="abc") is False
    assert verify_v1(timestamp="1797528000.5") is False
    assert verify_v1(timestamp="1797528001") is False


def test_v1_missing_or_malformed_signature() -> None:
    assert verify_v1(signature=None) is False
    assert verify_v1(signature="") is False
    assert verify_v1(signature=V1_SIGNATURE[3:]) is False
    assert verify_v1(signature=V1_SIGNATURE.replace("v1=", "sha256=")) is False
    assert verify_v1(signature="v1=" + V1_SIGNATURE[3:].upper()) is False
    assert verify_v1(signature=V1_SIGNATURE[:-2]) is False
    assert verify_v1(signature="v1=zzzz") is False
