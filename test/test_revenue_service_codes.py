"""companies.revenue_summary and the service_codes.suggest preview."""

from __future__ import annotations

import httpx
import respx
from conftest import BASE_URL, arquivix

from arquivix_notas import Arquivix

COMPANY = "00000000-0000-4000-8000-000000000001"

SUMMARY = {
    "company_id": COMPANY,
    "year": 2026,
    "regime": "MEI",
    "faturado_ano": 64800,
    "por_mes": [5400] * 12,
    "limite_vigente": 81000,
    "limite_regra": "MEI: R$ 81.000,00 por ano",
    "percentual_usado": 80,
    "projecao_ano": 64800,
    "faixa": "atencao",
    "top_clientes": [{"nome": "Cliente A", "total": 32400}],
    "top_servicos": [{"codigo": "010101", "descricao": "Análise de sistemas", "total": 64800}],
}


@respx.mock
async def test_revenue_summary_sends_year(arquivix: Arquivix) -> None:
    route = respx.get(f"{BASE_URL}/v1/companies/{COMPANY}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": SUMMARY})
    )
    data, error = await arquivix.companies.revenue_summary(COMPANY, year=2026)
    assert error is None
    assert route.calls[0].request.url.params["year"] == "2026"
    assert data["faixa"] == "atencao"
    assert len(data["por_mes"]) == 12
    assert data["top_servicos"][0]["codigo"] == "010101"


@respx.mock
async def test_revenue_summary_without_year(arquivix: Arquivix) -> None:
    route = respx.get(f"{BASE_URL}/v1/companies/{COMPANY}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": SUMMARY})
    )
    await arquivix.companies.revenue_summary(COMPANY)
    assert "year" not in route.calls[0].request.url.params


@respx.mock
async def test_service_codes_suggest_preview(arquivix: Arquivix) -> None:
    suggestion = {
        "candidatos": [
            {
                "cTribNac": "010101",
                "item_lc116": "1.01",
                "descricao": "Análise e desenvolvimento de sistemas.",
                "motivo": "Profissão conhecida: programador",
                "confianca": "alta",
            }
        ],
        "aviso_mei": None,
    }
    route = respx.get(f"{BASE_URL}/v1/service-codes/suggest").mock(
        return_value=httpx.Response(200, json={"data": suggestion})
    )
    data, error = await arquivix.service_codes.suggest("criação de sites", company_id=COMPANY)
    assert error is None
    params = route.calls[0].request.url.params
    assert params["q"] == "criação de sites"
    assert params["company_id"] == COMPANY
    assert data["candidatos"][0]["confianca"] == "alta"
