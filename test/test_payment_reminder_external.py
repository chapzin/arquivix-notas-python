"""Payment reminder, external invoices, devices and push preferences (contract 0.6.0)."""

from __future__ import annotations

import json

import httpx
import respx
from conftest import BASE_URL, arquivix

from arquivix_notas import Arquivix

ID = "00000000-0000-4000-8000-000000000001"

REMINDER = {
    "enabled": True,
    "daysAfterIssue": 5,
    "maxReminders": 2,
    "replyTo": None,
    "enabledAt": "2026-12-03T10:00:00.000Z",
    "updatedAt": "2026-12-03T10:00:00.000Z",
}

EXTERNAL = {
    "id": ID,
    "type": "nfse",
    "source": "external",
    "readOnly": True,
    "notice": None,
    "companyId": ID,
    "environment": "live",
    "direction": "issued",
    "status": "authorized",
    "accessKey": "23050812345678000199000000000000123456789012",
    "nfseNumber": "123",
    "issuedAt": "2026-11-24T13:00:00.000Z",
    "competenceDate": "2026-11-24",
    "amount": 150,
    "providerTaxId": "12345678000199",
    "providerName": "Barbearia da Ana",
    "takerTaxId": None,
    "takerName": None,
    "serviceCode": "060101",
    "serviceDescription": "Corte de cabelo",
    "cancelledAt": None,
    "importedAt": "2026-11-25T03:00:00.000Z",
}


def _error(status: int, code: str) -> httpx.Response:
    return httpx.Response(status, json={"statusCode": status, "code": code, "message": code})


@respx.mock
async def test_payment_reminder_get_and_set(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/companies/{ID}/payment-reminder").mock(
        return_value=httpx.Response(200, json={"data": REMINDER})
    )
    route = respx.put(f"{BASE_URL}/v1/companies/{ID}/payment-reminder").mock(
        return_value=httpx.Response(200, json={"data": REMINDER})
    )
    data, error = await arquivix.companies.get_payment_reminder(ID)
    assert error is None and data["maxReminders"] == 2
    data, error = await arquivix.companies.set_payment_reminder(
        ID, {"enabled": True, "daysAfterIssue": 5, "replyTo": None}
    )
    assert error is None and data["enabled"] is True
    assert json.loads(route.calls[0].request.content) == {
        "enabled": True,
        "daysAfterIssue": 5,
        "replyTo": None,
    }


@respx.mock
async def test_payment_reminder_validation_error(arquivix: Arquivix) -> None:
    respx.put(f"{BASE_URL}/v1/companies/{ID}/payment-reminder").mock(
        return_value=_error(422, "ERROR_PAYMENT_REMINDER_DAYS_INVALID")
    )
    data, error = await arquivix.companies.set_payment_reminder(ID, {"daysAfterIssue": 40})
    assert data is None
    assert error is not None and error.code == "ERROR_PAYMENT_REMINDER_DAYS_INVALID"


@respx.mock
async def test_devices_register_and_remove(arquivix: Arquivix) -> None:
    device = {
        "id": ID,
        "platform": "android",
        "createdAt": "2026-12-03T10:00:00.000Z",
        "updatedAt": "2026-12-03T10:00:00.000Z",
    }
    route = respx.post(f"{BASE_URL}/v1/devices").mock(
        return_value=httpx.Response(201, json={"data": device})
    )
    respx.delete(f"{BASE_URL}/v1/devices/{ID}").mock(
        return_value=httpx.Response(200, json={"data": {"deleted": True}})
    )
    data, error = await arquivix.devices.register({"token": "fcm-token", "platform": "android"})
    assert error is None and data["platform"] == "android"
    assert json.loads(route.calls[0].request.content) == {
        "token": "fcm-token",
        "platform": "android",
    }
    data, error = await arquivix.devices.remove(ID)
    assert error is None and data == {"deleted": True}


@respx.mock
async def test_notification_preferences_need_a_person(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/notification-preferences").mock(
        return_value=_error(403, "ERROR_USER_REQUIRED")
    )
    data, error = await arquivix.notification_preferences.get()
    assert data is None
    assert error is not None and error.code == "ERROR_USER_REQUIRED"


@respx.mock
async def test_notification_preferences_update_sends_only_the_changes(arquivix: Arquivix) -> None:
    prefs = {
        "push": {
            "invoiceAuthorized": True,
            "invoiceRejected": True,
            "invoiceViewed": False,
            "invoicePaid": True,
            "dasMeiReminder": True,
        }
    }
    route = respx.put(f"{BASE_URL}/v1/notification-preferences").mock(
        return_value=httpx.Response(200, json={"data": prefs})
    )
    data, error = await arquivix.notification_preferences.update({"push": {"invoiceViewed": False}})
    assert error is None and data["push"]["invoiceViewed"] is False
    assert json.loads(route.calls[0].request.content) == {"push": {"invoiceViewed": False}}


@respx.mock
async def test_external_invoices_list_and_get(arquivix: Arquivix) -> None:
    route = respx.get(f"{BASE_URL}/v1/external-invoices").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [EXTERNAL],
                "pagination": {"limit": 10, "hasMore": False, "nextCursor": None},
            },
        )
    )
    respx.get(f"{BASE_URL}/v1/external-invoices/{ID}").mock(
        return_value=httpx.Response(200, json={"data": EXTERNAL})
    )
    page, error = await arquivix.external_invoices.list(
        company_id=ID, direction="issued", year=2026, limit=10
    )
    assert error is None and page["data"][0]["readOnly"] is True
    params = route.calls[0].request.url.params
    assert params["company_id"] == ID
    assert params["direction"] == "issued"
    assert params["year"] == "2026"
    data, error = await arquivix.external_invoices.get(ID)
    assert error is None and data["nfseNumber"] == "123"
    seen = [note async for note in arquivix.external_invoices.iterate(direction="issued")]
    assert [note["id"] for note in seen] == [ID]


@respx.mock
async def test_cancelling_an_external_note_is_read_only(arquivix: Arquivix) -> None:
    respx.post(f"{BASE_URL}/v1/invoices/{ID}/cancel").mock(
        return_value=_error(409, "ERROR_EXTERNAL_INVOICE_READ_ONLY")
    )
    data, error = await arquivix.invoices.cancel(ID, {"reason": "other"})
    assert data is None
    assert error is not None and error.code == "ERROR_EXTERNAL_INVOICE_READ_ONLY"


@respx.mock
async def test_overview_source_and_revenue_origem(arquivix: Arquivix) -> None:
    overview = respx.get(f"{BASE_URL}/v1/invoices/overview").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )
    revenue = respx.get(f"{BASE_URL}/v1/companies/{ID}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )
    await arquivix.invoices.overview(period="30d", source="all")
    await arquivix.companies.revenue_summary(ID, 2026, origem="externa")
    assert overview.calls[0].request.url.params["source"] == "all"
    assert revenue.calls[0].request.url.params["origem"] == "externa"
