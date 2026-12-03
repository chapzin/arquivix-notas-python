"""Pix and e-mail preference wire types (aliases of the generated models).

The Pix is static (the key of the company plus the net amount of the note): there is no automatic
reconciliation, the issuer marks the note paid by hand.
"""

from __future__ import annotations

from . import models

PixKey = models.PixKey
PixKeySetParams = models.SetPixKey
InvoicePix = models.InvoicePix
EmailPreferences = models.EmailPreferences
EmailPreferencesUpdateParams = models.UpdateEmailPreferences
ExplainedError = models.ExplainedError
Pendency = models.Pendency

__all__ = [
    "EmailPreferences",
    "EmailPreferencesUpdateParams",
    "ExplainedError",
    "InvoicePix",
    "Pendency",
    "PixKey",
    "PixKeySetParams",
]
