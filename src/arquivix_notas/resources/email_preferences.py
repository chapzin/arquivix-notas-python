"""E-mail preferences of the account (today, the monthly DAS-MEI reminder)."""

from __future__ import annotations

from ..error import Result
from ..transport import Transport
from ..types.receivables import EmailPreferences as EmailPreferencesData
from ..types.receivables import EmailPreferencesUpdateParams


class EmailPreferences:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def get(self) -> Result[EmailPreferencesData]:
        return await self._t.request("GET", "/email-preferences")

    async def update(self, params: EmailPreferencesUpdateParams) -> Result[EmailPreferencesData]:
        return await self._t.request("PUT", "/email-preferences", json=params)
