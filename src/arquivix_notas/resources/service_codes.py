"""Preview: ``GET /service-codes/suggest`` is not in the published contract yet.

Until it is, the API may answer ``404``.
"""

from __future__ import annotations

from typing import Optional

from ..error import Result
from ..transport import Transport
from ..types.service_code import ServiceCodeSuggestion


class ServiceCodes:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def suggest(
        self, q: str, *, company_id: Optional[str] = None
    ) -> Result[ServiceCodeSuggestion]:
        """Up to 5 national service codes (cTribNac) for a description in everyday words."""
        return await self._t.request(
            "GET", "/service-codes/suggest", query={"q": q, "company_id": company_id}
        )
