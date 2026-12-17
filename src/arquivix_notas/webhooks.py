"""Webhook signature verification (HMAC-SHA256, timing-safe)."""

from __future__ import annotations

import hashlib
import hmac
import math
import re
import time
import warnings
from datetime import datetime
from typing import Optional, Union

_SIGNATURE_RE = re.compile(r"^sha256=([0-9a-f]{64})$")
_SIGNATURE_V1_RE = re.compile(r"^v1=([0-9a-f]{64})$")
_TIMESTAMP_RE = re.compile(r"^[0-9]{1,12}$")


class ArquivixWebhooks:
    """Static helpers for consuming Arquivix webhooks."""

    DEFAULT_TOLERANCE_SECONDS = 300

    @staticmethod
    def verify_signature_v1(
        raw_body: Union[str, bytes],
        timestamp_header: Optional[str],
        signature_header: Optional[str],
        secret: str,
        *,
        tolerance: int = DEFAULT_TOLERANCE_SECONDS,
        now: Union[float, datetime, None] = None,
    ) -> bool:
        """Verify ``X-Arquivix-Timestamp`` + ``X-Arquivix-Signature-V1: v1=<hex>``.

        The signature is the HMAC-SHA256 of ``<timestamp>.<raw body>``. A timestamp more
        than ``tolerance`` seconds away from ``now`` (Unix seconds or a ``datetime``;
        default the current time) is rejected, so a captured delivery cannot be
        replayed. Comparison is constant-time.
        """
        if not isinstance(secret, str) or not secret:
            return False
        if not isinstance(timestamp_header, str) or not isinstance(signature_header, str):
            return False
        timestamp = timestamp_header.strip()
        if _TIMESTAMP_RE.match(timestamp) is None:
            return False
        if now is None:
            now_seconds = time.time()
        elif isinstance(now, datetime):
            now_seconds = now.timestamp()
        else:
            now_seconds = float(now)
        if abs(math.floor(now_seconds) - int(timestamp)) > tolerance:
            return False
        match = _SIGNATURE_V1_RE.match(signature_header.strip())
        if match is None:
            return False
        body = raw_body.encode("utf-8") if isinstance(raw_body, str) else raw_body
        expected = hmac.new(
            secret.encode("utf-8"), timestamp.encode("ascii") + b"." + body, hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(match.group(1), expected)

    @staticmethod
    def verify_signature(
        raw_body: Union[str, bytes],
        signature_header: Optional[str],
        secret: str,
    ) -> bool:
        """Verify the previous ``X-Arquivix-Signature: sha256=<hex>`` header.

        .. deprecated:: 0.9.0
           Use :meth:`verify_signature_v1`. This header has no timestamp, so it does not
           stop replays, and the API sends it only until 2027-06-30.
        """
        warnings.warn(
            "ArquivixWebhooks.verify_signature is deprecated; use verify_signature_v1 "
            "(X-Arquivix-Signature is sent only until 2027-06-30)",
            DeprecationWarning,
            stacklevel=2,
        )
        if not isinstance(signature_header, str) or not isinstance(secret, str) or not secret:
            return False
        match = _SIGNATURE_RE.match(signature_header.strip())
        if match is None:
            return False
        body = raw_body.encode("utf-8") if isinstance(raw_body, str) else raw_body
        expected = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(match.group(1), expected)
