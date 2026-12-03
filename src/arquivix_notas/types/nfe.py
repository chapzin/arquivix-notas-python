"""NF-e (model 55) and NFC-e (model 65) wire types. Homologação (test) only for now."""

from __future__ import annotations

from typing import Literal, Union

from . import models

NfeType = Literal["nfe", "nfce"]

Nfe = models.Nfe
NfeAccepted = models.NfeAccepted
NfceOfflineAccepted = models.NfceOfflineAccepted
NfeEvent = models.NfeEvent
NfeInutilization = models.NfeInutilization
NfeLastNumber = models.NfeLastNumber
NfeNumberGap = models.NfeNumberGap
NfeValidation = models.NfeValidation
NfeResubmitParams = models.NfeRequest
NfeCancelParams = models.CancelNfe
NfeCorrectParams = models.CorrectNfe
NfeInutilizeParams = models.InutilizeNfe
NfeCreateParams = Union[models.NfeInvoiceRequest, models.NfceInvoiceRequest]
