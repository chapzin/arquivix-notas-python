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
    "origem": "todas",
    "limite_base": "producao",
    "faturado_ano": 64800,
    "faturado_por_origem": {"arquivix": 64800, "externa": 0},
    "por_mes": [5400] * 12,
    "limite_vigente": 81000,
    "limite_regra": "MEI: R$ 81.000,00 por ano",
    "percentual_usado": 80,
    "projecao_ano": 64800,
    "faixa": "atencao",
    "excesso": None,
    "excesso_efeito": None,
    "aviso_ano_anterior": None,
    "proximo_das": {"vencimento": "2026-12-21", "competencia": "2026-11", "adiado_por": "domingo"},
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
    assert data["limite_base"] == "producao"


@respx.mock
async def test_revenue_summary_without_year(arquivix: Arquivix) -> None:
    route = respx.get(f"{BASE_URL}/v1/companies/{COMPANY}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": SUMMARY})
    )
    await arquivix.companies.revenue_summary(COMPANY)
    assert "year" not in route.calls[0].request.url.params


EFEITO = (
    "Acima de 20% do limite: a empresa deixa de ser MEI desde 1º de janeiro "
    "(LC 123/2006, art. 18-A, §7º, III)."
)
AVISO = "Em 2025 o faturamento passou do limite do MEI: a empresa pode não ser mais MEI em 2026."


@respx.mock
async def test_revenue_summary_mei_above_the_limit(arquivix: Arquivix) -> None:
    body = {
        **SUMMARY,
        "faturado_ano": 102000,
        "percentual_usado": 125.93,
        "faixa": "passou",
        "excesso": "acima_20",
        "excesso_efeito": EFEITO,
        "aviso_ano_anterior": AVISO,
    }
    respx.get(f"{BASE_URL}/v1/companies/{COMPANY}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": body})
    )
    data, error = await arquivix.companies.revenue_summary(COMPANY, year=2026)
    assert error is None
    assert data["excesso"] == "acima_20"
    assert data["excesso_efeito"] == EFEITO
    assert data["aviso_ano_anterior"] == AVISO


@respx.mock
async def test_revenue_summary_outside_the_mei_has_no_excess(arquivix: Arquivix) -> None:
    body = {
        **SUMMARY,
        "regime": "Simples Nacional",
        "limite_vigente": 4800000,
        "limite_regra": "Simples Nacional: R$ 4.800.000,00 por ano",
        "percentual_usado": 1.35,
        "faixa": "ok",
    }
    respx.get(f"{BASE_URL}/v1/companies/{COMPANY}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": body})
    )
    data, _ = await arquivix.companies.revenue_summary(COMPANY)
    assert data["regime"] == "Simples Nacional"
    assert data["excesso"] is None
    assert data["excesso_efeito"] is None
    assert data["aviso_ano_anterior"] is None


@respx.mock
async def test_revenue_summary_next_das_of_a_mei(arquivix: Arquivix) -> None:
    respx.get(f"{BASE_URL}/v1/companies/{COMPANY}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": SUMMARY})
    )
    data, _ = await arquivix.companies.revenue_summary(COMPANY)
    assert data["proximo_das"] == {
        "vencimento": "2026-12-21",
        "competencia": "2026-11",
        "adiado_por": "domingo",
    }


@respx.mock
async def test_revenue_summary_next_das_is_null_outside_the_mei(arquivix: Arquivix) -> None:
    body = {**SUMMARY, "regime": "Lucro Presumido", "proximo_das": None}
    respx.get(f"{BASE_URL}/v1/companies/{COMPANY}/revenue-summary").mock(
        return_value=httpx.Response(200, json={"data": body})
    )
    data, _ = await arquivix.companies.revenue_summary(COMPANY)
    assert data["proximo_das"] is None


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


@respx.mock
async def test_invoice_explained_error_says_where_to_fix(arquivix: Arquivix) -> None:
    explained = {
        "codigo": "E0014",
        "mensagem_leiga": "Esse número de nota já tinha sido usado no portal do governo.",
        "campo": "numeracao",
        "tela": "empresa.numeracao",
        "onde_corrigir": "Na página da empresa, em Numeração",
        "acao": "corrigir_campo",
        "reconhecido": True,
        "mensagem_original": "[E0014] DPS já informada.",
    }
    respx.get(f"{BASE_URL}/v1/invoices/inv_1").mock(
        return_value=httpx.Response(
            200, json={"data": {"id": "inv_1", "status": "rejected", "explainedError": explained}}
        )
    )
    data, error = await arquivix.invoices.get("inv_1")
    assert error is None
    assert data["explainedError"]["tela"] == "empresa.numeracao"
    assert data["explainedError"]["onde_corrigir"] == "Na página da empresa, em Numeração"
