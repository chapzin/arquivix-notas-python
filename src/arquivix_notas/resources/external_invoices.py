"""NFS-e imported read only from the national portal (``/external-invoices``), newest first.

They never use credits; cancelling or replacing one answers ``409 ERROR_EXTERNAL_INVOICE_READ_ONLY``.
"""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Literal, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.receivables import ExternalInvoice

Direction = Literal["issued", "received"]


class ExternalInvoices:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    @staticmethod
    def _query(
        company_id: Optional[str],
        direction: Optional[Direction],
        year: Optional[int],
        limit: Optional[int],
        cursor: Optional[str],
    ) -> Dict[str, Any]:
        return {
            "company_id": company_id,
            "direction": direction,
            "year": year,
            "limit": limit,
            "cursor": cursor,
        }

    async def list(
        self,
        *,
        company_id: Optional[str] = None,
        direction: Optional[Direction] = None,
        year: Optional[int] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page(
            "/external-invoices", self._query(company_id, direction, year, limit, cursor)
        )

    def iterate(
        self,
        *,
        company_id: Optional[str] = None,
        direction: Optional[Direction] = None,
        year: Optional[int] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> AsyncIterator[ExternalInvoice]:
        """Yield every external note across pages (raises on a page failure)."""
        return self._t.iterate(
            "/external-invoices", self._query(company_id, direction, year, limit, cursor)
        )

    async def get(self, external_invoice_id: str) -> Result[ExternalInvoice]:
        return await self._t.request("GET", f"/external-invoices/{seg(external_invoice_id)}")
