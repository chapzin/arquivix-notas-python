"""Every operation of the vendored contract (spec/openapi.json) must have an SDK method.

The table below maps each ``operationId`` to a call of the SDK. For each case the test checks the
HTTP method, the path and that only query parameters the contract declares were sent, so a
route that moved, a method that was forgotten or a new operation in a refreshed spec fails here.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List, Tuple

import httpx
import respx
from conftest import API_KEY, BASE_URL

from arquivix_notas import Arquivix

SPEC = json.loads((Path(__file__).resolve().parent.parent / "spec" / "openapi.json").read_text())

Call = Callable[[Arquivix], Awaitable[Any]]

INVOICE: Dict[str, Any] = {
    "companyTaxId": "11222333000181",
    "service": {"description": "Consultoria"},
    "amount": 100,
    "competenceDate": "2026-11-24",
}

# operationId -> (call, path parameter values used by the call)
CASES: Dict[str, Tuple[Call, Dict[str, str]]] = {
    "billing_getPlan": (lambda c: c.billing.plan(), {}),
    "billing_getUsage": (lambda c: c.billing.usage(), {}),
    "cnpj_lookup": (lambda c: c.cnpj.lookup("11222333000181"), {"cnpj": "11222333000181"}),
    "companies_list": (lambda c: c.companies.list(limit=1, cursor="x"), {}),
    "companies_create": (
        lambda c: c.companies.create(
            {"legalName": "A", "taxId": "1", "taxRegime": "MEI", "municipalityCode": "3550308"}
        ),
        {},
    ),
    "accountantPackage_get": (lambda c: c.accountant_package.get("c_1"), {"companyId": "c_1"}),
    "accountantPackage_update": (
        lambda c: c.accountant_package.update("c_1", {"accountantEmail": "a@b.co"}),
        {"companyId": "c_1"},
    ),
    "accountantPackage_send": (
        lambda c: c.accountant_package.send("c_1", "2026-10"),
        {"companyId": "c_1"},
    ),
    "accountantPackage_listSends": (
        lambda c: c.accountant_package.list_sends("c_1"),
        {"companyId": "c_1"},
    ),
    "certificates_list": (lambda c: c.certificates.list("c_1"), {"companyId": "c_1"}),
    "certificates_upload": (
        lambda c: c.certificates.upload("c_1", b"p12", "pw"),
        {"companyId": "c_1"},
    ),
    "certificates_revoke": (
        lambda c: c.certificates.remove("c_1", "cert_1"),
        {"companyId": "c_1", "certId": "cert_1"},
    ),
    "invoicePackage_download": (
        lambda c: c.invoice_package.download("c_1", "2026-10", include="xml"),
        {"companyId": "c_1"},
    ),
    "invoicePackage_summary": (
        lambda c: c.invoice_package.summary("c_1", "2026-10"),
        {"companyId": "c_1"},
    ),
    "serviceFavorites_list": (lambda c: c.service_favorites.list("c_1"), {"companyId": "c_1"}),
    "serviceFavorites_create": (
        lambda c: c.service_favorites.create(
            "c_1", {"label": "x", "description": "y", "serviceCode": "010101"}
        ),
        {"companyId": "c_1"},
    ),
    "serviceFavorites_delete": (
        lambda c: c.service_favorites.remove("c_1", "fav_1"),
        {"companyId": "c_1", "favoriteId": "fav_1"},
    ),
    "companies_delete": (lambda c: c.companies.remove("c_1"), {"id": "c_1"}),
    "companies_get": (lambda c: c.companies.get("c_1"), {"id": "c_1"}),
    "companies_update": (lambda c: c.companies.update("c_1", {"tradeName": "x"}), {"id": "c_1"}),
    "dpsSequence_get": (lambda c: c.dps_sequence.get("c_1"), {"id": "c_1"}),
    "dpsSequence_set": (lambda c: c.dps_sequence.set("c_1", {"lastNumber": 10}), {"id": "c_1"}),
    "fiscalProfiles_list": (lambda c: c.fiscal_profiles.list("c_1"), {"id": "c_1"}),
    "fiscalProfiles_upsert": (
        lambda c: c.fiscal_profiles.upsert("c_1", {}),
        {"id": "c_1"},
    ),
    "fiscalProfiles_approve": (
        lambda c: c.fiscal_profiles.approve("c_1", "p_1"),
        {"id": "c_1", "profileId": "p_1"},
    ),
    "serviceTaxProfiles_list": (
        lambda c: c.service_tax_profiles.list("c_1", date="2026-11-24"),
        {"id": "c_1"},
    ),
    "serviceTaxProfiles_create": (
        lambda c: c.service_tax_profiles.create("c_1", {}),
        {"id": "c_1"},
    ),
    "serviceTaxProfiles_delete": (
        lambda c: c.service_tax_profiles.remove("c_1", "s_1"),
        {"id": "c_1", "serviceId": "s_1"},
    ),
    "serviceTaxProfiles_update": (
        lambda c: c.service_tax_profiles.update("c_1", "s_1", {}),
        {"id": "c_1", "serviceId": "s_1"},
    ),
    "serviceTaxProfiles_approve": (
        lambda c: c.service_tax_profiles.approve("c_1", "s_1"),
        {"id": "c_1", "serviceId": "s_1"},
    ),
    "credits_getBalance": (lambda c: c.credits.balance(), {}),
    "credits_listHistory": (lambda c: c.credits.history(limit=1), {}),
    "plans_list": (lambda c: c.plans.list(limit=1, cursor="x", cycle="annual"), {}),
    "plans_get": (lambda c: c.plans.get("solo", cycle="annual"), {"slug": "solo"}),
    "credits_listPlans": (lambda c: c.credits.plans(limit=1), {}),
    "credits_previewPurchase": (lambda c: c.credits.preview_purchase(5), {}),
    "customers_search": (lambda c: c.customers.search(search="ana", limit=5, cursor="0"), {}),
    "customers_delete": (lambda c: c.customers.remove("52998224725"), {"taxId": "52998224725"}),
    "customers_get": (lambda c: c.customers.get("52998224725"), {"taxId": "52998224725"}),
    "customers_update": (
        lambda c: c.customers.update("52998224725", {"name": "Ana"}),
        {"taxId": "52998224725"},
    ),
    "fiscalPortal_status": (lambda c: c.fiscal_portal.status(), {}),
    "health_live": (lambda c: c.health.live(), {}),
    "imports_list": (lambda c: c.imports.list(limit=5), {}),
    "imports_start": (lambda c: c.imports.start(b"a;b", company_id="c_1"), {}),
    "imports_discard": (lambda c: c.imports.discard("i_1"), {"id": "i_1"}),
    "imports_get": (lambda c: c.imports.get("i_1"), {"id": "i_1"}),
    "imports_emit": (lambda c: c.imports.emit("i_1", {"sendEmail": True}), {"id": "i_1"}),
    "imports_downloadErrors": (lambda c: c.imports.download_errors("i_1"), {"id": "i_1"}),
    "imports_listRows": (
        lambda c: c.imports.list_rows("i_1", status="invalid", limit=10, cursor="5"),
        {"id": "i_1"},
    ),
    "imports_updateRow": (
        lambda c: c.imports.update_row("i_1", 3, {}),
        {"id": "i_1", "line": "3"},
    ),
    "imports_downloadTemplate": (lambda c: c.imports.download_template(), {}),
    "integrationConnections_list": (lambda c: c.integration_connections.list(), {}),
    "integrationConnections_create": (
        lambda c: c.integration_connections.create(
            {"provider": "stripe", "companyId": "c_1", "credentials": {"apiKey": "k"}}
        ),
        {},
    ),
    "integrationConnections_get": (lambda c: c.integration_connections.get("k_1"), {"id": "k_1"}),
    "integrationConnections_activate": (
        lambda c: c.integration_connections.activate("k_1"),
        {"id": "k_1"},
    ),
    "integrationConnections_updateCredentials": (
        lambda c: c.integration_connections.update_credentials(
            "k_1", {"credentials": {"apiKey": "k"}}
        ),
        {"id": "k_1"},
    ),
    "integrationConnections_disconnect": (
        lambda c: c.integration_connections.disconnect("k_1"),
        {"id": "k_1"},
    ),
    "integrationConnections_listEvents": (
        lambda c: c.integration_connections.list_events("k_1", limit=5),
        {"id": "k_1"},
    ),
    "integrationConnections_listOperations": (
        lambda c: c.integration_connections.list_operations("k_1", limit=5),
        {"id": "k_1"},
    ),
    "integrationConnections_pause": (
        lambda c: c.integration_connections.pause("k_1"),
        {"id": "k_1"},
    ),
    "integrationConnections_listRules": (
        lambda c: c.integration_connections.list_rules("k_1"),
        {"id": "k_1"},
    ),
    "integrationConnections_replaceRules": (
        lambda c: c.integration_connections.replace_rules("k_1", {"rules": []}),
        {"id": "k_1"},
    ),
    "integrationConnections_validate": (
        lambda c: c.integration_connections.validate("k_1"),
        {"id": "k_1"},
    ),
    "integrationOperations_completeCustomer": (
        lambda c: c.integration_operations.complete_customer("o_1", {"taxId": "1"}),
        {"id": "o_1"},
    ),
    "integrationConnections_update": (
        lambda c: c.integration_connections.update("k_1", {"issueOnPayment": False}),
        {"id": "k_1"},
    ),
    "integrationOperations_matchPayment": (
        lambda c: c.integration_operations.match_payment("o_1", {"invoiceId": "i_1"}),
        {"id": "o_1"},
    ),
    "integrationPayments_listUnmatched": (
        lambda c: c.integration_payments.list_unmatched(environment="test", limit=10),
        {},
    ),
    "integrationOperations_retry": (
        lambda c: c.integration_operations.retry("o_1"),
        {"id": "o_1"},
    ),
    "integrations_listProviders": (lambda c: c.integrations.list_providers(), {}),
    "invoices_list": (
        lambda c: c.invoices.list(
            companyId="c_1",
            status="authorized",
            from_="2026-11-01",
            to="2026-11-30",
            externalId="e",
            customerTaxId="52998224725",
            limit=1,
            cursor="x",
        ),
        {},
    ),
    "invoices_create": (lambda c: c.invoices.create(INVOICE, idempotency_key="k1"), {}),
    "invoices_get": (lambda c: c.invoices.get("inv_1"), {"id": "inv_1"}),
    "invoices_cancel": (
        lambda c: c.invoices.cancel("inv_1", {"reason": "other", "description": "x" * 20}),
        {"id": "inv_1"},
    ),
    "invoices_createDownloadUrl": (
        lambda c: c.invoices.download_url("inv_1", "xml"),
        {"id": "inv_1"},
    ),
    "invoices_sendEmail": (
        lambda c: c.invoices.send_email("inv_1", email="a@b.co", idempotency_key="k1"),
        {"id": "inv_1"},
    ),
    "invoices_listEvents": (lambda c: c.invoices.events("inv_1", limit=1), {"id": "inv_1"}),
    "invoices_downloadPdf": (lambda c: c.invoices.pdf("inv_1"), {"id": "inv_1"}),
    "invoices_substitute": (
        lambda c: c.invoices.substitute("inv_1", {"description": "x" * 15}, idempotency_key="k1"),
        {"id": "inv_1"},
    ),
    "invoices_downloadXml": (lambda c: c.invoices.xml("inv_1"), {"id": "inv_1"}),
    "invoices_createBatch": (lambda c: c.invoices.create_batch([INVOICE]), {}),
    "invoices_calculate": (lambda c: c.invoices.calculate(INVOICE), {}),
    "invoices_overview": (lambda c: c.invoices.overview(period="30d"), {}),
    "invoices_review": (
        lambda c: c.invoices.review({"action": "retry", "invoiceIds": ["a"]}),
        {},
    ),
    "schedules_list": (
        lambda c: c.schedules.list(status="active", company_id="c_1", limit=1, cursor="0"),
        {},
    ),
    "schedules_get": (lambda c: c.schedules.get("s_1"), {"id": "s_1"}),
    "schedules_update": (
        lambda c: c.schedules.update("s_1", {"endsOn": "2027-01-01"}),
        {"id": "s_1"},
    ),
    "schedules_cancel": (lambda c: c.schedules.cancel("s_1"), {"id": "s_1"}),
    "schedules_pause": (lambda c: c.schedules.pause("s_1"), {"id": "s_1"}),
    "schedules_resume": (lambda c: c.schedules.resume("s_1"), {"id": "s_1"}),
    "schedules_listRuns": (lambda c: c.schedules.list_runs("s_1", limit=1), {"id": "s_1"}),
    "webhooks_list": (lambda c: c.webhooks.list(limit=1), {}),
    "webhooks_create": (
        lambda c: c.webhooks.create(
            {"url": "https://x.example/h", "events": ["nfse.invoice.authorized"]}
        ),
        {},
    ),
    "webhooks_delete": (lambda c: c.webhooks.remove("w_1"), {"id": "w_1"}),
    "webhooks_test": (lambda c: c.webhooks.test("w_1"), {"id": "w_1"}),
    "webhookDeliveries_list": (
        lambda c: c.webhooks.deliveries.list(hours=2, environment="test", limit=1),
        {},
    ),
    "webhookDeliveries_retry": (lambda c: c.webhooks.deliveries.retry("d_1"), {"id": "d_1"}),
    "webhookDeliveries_stats": (
        lambda c: c.webhooks.deliveries.stats(hours=2, environment="live"),
        {},
    ),
    "certificates_procurador": (lambda c: c.certificates.procurador("c_1"), {"companyId": "c_1"}),
    "companies_getNfeSettings": (
        lambda c: c.companies.get_nfe_settings("c_1", check="sefaz"),
        {"id": "c_1"},
    ),
    "companies_updateNfeSettings": (
        lambda c: c.companies.update_nfe_settings("c_1", {}),
        {"id": "c_1"},
    ),
    "companies_getPixKey": (lambda c: c.companies.get_pix_key("c_1"), {"id": "c_1"}),
    "companies_setPixKey": (
        lambda c: c.companies.set_pix_key("c_1", {"type": "cnpj", "key": "12345678000195"}),
        {"id": "c_1"},
    ),
    "companies_deletePixKey": (lambda c: c.companies.delete_pix_key("c_1"), {"id": "c_1"}),
    "emailPreferences_get": (lambda c: c.email_preferences.get(), {}),
    "emailPreferences_update": (
        lambda c: c.email_preferences.update({"dasMeiReminder": False}),
        {},
    ),
    "invoices_getPix": (lambda c: c.invoices.pix("i_1"), {"id": "i_1"}),
    "invoices_markPaid": (lambda c: c.invoices.mark_paid("i_1"), {"id": "i_1"}),
    "invoices_unmarkPaid": (lambda c: c.invoices.unmark_paid("i_1"), {"id": "i_1"}),
    "invoices_setPaymentTerms": (
        lambda c: c.invoices.set_payment_terms("i_1", {"dueDate": "2026-12-20", "reminder": None}),
        {"id": "i_1"},
    ),
    "companies_getPaymentReminder": (
        lambda c: c.companies.get_payment_reminder("c_1"),
        {"id": "c_1"},
    ),
    "companies_setPaymentReminder": (
        lambda c: c.companies.set_payment_reminder("c_1", {"enabled": True}),
        {"id": "c_1"},
    ),
    "devices_register": (
        lambda c: c.devices.register({"token": "t", "platform": "ios"}),
        {},
    ),
    "devices_delete": (lambda c: c.devices.remove("d_1"), {"id": "d_1"}),
    "notificationPreferences_get": (lambda c: c.notification_preferences.get(), {}),
    "notificationPreferences_update": (
        lambda c: c.notification_preferences.update({"push": {"invoicePaid": False}}),
        {},
    ),
    "externalInvoices_list": (lambda c: c.external_invoices.list(direction="received"), {}),
    "externalInvoices_get": (lambda c: c.external_invoices.get("e_1"), {"id": "e_1"}),
    "serviceCodes_suggest": (
        lambda c: c.service_codes.suggest("criação de sites", company_id="c_1"),
        {},
    ),
    "companies_revenueSummary": (
        lambda c: c.companies.revenue_summary("c_1", year=2026),
        {"id": "c_1"},
    ),
    "dpsSequence_check": (lambda c: c.dps_sequence.check("c_1"), {"id": "c_1"}),
    "dpsSequence_confirm": (
        lambda c: c.dps_sequence.confirm("c_1", {"lastNumber": 10}),
        {"id": "c_1"},
    ),
    "cte_create": (lambda c: c.cte.create({}, idempotency_key="k1"), {}),
    "cte_list": (lambda c: c.cte.list(company_id="c_1", status="authorized"), {}),
    "cte_get": (lambda c: c.cte.get("t_1"), {"id": "t_1"}),
    "cte_listEvents": (lambda c: c.cte.events("t_1"), {"id": "t_1"}),
    "cte_readiness": (lambda c: c.cte.readiness("c_1"), {}),
    "cte_resubmit": (lambda c: c.cte.resubmit("t_1", {}), {"id": "t_1"}),
    "cte_sync": (lambda c: c.cte.sync("t_1"), {"id": "t_1"}),
    "cte_cancel": (
        lambda c: c.cte.cancel("t_1", {"justification": "Frete lançado em duplicidade"}),
        {"id": "t_1"},
    ),
    "cte_correct": (lambda c: c.cte.correct("t_1", {}), {"id": "t_1"}),
    "cte_discard": (lambda c: c.cte.discard("t_1"), {"id": "t_1"}),
    "cte_downloadPdf": (lambda c: c.cte.pdf("t_1"), {"id": "t_1"}),
    "cte_downloadXml": (lambda c: c.cte.xml("t_1"), {"id": "t_1"}),
    "cte_downloadEventXml": (
        lambda c: c.cte.event_xml("t_1", "e_1"),
        {"id": "t_1", "eventId": "e_1"},
    ),
    "integrationOperations_get": (
        lambda c: c.integration_operations.get("o_1"),
        {"id": "o_1"},
    ),
    "integrationOperations_listPending": (
        lambda c: c.integration_operations.list_pending(environment="test", limit=5),
        {},
    ),
    "integrationOperations_resolve": (
        lambda c: c.integration_operations.resolve("o_1", {"sendEmail": True}),
        {"id": "o_1"},
    ),
    "integrationOperations_ignore": (
        lambda c: c.integration_operations.ignore("o_1", {"reason": "Venda de teste"}),
        {"id": "o_1"},
    ),
    "invoices_correct": (lambda c: c.invoices.correct("i_1", {}), {"id": "i_1"}),
    "invoices_createInutilization": (
        lambda c: c.invoices.create_inutilization("nfe", {}, idempotency_key="k1"),
        {},
    ),
    "invoices_listInutilizations": (
        lambda c: c.invoices.list_inutilizations("nfe", company_id="c_1", status="pending"),
        {},
    ),
    "invoices_downloadInutilizationXml": (
        lambda c: c.invoices.inutilization_xml("u_1", "nfce"),
        {"id": "u_1"},
    ),
    "invoices_discard": (lambda c: c.invoices.discard("i_1"), {"id": "i_1"}),
    "invoices_sync": (lambda c: c.invoices.sync("i_1"), {"id": "i_1"}),
    "invoices_resubmit": (lambda c: c.invoices.resubmit("i_1", {}), {"id": "i_1"}),
    "invoices_validate": (lambda c: c.invoices.validate({}, include_xml=True), {}),
    "invoices_getByExternalId": (
        lambda c: c.invoices.get_by_external_id("pedido-1"),
        {"externalId": "pedido-1"},
    ),
    "invoices_downloadEventXml": (
        lambda c: c.invoices.event_xml("i_1", "e_1"),
        {"id": "i_1", "eventId": "e_1"},
    ),
    "invoices_numbering": (lambda c: c.invoices.numbering("nfe"), {}),
    "invoices_numberGaps": (lambda c: c.invoices.number_gaps("nfce", company_id="c_1"), {}),
}


def _operations() -> Dict[str, Tuple[str, str, List[str], bool]]:
    """operationId -> (METHOD, path template, declared query names, takes Idempotency-Key)."""
    out: Dict[str, Tuple[str, str, List[str], bool]] = {}
    for path, item in SPEC["paths"].items():
        for method, op in item.items():
            if method not in ("get", "post", "put", "patch", "delete"):
                continue
            queries: List[str] = []
            idempotent = False
            for raw in op.get("parameters", []):
                param = raw
                if "$ref" in raw:
                    param = SPEC
                    for part in raw["$ref"][2:].split("/"):
                        param = param[part]
                if param["in"] == "query":
                    queries.append(param["name"])
                if param["in"] == "header" and param["name"] == "Idempotency-Key":
                    idempotent = True
            out[op["operationId"]] = (method.upper(), path, queries, idempotent)
    return out


OPERATIONS = _operations()


def test_contract_is_the_expected_version() -> None:
    assert SPEC["info"]["version"] == "0.8.0"
    assert len(OPERATIONS) == 150


def test_every_operation_has_a_case_and_no_case_is_stale() -> None:
    missing = sorted(set(OPERATIONS) - set(CASES))
    stale = sorted(set(CASES) - set(OPERATIONS))
    assert not missing, f"operations of the contract without an SDK case: {missing}"
    assert not stale, f"cases whose operation left the contract: {stale}"


@respx.mock
async def test_each_operation_hits_the_contract_route() -> None:
    route = respx.route().mock(return_value=httpx.Response(200, json={"data": None}))
    async with Arquivix(api_key=API_KEY, base_url=BASE_URL) as arquivix:
        for operation_id, (call, params) in CASES.items():
            method, template, queries, idempotent = OPERATIONS[operation_id]
            before = len(route.calls)
            await call(arquivix)
            assert len(route.calls) == before + 1, operation_id
            request = route.calls[before].request
            expected = "/v1" + template
            for name, value in params.items():
                expected = expected.replace("{" + name + "}", value)
            assert request.method == method, operation_id
            assert request.url.path == expected, operation_id
            assert request.headers["x-api-key"] == API_KEY, operation_id
            sent = set(request.url.params.keys())
            assert sent <= set(queries), f"{operation_id}: undeclared query {sent - set(queries)}"
            if idempotent:
                assert request.headers.get("Idempotency-Key") == "k1", operation_id
