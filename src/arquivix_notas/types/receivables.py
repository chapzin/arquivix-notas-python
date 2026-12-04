"""Pix and e-mail preference wire types (aliases of the generated models).

The Pix is static (the key of the company plus the net amount of the note): there is no automatic
reconciliation, the issuer marks the note paid by hand.
"""

from __future__ import annotations

from typing import Literal

from . import models

PixKey = models.PixKey
PixKeySetParams = models.SetPixKey
InvoicePix = models.InvoicePix
InvoicePixUnavailable = models.InvoicePixUnavailable
"""Why a note goes without a Pix (the amount the customer pays is in doubt)."""
PaymentTermsParams = models.SetPaymentTerms
"""Body of ``PUT /invoices/{id}/payment-terms``: both keys required, ``None`` clears or follows the company."""
InvoicePaymentFilter = Literal["receivable", "viewed", "paid"]
"""``payment`` filter of the invoice list (NFS-e only)."""
EmailPreferences = models.EmailPreferences
EmailPreferencesUpdateParams = models.UpdateEmailPreferences
ExplainedError = models.ExplainedError
Pendency = models.Pendency
PaymentReminder = models.PaymentReminder
"""Payment reminder of a company: off by default; at most 2 e-mails with the Pix of the note."""
PaymentReminderSetParams = models.SetPaymentReminder
Device = models.Device
"""A phone registered for push notices; the token is never shown back."""
DeviceRegisterParams = models.RegisterDevice
NotificationPreferences = models.NotificationPreferences
NotificationPreferencesUpdateParams = models.UpdateNotificationPreferences
ExternalInvoice = models.ExternalInvoice
"""NFS-e imported read only from the national portal (issued elsewhere or received as taker)."""

__all__ = [
    "Device",
    "DeviceRegisterParams",
    "EmailPreferences",
    "EmailPreferencesUpdateParams",
    "ExplainedError",
    "ExternalInvoice",
    "InvoicePaymentFilter",
    "InvoicePix",
    "InvoicePixUnavailable",
    "NotificationPreferences",
    "NotificationPreferencesUpdateParams",
    "PaymentReminder",
    "PaymentReminderSetParams",
    "PaymentTermsParams",
    "Pendency",
    "PixKey",
    "PixKeySetParams",
]
