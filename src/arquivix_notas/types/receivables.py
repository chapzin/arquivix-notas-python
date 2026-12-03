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
    "InvoicePix",
    "NotificationPreferences",
    "NotificationPreferencesUpdateParams",
    "PaymentReminder",
    "PaymentReminderSetParams",
    "Pendency",
    "PixKey",
    "PixKeySetParams",
]
