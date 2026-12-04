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
            json={
                "data": {
                    "invoiceId": ID,
                    "copiaECola": "000201...6304ABCD",
                    "amount": 950.5,
                    "unavailable": None,
                }
            },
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


@respx.mock
async def test_invoice_pix_unavailable_says_why(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/invoices/{ID}/pix").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": {
                    "invoiceId": ID,
                    "copiaECola": None,
                    "amount": None,
                    "unavailable": {
                        "code": "ISS_WITHHELD_WITHOUT_AMOUNT",
                        "message": "ISS retido sem o valor retido.",
                    },
                }
            },
        )
    )
    data, error = await arquivix.invoices.pix(ID)
    assert error is None
    assert data["copiaECola"] is None
    assert data["unavailable"] is not None
    assert data["unavailable"]["code"] == "ISS_WITHHELD_WITHOUT_AMOUNT"


@respx.mock
async def test_set_payment_terms_sends_both_keys(arquivix: Arquivix) -> None:
    route = respx.put(f"{BASE_URL}/v1/invoices/{ID}/payment-terms").mock(
        return_value=httpx.Response(
            200,
            json={"data": {"id": ID, "paymentDueDate": "2026-12-20", "paymentReminder": True}},
        )
    )
    data, error = await arquivix.invoices.set_payment_terms(
        ID, {"dueDate": "2026-12-20", "reminder": True}
    )
    assert error is None
    assert data["paymentDueDate"] == "2026-12-20"
    assert json.loads(route.calls[0].request.content) == {"dueDate": "2026-12-20", "reminder": True}
    await arquivix.invoices.set_payment_terms(ID, {"dueDate": None, "reminder": None})
    assert json.loads(route.calls[1].request.content) == {"dueDate": None, "reminder": None}


@respx.mock
async def test_set_payment_terms_invalid_date(arquivix: Arquivix) -> None:
    respx.put(f"{BASE_URL}/v1/invoices/{ID}/payment-terms").mock(
        return_value=httpx.Response(
            422,
            json={"code": "ERROR_PAYMENT_DUE_DATE_INVALID", "message": "Vencimento inválido."},
        )
    )
    data, error = await arquivix.invoices.set_payment_terms(
        ID, {"dueDate": "2020-01-01", "reminder": None}
    )
    assert data is None
    assert error is not None
    assert error.code == "ERROR_PAYMENT_DUE_DATE_INVALID"


@respx.mock
async def test_list_filters_by_payment(arquivix: Arquivix) -> None:
    route = respx.get(f"{BASE_URL}/v1/invoices").mock(
        return_value=httpx.Response(200, json={"data": [], "pagination": {"nextCursor": None}})
    )
    _, error = await arquivix.invoices.list(payment="receivable")
    assert error is None
    assert route.calls[0].request.url.params["payment"] == "receivable"
