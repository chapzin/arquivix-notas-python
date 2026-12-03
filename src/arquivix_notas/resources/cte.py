"""CT-e, road freight (model 57), under ``/cte``. Homologação (test) only for now."""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, List, Optional

from ..error import Result
from ..transport import DownloadedFile, Transport, seg
from ..types.cte import (
    Cte,
    CteAccepted,
    CteCancelParams,
    CteCorrectParams,
    CteCreateParams,
    CteEvent,
    CteReadiness,
)


def _query(
    company_id: Optional[str], status: Optional[str], limit: Optional[int], cursor: Optional[str]
) -> Dict[str, Any]:
    return {"companyId": company_id, "status": status, "limit": limit, "cursor": cursor}


class CteResource:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def create(
        self, params: CteCreateParams, *, idempotency_key: Optional[str] = None
    ) -> Result[CteAccepted]:
        """Issue a CT-e; follow it with :meth:`get` until the status is final."""
        return await self._t.request("POST", "/cte", json=params, idempotency_key=idempotency_key)

    async def list(
        self,
        *,
        company_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page("/cte", _query(company_id, status, limit, cursor))

    def iterate(
        self,
        *,
        company_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> AsyncIterator[Cte]:
        """Yield every CT-e across pages (raises on a page failure)."""
        return self._t.iterate("/cte", _query(company_id, status, limit, cursor))

    async def get(self, cte_id: str) -> Result[Cte]:
        return await self._t.request("GET", f"/cte/{seg(cte_id)}")

    async def events(self, cte_id: str) -> Result[List[CteEvent]]:
        return await self._t.request("GET", f"/cte/{seg(cte_id)}/events")

    async def readiness(self, company_id: str) -> Result[CteReadiness]:
        """Whether the carrier can issue CT-e (credentialed at the SVRS, IE enabled, certificate)."""
        return await self._t.request("GET", "/cte/readiness", query={"companyId": company_id})

    async def resubmit(self, cte_id: str, params: CteCreateParams) -> Result[CteAccepted]:
        """Send a rejected CT-e again with corrected data."""
        return await self._t.request("PUT", f"/cte/{seg(cte_id)}", json=params)

    async def sync(self, cte_id: str) -> Result[Cte]:
        return await self._t.request("POST", f"/cte/{seg(cte_id)}/sync")

    async def cancel(self, cte_id: str, params: CteCancelParams) -> Result[CteEvent]:
        return await self._t.request("POST", f"/cte/{seg(cte_id)}/cancel", json=params)

    async def correct(self, cte_id: str, params: CteCorrectParams) -> Result[CteEvent]:
        """Correction letter (CC-e) of an authorized CT-e."""
        return await self._t.request("POST", f"/cte/{seg(cte_id)}/correction", json=params)

    async def discard(self, cte_id: str) -> Result[Cte]:
        return await self._t.request("POST", f"/cte/{seg(cte_id)}/discard")

    async def pdf(self, cte_id: str) -> Result[DownloadedFile]:
        return await self._t.request_raw("GET", f"/cte/{seg(cte_id)}/pdf")

    async def xml(self, cte_id: str) -> Result[DownloadedFile]:
        return await self._t.request_raw("GET", f"/cte/{seg(cte_id)}/xml")

    async def event_xml(self, cte_id: str, event_id: str) -> Result[DownloadedFile]:
        return await self._t.request_raw("GET", f"/cte/{seg(cte_id)}/events/{seg(event_id)}/xml")
