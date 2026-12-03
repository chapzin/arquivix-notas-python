"""Companies resource tests."""

from __future__ import annotations

import httpx
import respx
from conftest import BASE_URL, arquivix, collect

from arquivix_notas import Arquivix

COMPANY = {
    "id": "c_1",
    "tenantId": "t_1",
    "legalName": "ACME LTDA",
    "tradeName": "ACME",
    "taxId": "52998224725",
    "municipalReg": None,
    "municipalityCode": "3170206",
    "taxRegime": "Simples Nacional",
    "simpleNational": True,
    "specialRegime": None,
    "addressStreet": "Rua A",
    "addressNumber": "1",
    "addressComplement": None,
    "addressDistrict": "Centro",
    "addressCity": "Belo Horizonte",
    "addressState": "MG",
    "addressZip": "30000-000",
    "fiscalSchemaVersion": "1.00",
    "environment": "test",
    "status": "active",
    "createdAt": "2026-10-12T00:00:00Z",
    "updatedAt": "2026-10-12T00:00:00Z",
    "deletedAt": None,
    "setupGaps": [],
}


@respx.mock
async def test_create_posts_camelcase_body(arquivix: Arquivix) -> None:
    route = respx.post(f"{BASE_URL}/v1/companies").mock(
        return_value=httpx.Response(201, json={"data": COMPANY})
    )
    data, error = await arquivix.companies.create(
        {"legalName": "ACME LTDA", "taxId": "52998224725", "taxRegime": "Simples Nacional"}
    )
    assert error is None
    assert data["id"] == "c_1"
    sent = route.calls[0].request.content
    assert b'"legalName"' in sent
    assert b'"taxId"' in sent


@respx.mock
async def test_list_returns_page_envelope(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/companies").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [COMPANY],
                "pagination": {"limit": 1, "hasMore": False, "nextCursor": None},
            },
        )
    )
    page, error = await arquivix.companies.list(limit=1)
    assert error is None
    assert page["data"] == [COMPANY]
    assert page["pagination"]["hasMore"] is False


@respx.mock
async def test_get_update(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/companies/c_1").mock(
        return_value=httpx.Response(200, json={"data": COMPANY})
    )
    respx.patch(f"{BASE_URL}/v1/companies/c_1").mock(
        return_value=httpx.Response(200, json={"data": {**COMPANY, "tradeName": "NEW"}})
    )
    data, error = await arquivix.companies.get("c_1")
    assert error is None
    assert data["id"] == "c_1"
    updated, update_error = await arquivix.companies.update("c_1", {"tradeName": "NEW"})
    assert update_error is None
    assert updated["tradeName"] == "NEW"


@respx.mock
async def test_remove_204(arquivix: Arquivix) -> None:
    respx.delete(f"{BASE_URL}/v1/companies/c_1").mock(return_value=httpx.Response(204))
    data, error = await arquivix.companies.remove("c_1")
    assert (data, error) == (None, None)


@respx.mock
async def test_iterate_walks_two_pages(arquivix: Arquivix) -> None:
    route = respx.get(f"{BASE_URL}/v1/companies").mock(
        side_effect=[
            httpx.Response(
                200,
                json={
                    "data": [COMPANY],
                    "pagination": {"limit": 1, "hasMore": True, "nextCursor": "cur_2"},
                },
            ),
            httpx.Response(
                200,
                json={
                    "data": [{**COMPANY, "id": "c_2"}],
                    "pagination": {"limit": 1, "hasMore": False, "nextCursor": None},
                },
            ),
        ]
    )
    items = await collect(arquivix.companies.iterate(limit=1))
    assert [item["id"] for item in items] == ["c_1", "c_2"]
    assert "cursor=cur_2" in str(route.calls[1].request.url)


@respx.mock
async def test_get_keeps_new_and_unknown_municipality_agreement_status(arquivix: Arquivix) -> None:
    for status in ("no_national_issuer", "status_from_the_future"):
        agreement = {"status": status, "agreementType": None, "checkedAt": "2026-12-03T12:00:00Z"}
        respx.get(f"{BASE_URL}/v1/companies/c_1").mock(
            return_value=httpx.Response(
                200, json={"data": {**COMPANY, "municipalityAgreement": agreement}}
            )
        )
        data, error = await arquivix.companies.get("c_1")
        assert error is None
        assert data["municipalityAgreement"]["status"] == status
