"""Companies resource — create, get, update, remove, list, iterate."""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Literal, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.company import (
    Company,
    CompanyCreateParams,
    CompanyUpdateParams,
    NfeSettings,
    NfeSettingsUpdateParams,
    RevenueSummary,
)
from ..types.receivables import PaymentReminder, PaymentReminderSetParams, PixKey, PixKeySetParams


def _query(limit: Optional[int], cursor: Optional[str]) -> Dict[str, Any]:
    return {"limit": limit, "cursor": cursor}


class Companies:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def create(self, params: CompanyCreateParams) -> Result[Company]:
        return await self._t.request("POST", "/companies", json=params)

    async def list(
        self, *, limit: Optional[int] = None, cursor: Optional[str] = None
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page("/companies", _query(limit, cursor))

    def iterate(
        self, *, limit: Optional[int] = None, cursor: Optional[str] = None
    ) -> AsyncIterator[Company]:
        """Yield every company across pages.

        Raises :class:`~arquivix_notas.ArquivixApiError` on a page failure — the one
        documented exception to the never-raise rule.
        """
        return self._t.iterate("/companies", _query(limit, cursor))

    async def get(self, company_id: str) -> Result[Company]:
        return await self._t.request("GET", f"/companies/{company_id}")

    async def update(self, company_id: str, params: CompanyUpdateParams) -> Result[Company]:
        return await self._t.request("PATCH", f"/companies/{company_id}", json=params)

    async def remove(self, company_id: str) -> Result[None]:
        return await self._t.request("DELETE", f"/companies/{company_id}")

    async def revenue_summary(
        self,
        company_id: str,
        year: Optional[int] = None,
        *,
        origem: Optional[Literal["todas", "arquivix", "externa"]] = None,
    ) -> Result[RevenueSummary]:
        """Revenue of the year against the limit of the regime (MEI, Simples Nacional).

        Authorized NFS-e of the year by competence date, month by month, with the top customers
        and services. Without ``year``, the current year in São Paulo. ``origem`` (``todas`` by
        default, ``arquivix``, ``externa``) filters the totals by origin; ``faturado_por_origem``
        and the limit fields always add both.
        """
        return await self._t.request(
            "GET",
            f"/companies/{seg(company_id)}/revenue-summary",
            query={"year": year, "origem": origem},
        )

    async def get_payment_reminder(self, company_id: str) -> Result[PaymentReminder]:
        """Payment reminder to the customers of the company (off by default)."""
        return await self._t.request("GET", f"/companies/{seg(company_id)}/payment-reminder")

    async def set_payment_reminder(
        self, company_id: str, params: PaymentReminderSetParams
    ) -> Result[PaymentReminder]:
        """Turns the payment reminder on or off.

        At most 2 e-mails with the Pix of the note, ``daysAfterIssue`` (1 to 30, default 3) apart.
        ``replyTo: None`` uses the e-mail of the account owner.
        """
        return await self._t.request(
            "PUT", f"/companies/{seg(company_id)}/payment-reminder", json=params
        )

    async def get_pix_key(self, company_id: str) -> Result[Optional[PixKey]]:
        """Pix key of the company, or ``None`` when it has none."""
        return await self._t.request("GET", f"/companies/{seg(company_id)}/pix-key")

    async def set_pix_key(self, company_id: str, params: PixKeySetParams) -> Result[PixKey]:
        """Saves the key printed on the notes as a static Pix (no automatic reconciliation).

        A key that is not the CNPJ of the company needs ``declaredByOwner: True``.
        """
        return await self._t.request("PUT", f"/companies/{seg(company_id)}/pix-key", json=params)

    async def delete_pix_key(self, company_id: str) -> Result[None]:
        """Removes the Pix key; the notes stop carrying the Pix code."""
        return await self._t.request("DELETE", f"/companies/{seg(company_id)}/pix-key")

    async def get_nfe_settings(
        self, company_id: str, *, check: Optional[Literal["sefaz"]] = None
    ) -> Result[NfeSettings]:
        """NF-e/NFC-e settings; ``check="sefaz"`` also asks the SEFAZ about the IE."""
        return await self._t.request(
            "GET", f"/companies/{seg(company_id)}/nfe-settings", query={"check": check}
        )

    async def update_nfe_settings(
        self, company_id: str, params: NfeSettingsUpdateParams
    ) -> Result[NfeSettings]:
        return await self._t.request(
            "PUT", f"/companies/{seg(company_id)}/nfe-settings", json=params
        )
