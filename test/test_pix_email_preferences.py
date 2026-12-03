"""Pix of the company and of the note, manual payment mark and e-mail preferences."""

from __future__ import annotations

import json

import httpx
import respx
from conftest import BASE_URL, arquivix

from arquivix_notas import WEBHOOK_EVENTS, Arquivix

ID = "00000000-0000-4000-8000-000000000001"

PIX_KEY = {
    "type": "cnpj",
    "key": "12345678000195",
    "declaredByOwner": False,
    "matchesCompanyTaxId": True,
    "warning": None,
    "updatedAt": "2026-12-01T12:00:00.000Z",
}


@respx.mock
async def test_set_pix_key_sends_the_declaration(arquivix: Arquivix) -> None:
    route = respx.put(f"{BASE_URL}/v1/companies/{ID}/pix-key").mock(
        return_value=httpx.Response(200, json={"data": PIX_KEY})
    )
    data, error = await arquivix.companies.set_pix_key(
        ID, {"type": "email", "key": "financeiro@example.com", "declaredByOwner": True}
    )
    assert error is None
    assert data["matchesCompanyTaxId"] is True
    assert json.loads(route.calls[0].request.content) == {
        "type": "email",
        "key": "financeiro@example.com",
        "declaredByOwner": True,
    }


@respx.mock
async def test_get_pix_key_returns_none_without_a_key(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/companies/{ID}/pix-key").mock(
        return_value=httpx.Response(200, json={"data": None})
    )
    data, error = await arquivix.companies.get_pix_key(ID)
    assert error is None
    assert data is None


@respx.mock
async def test_invoice_pix_and_manual_payment(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/invoices/{ID}/pix").mock(
        return_value=httpx.Response(
            200,
            json={"data": {"invoiceId": ID, "copiaECola": "000201...6304ABCD", "amount": 950.5}},
        )
    )
    paid = respx.post(f"{BASE_URL}/v1/invoices/{ID}/paid").mock(
        return_value=httpx.Response(
            200, json={"data": {"id": ID, "paidAt": "2026-12-02T10:00:00Z"}}
        )
    )
    unpaid = respx.delete(f"{BASE_URL}/v1/invoices/{ID}/paid").mock(
        return_value=httpx.Response(200, json={"data": {"id": ID, "paidAt": None}})
    )
    pix, _ = await arquivix.invoices.pix(ID)
    assert pix["amount"] == 950.5
    data, _ = await arquivix.invoices.mark_paid(ID)
    assert data["paidAt"] == "2026-12-02T10:00:00Z"
    data, _ = await arquivix.invoices.unmark_paid(ID)
    assert data["paidAt"] is None
    assert paid.called and unpaid.called


@respx.mock
async def test_email_preferences_update(arquivix: Arquivix) -> None:
    route = respx.put(f"{BASE_URL}/v1/email-preferences").mock(
        return_value=httpx.Response(200, json={"data": {"dasMeiReminder": False}})
    )
    data, error = await arquivix.email_preferences.update({"dasMeiReminder": False})
    assert error is None
    assert data == {"dasMeiReminder": False}
    assert json.loads(route.calls[0].request.content) == {"dasMeiReminder": False}


def test_viewed_event_is_listed() -> None:
    assert "nfse.invoice.viewed" in WEBHOOK_EVENTS
