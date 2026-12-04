"""A payment marks the invoice as paid: what a connection does, payments without a note, the pick."""

from __future__ import annotations

import json

import httpx
import respx
from conftest import BASE_URL, arquivix

from arquivix_notas import Arquivix

ID = "00000000-0000-4000-8000-000000000001"
INVOICE = "00000000-0000-4000-8000-000000000002"


@respx.mock
async def test_update_sends_issue_on_payment(arquivix: Arquivix) -> None:
    route = respx.patch(f"{BASE_URL}/v1/integrations/connections/{ID}").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": {
                    "id": ID,
                    "issueOnPayment": False,
                    "credentialHints": {"access_token": "9f3a", "webhookToken": None},
                }
            },
        )
    )
    data, error = await arquivix.integration_connections.update(ID, {"issueOnPayment": False})
    assert error is None and data is not None
    assert data["issueOnPayment"] is False
    assert data["credentialHints"] == {"access_token": "9f3a", "webhookToken": None}
    assert json.loads(route.calls[0].request.content) == {"issueOnPayment": False}


@respx.mock
async def test_issue_on_payment_in_live_is_locked(arquivix: Arquivix) -> None:
    respx.patch(f"{BASE_URL}/v1/integrations/connections/{ID}").mock(
        return_value=httpx.Response(
            409, json={"code": "ERROR_INTEGRATION_ISSUE_ON_PAYMENT_LOCKED", "message": "Em breve."}
        )
    )
    data, error = await arquivix.integration_connections.update(ID, {"issueOnPayment": True})
    assert data is None and error is not None
    assert error.status == 409
    assert error.code == "ERROR_INTEGRATION_ISSUE_ON_PAYMENT_LOCKED"


@respx.mock
async def test_create_takes_issue_on_payment(arquivix: Arquivix) -> None:
    route = respx.post(f"{BASE_URL}/v1/integrations/connections").mock(
        return_value=httpx.Response(201, json={"data": {"id": ID, "issueOnPayment": False}})
    )
    await arquivix.integration_connections.create(
        {
            "companyId": ID,
            "provider": "asaas",
            "environment": "test",
            "credentials": {"access_token": "x"},
            "issueOnPayment": False,
        }
    )
    assert json.loads(route.calls[0].request.content)["issueOnPayment"] is False


@respx.mock
async def test_list_unmatched_with_candidates(arquivix: Arquivix) -> None:
    route = respx.get(f"{BASE_URL}/v1/integrations/payments/unmatched").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": ID,
                        "paymentMatch": "ambiguous",
                        "paidInvoiceId": None,
                        "candidates": [
                            {
                                "invoiceId": INVOICE,
                                "nfseNumber": "7",
                                "amountCents": 100000,
                                "issuedAt": "2026-12-01T00:00:00.000Z",
                                "paidAt": None,
                            }
                        ],
                    }
                ]
            },
        )
    )
    data, error = await arquivix.integration_payments.list_unmatched(environment="test", limit=20)
    assert error is None and data is not None
    assert data[0]["paymentMatch"] == "ambiguous"
    assert data[0]["candidates"][0]["invoiceId"] == INVOICE
    params = route.calls[0].request.url.params
    assert params["environment"] == "test" and params["limit"] == "20"


@respx.mock
async def test_match_payment_posts_the_invoice(arquivix: Arquivix) -> None:
    route = respx.post(f"{BASE_URL}/v1/integrations/operations/{ID}/match").mock(
        return_value=httpx.Response(
            200, json={"data": {"id": ID, "paymentMatch": "matched", "paidInvoiceId": INVOICE}}
        )
    )
    data, error = await arquivix.integration_operations.match_payment(ID, {"invoiceId": INVOICE})
    assert error is None and data is not None
    assert data["paymentMatch"] == "matched" and data["paidInvoiceId"] == INVOICE
    assert json.loads(route.calls[0].request.content) == {"invoiceId": INVOICE}


@respx.mock
async def test_unknown_payment_match_passes_through(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/integrations/operations/{ID}").mock(
        return_value=httpx.Response(200, json={"data": {"id": ID, "paymentMatch": "something_new"}})
    )
    data, _ = await arquivix.integration_operations.get(ID)
    assert data is not None and str(data["paymentMatch"]) == "something_new"
