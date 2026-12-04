"""Invoices resource: NFS-e, plus NF-e and NFC-e (homologação only for now) chosen by ``type``."""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, List, Literal, Optional, Union

from ..error import Result
from ..transport import DownloadedFile, Transport, seg
from ..types.invoice import (
    Invoice,
    InvoiceBatchItem,
    InvoiceBatchSummary,
    InvoiceCalculation,
    InvoiceCancelParams,
    InvoiceCreateParams,
    InvoiceCreateResult,
    InvoiceDownloadUrl,
    InvoiceEmailResult,
    InvoiceOverview,
    InvoiceReviewParams,
    InvoiceReviewResult,
    InvoiceStatus,
    InvoiceSubstituteParams,
)
from ..types.nfe import (
    Nfe,
    NfeAccepted,
    NfeCorrectParams,
    NfeCreateParams,
    NfeEvent,
    NfeInutilization,
    NfeInutilizeParams,
    NfeLastNumber,
    NfeNumberGap,
    NfeResubmitParams,
    NfeType,
    NfeValidation,
)
from ..types.receivables import InvoicePaymentFilter, InvoicePix, PaymentTermsParams


class Invoices:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def create(
        self,
        params: InvoiceCreateParams,
        *,
        idempotency_key: Optional[str] = None,
    ) -> Result[InvoiceCreateResult]:
        """Issue an invoice, or schedule one. Answers ``202``.

        ``data`` is an :class:`Invoice` (``queued``) for ``options.type`` ``IMMEDIATE`` (the default)
        and a :class:`~arquivix_notas.types.models.Schedule` (snake_case fields) for ``SCHEDULE`` and
        ``RECURRING``: the note only exists when the schedule runs. Follow it with
        ``arquivix.schedules.list_runs()``. Check ``"kind" in data`` (or ``"status" in data`` with
        ``"company_id" in data``) to tell them apart.
        """
        return await self._t.request(
            "POST", "/invoices", json=params, idempotency_key=idempotency_key
        )

    async def create_batch(self, invoices: List[InvoiceBatchItem]) -> Result[InvoiceBatchSummary]:
        """Issue 1 to 50 invoices in one call, for one company or several.

        Items are checked one by one: valid ones are saved together, invalid ones come back
        ``rejected`` and are not saved. Match ``results[i]["index"]`` to the item you sent, fix only
        the rejected ones and send them again. Send an ``idempotencyKey`` per item: the
        ``Idempotency-Key`` header is not used by this route.
        """
        return await self._t.request("POST", "/invoices/batches", json={"invoices": invoices})

    async def calculate(self, params: InvoiceCreateParams) -> Result[InvoiceCalculation]:
        """Estimate the taxes of an invoice without issuing, storing or charging anything.

        A fiscal gap is not an error: the result has ``status == "blocked"``.
        """
        return await self._t.request("POST", "/invoices/calculate", json=params)

    async def get(self, invoice_id: str) -> Result[Invoice]:
        return await self._t.request("GET", f"/invoices/{invoice_id}")

    async def list(
        self,
        *,
        companyId: Optional[str] = None,
        status: Optional[InvoiceStatus] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        externalId: Optional[str] = None,
        customerTaxId: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        type: Optional[Literal["nfse", "nfe", "nfce", "all"]] = None,
        origin: Optional[Literal["dashboard", "api", "integration", "schedule", "import"]] = None,
        payment: Optional[InvoicePaymentFilter] = None,
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page(
            "/invoices",
            self._list_query(
                companyId=companyId,
                status=status,
                from_=from_,
                to=to,
                externalId=externalId,
                customerTaxId=customerTaxId,
                limit=limit,
                cursor=cursor,
                type=type,
                origin=origin,
                payment=payment,
            ),
        )

    def iterate(
        self,
        *,
        companyId: Optional[str] = None,
        status: Optional[InvoiceStatus] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        externalId: Optional[str] = None,
        customerTaxId: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        type: Optional[Literal["nfse", "nfe", "nfce", "all"]] = None,
        origin: Optional[Literal["dashboard", "api", "integration", "schedule", "import"]] = None,
        payment: Optional[InvoicePaymentFilter] = None,
    ) -> AsyncIterator[Invoice]:
        """Yield every invoice across pages.

        Raises :class:`~arquivix_notas.ArquivixApiError` on a page failure.
        """
        return self._t.iterate(
            "/invoices",
            self._list_query(
                companyId=companyId,
                status=status,
                from_=from_,
                to=to,
                externalId=externalId,
                customerTaxId=customerTaxId,
                limit=limit,
                cursor=cursor,
                type=type,
                origin=origin,
                payment=payment,
            ),
        )

    async def events(
        self,
        invoice_id: str,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page(
            f"/invoices/{invoice_id}/events",
            {"limit": limit, "cursor": cursor},
        )

    async def pdf(
        self, invoice_id: str, *, layout: Optional[Literal["80mm", "a4"]] = None
    ) -> Result[DownloadedFile]:
        """``layout`` is the paper of the NFC-e cupom (``80mm`` default, or ``a4``)."""
        return await self._t.request_raw(
            "GET", f"/invoices/{invoice_id}/pdf", query={"layout": layout}
        )

    async def xml(self, invoice_id: str) -> Result[DownloadedFile]:
        return await self._t.request_raw("GET", f"/invoices/{invoice_id}/xml")

    async def download_url(
        self, invoice_id: str, format: Literal["pdf", "xml"] = "pdf"
    ) -> Result[InvoiceDownloadUrl]:
        return await self._t.request(
            "POST", f"/invoices/{invoice_id}/download-url", json={"format": format}
        )

    async def send_email(
        self,
        invoice_id: str,
        *,
        email: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Result[InvoiceEmailResult]:
        """Request the invoice e-mail. ``email`` sends to another address than the customer's."""
        return await self._t.request(
            "POST",
            f"/invoices/{invoice_id}/email",
            json={"email": email} if email else None,
            idempotency_key=idempotency_key,
        )

    async def substitute(
        self,
        invoice_id: str,
        params: InvoiceSubstituteParams,
        *,
        idempotency_key: Optional[str] = None,
    ) -> Result[Invoice]:
        """Replace an authorized invoice with a corrected one. Answers ``202`` with the new invoice.

        Only ``description`` (why), ``service.description``, ``purchaseOrder`` and ``notes`` can
        change. Error ``ERROR_INVOICE_NOT_SUBSTITUTABLE`` when the invoice cannot be replaced.
        """
        return await self._t.request(
            "POST",
            f"/invoices/{seg(invoice_id)}/substitute",
            json=params,
            idempotency_key=idempotency_key,
        )

    async def overview(
        self,
        *,
        period: Optional[Literal["7d", "30d"]] = None,
        source: Optional[Literal["arquivix", "all", "external"]] = None,
    ) -> Result[InvoiceOverview]:
        """Counts and daily activity for the key's environment (``7d`` by default).

        ``source="all"`` or ``"external"`` also brings the NFS-e imported from the national portal
        (short lines with ``source: "external"``).
        """
        return await self._t.request(
            "GET", "/invoices/overview", query={"period": period, "source": source}
        )

    async def review(self, params: InvoiceReviewParams) -> Result[InvoiceReviewResult]:
        """Resolve invoices in ``manual_review`` (up to 100): retry or discard. Answers ``202``."""
        return await self._t.request("POST", "/invoices/review", json=params)

    async def cancel(
        self, invoice_id: str, params: InvoiceCancelParams
    ) -> Result[Union[Invoice, Nfe]]:
        """Cancel an invoice.

        A queued invoice is cancelled at once (``status == "cancelled"``); an authorized one moves to
        ``cancelling`` while the cancellation is processed, and a processing one stays ``processing``
        with ``cancellationRequestedAt`` set. Call :meth:`get` later: ``cancelled`` when done, or back
        to ``authorized`` with ``lastErrorCode`` when the cancellation was rejected.
        """
        return await self._t.request("POST", f"/invoices/{invoice_id}/cancel", json=params)

    async def get_by_external_id(self, external_id: str) -> Result[Union[Invoice, Nfe]]:
        """The note (NFS-e, NF-e or NFC-e) you issued with this ``externalId``."""
        return await self._t.request("GET", f"/invoices/external/{seg(external_id)}")

    async def validate(
        self, params: NfeCreateParams, *, include_xml: Optional[bool] = None
    ) -> Result[NfeValidation]:
        """Dry-run of an NF-e or NFC-e: nothing is saved, charged or sent to the SEFAZ."""
        query = {"includeXml": None if include_xml is None else str(include_xml).lower()}
        return await self._t.request("POST", "/invoices/validate", json=params, query=query)

    async def resubmit(self, invoice_id: str, params: NfeResubmitParams) -> Result[NfeAccepted]:
        """Send a rejected NF-e or NFC-e again with corrected data."""
        return await self._t.request("PUT", f"/invoices/{seg(invoice_id)}", json=params)

    async def correct(self, invoice_id: str, params: NfeCorrectParams) -> Result[NfeEvent]:
        """Correction letter (CC-e) of an authorized NF-e. The NFC-e has none."""
        return await self._t.request(
            "POST", f"/invoices/{seg(invoice_id)}/corrections", json=params
        )

    async def pix(self, invoice_id: str) -> Result[InvoicePix]:
        """Static Pix of an authorized note (key of the company, no reconciliation).

        ``unavailable`` says why the note goes without a Pix when the amount is in doubt.
        """
        return await self._t.request("GET", f"/invoices/{seg(invoice_id)}/pix")

    async def set_payment_terms(
        self, invoice_id: str, params: PaymentTermsParams
    ) -> Result[Invoice]:
        """Due date and payment reminder of one NFS-e; ``None`` clears the date or follows the company.

        Errors: 409 ``ERROR_INVOICE_NOT_PAYABLE``, 422 ``ERROR_PAYMENT_DUE_DATE_INVALID``.
        """
        return await self._t.request(
            "PUT", f"/invoices/{seg(invoice_id)}/payment-terms", json=params
        )

    async def mark_paid(self, invoice_id: str) -> Result[Invoice]:
        """Marks the note paid by hand (``paidAt``); nothing is reconciled automatically."""
        return await self._t.request("POST", f"/invoices/{seg(invoice_id)}/paid")

    async def unmark_paid(self, invoice_id: str) -> Result[Invoice]:
        """Undoes :meth:`mark_paid` (``paidAt`` back to ``None``)."""
        return await self._t.request("DELETE", f"/invoices/{seg(invoice_id)}/paid")

    async def discard(self, invoice_id: str) -> Result[Nfe]:
        """Give up a rejected NF-e or NFC-e."""
        return await self._t.request("POST", f"/invoices/{seg(invoice_id)}/discard")

    async def sync(self, invoice_id: str) -> Result[Nfe]:
        """Ask the SEFAZ again for an NF-e or NFC-e without a final answer."""
        return await self._t.request("POST", f"/invoices/{seg(invoice_id)}/sync")

    async def event_xml(self, invoice_id: str, event_id: str) -> Result[DownloadedFile]:
        return await self._t.request_raw(
            "GET", f"/invoices/{seg(invoice_id)}/events/{seg(event_id)}/xml"
        )

    async def numbering(
        self, type: NfeType, *, company_id: Optional[str] = None
    ) -> Result[List[NfeLastNumber]]:
        """Last NF-e/NFC-e number used per company and series."""
        return await self._t.request(
            "GET", "/invoices/numbering", query={"type": type, "companyId": company_id}
        )

    async def number_gaps(
        self, type: NfeType, *, company_id: Optional[str] = None
    ) -> Result[List[NfeNumberGap]]:
        """Skipped NF-e/NFC-e numbers per company and series."""
        return await self._t.request(
            "GET", "/invoices/number-gaps", query={"type": type, "companyId": company_id}
        )

    async def create_inutilization(
        self,
        type: NfeType,
        params: NfeInutilizeParams,
        *,
        idempotency_key: Optional[str] = None,
    ) -> Result[NfeInutilization]:
        """Void a range of NF-e or NFC-e numbers."""
        return await self._t.request(
            "POST",
            "/invoices/inutilizations",
            json={**params, "type": type},
            idempotency_key=idempotency_key,
        )

    async def list_inutilizations(
        self,
        type: NfeType,
        *,
        company_id: Optional[str] = None,
        status: Optional[Literal["pending", "homologada", "rejected"]] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page(
            "/invoices/inutilizations",
            {
                "type": type,
                "companyId": company_id,
                "status": status,
                "limit": limit,
                "cursor": cursor,
            },
        )

    async def inutilization_xml(
        self, inutilization_id: str, type: NfeType
    ) -> Result[DownloadedFile]:
        return await self._t.request_raw(
            "GET", f"/invoices/inutilizations/{seg(inutilization_id)}/xml", query={"type": type}
        )

    @staticmethod
    def _list_query(
        *,
        companyId: Optional[str] = None,
        status: Optional[InvoiceStatus] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        externalId: Optional[str] = None,
        customerTaxId: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        type: Optional[Literal["nfse", "nfe", "nfce", "all"]] = None,
        origin: Optional[Literal["dashboard", "api", "integration", "schedule", "import"]] = None,
        payment: Optional[InvoicePaymentFilter] = None,
    ) -> Dict[str, Any]:
        return {
            "type": type,
            "origin": origin,
            "payment": payment,
            "companyId": companyId,
            "status": status,
            "from": from_,
            "to": to,
            "externalId": externalId,
            "customerTaxId": customerTaxId,
            "limit": limit,
            "cursor": cursor,
        }
