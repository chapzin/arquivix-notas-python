"""Phones that get push notices, and the push preferences of a person.

They belong to a signed-in person: called with an API key the API answers ``403 ERROR_USER_REQUIRED``.
"""

from __future__ import annotations

from typing import Dict

from ..error import Result
from ..transport import Transport, seg
from ..types.receivables import Device, DeviceRegisterParams, NotificationPreferencesUpdateParams
from ..types.receivables import NotificationPreferences as NotificationPreferencesData


class Devices:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def register(self, params: DeviceRegisterParams) -> Result[Device]:
        """Registers the FCM token of the app; the same token again only refreshes it."""
        return await self._t.request("POST", "/devices", json=params)

    async def remove(self, device_id: str) -> Result[Dict[str, bool]]:
        return await self._t.request("DELETE", f"/devices/{seg(device_id)}")


class NotificationPreferences:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def get(self) -> Result[NotificationPreferencesData]:
        return await self._t.request("GET", "/notification-preferences")

    async def update(
        self, params: NotificationPreferencesUpdateParams
    ) -> Result[NotificationPreferencesData]:
        """Only the notices sent change; the others stay as they are."""
        return await self._t.request("PUT", "/notification-preferences", json=params)
