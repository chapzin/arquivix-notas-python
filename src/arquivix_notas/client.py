"""Arquivix client: construction, validation, and resource namespaces."""

from __future__ import annotations

import os
from typing import Optional
from urllib.parse import urlparse

import httpx

from .resources import (
    AccountantPackage,
    Billing,
    Certificates,
    Cnpj,
    Companies,
    Credits,
    CteResource,
    Customers,
    Devices,
    DpsSequences,
    EmailPreferences,
    ExternalInvoices,
    FiscalPortal,
    FiscalProfiles,
    Health,
    Imports,
    IntegrationConnections,
    IntegrationOperations,
    IntegrationPayments,
    Integrations,
    InvoicePackage,
    Invoices,
    NotificationPreferences,
    Plans,
    Schedules,
    ServiceCodes,
    ServiceFavorites,
    ServiceTaxProfiles,
    Webhooks,
)
from .transport import DEFAULT_BASE_URL, DEFAULT_PREFIX, DEFAULT_TIMEOUT, Transport, is_private_host

_ENV_API_KEY = "ARQUIVIX_API_KEY"
_ENV_BASE_URL = "ARQUIVIX_BASE_URL"


class Arquivix:
    """Entry point for the Arquivix NFS-e API.

    ::

        arquivix = Arquivix(api_key="arquivix_live_xxx")  # or ARQUIVIX_API_KEY env
        companies, error = await arquivix.companies.list(limit=10)

    Usage as an async context manager closes the underlying HTTP client::

        async with Arquivix(api_key="...") as arquivix:
            ...
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        prefix: str = DEFAULT_PREFIX,
        timeout: float = DEFAULT_TIMEOUT,
        allow_insecure_http: bool = False,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        resolved_key = api_key or os.environ.get(_ENV_API_KEY)
        if not resolved_key:
            raise ValueError(f"Arquivix: api_key is required — pass api_key or set {_ENV_API_KEY}")
        resolved_base = (base_url or os.environ.get(_ENV_BASE_URL) or DEFAULT_BASE_URL).rstrip("/")
        parsed = urlparse(resolved_base)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError(f"Arquivix: invalid base_url: {resolved_base}")
        if (
            parsed.scheme == "http"
            and not allow_insecure_http
            and not is_private_host(parsed.hostname)
        ):
            raise ValueError(
                "Arquivix: http:// is only allowed for loopback/private hosts "
                f"(got {parsed.hostname}). Use https:// or pass allow_insecure_http=True."
            )
        self._transport = Transport(
            api_key=resolved_key,
            base_url=resolved_base,
            prefix=prefix,
            timeout=timeout,
            client=http_client,
        )
        t = self._transport
        self.accountant_package = AccountantPackage(t)
        self.billing = Billing(t)
        self.certificates = Certificates(t)
        self.cnpj = Cnpj(t)
        self.companies = Companies(t)
        self.credits = Credits(t)
        self.cte = CteResource(t)
        self.customers = Customers(t)
        self.dps_sequence = DpsSequences(t)
        # Signed-in person only: an API key gets 403 ERROR_USER_REQUIRED.
        self.devices = Devices(t)
        self.email_preferences = EmailPreferences(t)
        self.external_invoices = ExternalInvoices(t)
        self.fiscal_portal = FiscalPortal(t)
        self.fiscal_profiles = FiscalProfiles(t)
        self.health = Health(t)
        self.imports = Imports(t)
        self.integration_connections = IntegrationConnections(t)
        self.integration_operations = IntegrationOperations(t)
        self.integration_payments = IntegrationPayments(t)
        self.integrations = Integrations(t)
        self.invoice_package = InvoicePackage(t)
        self.invoices = Invoices(t)
        # Signed-in person only: an API key gets 403 ERROR_USER_REQUIRED.
        self.notification_preferences = NotificationPreferences(t)
        self.plans = Plans(t)
        self.schedules = Schedules(t)
        self.service_codes = ServiceCodes(t)
        self.service_favorites = ServiceFavorites(t)
        self.service_tax_profiles = ServiceTaxProfiles(t)
        self.webhooks = Webhooks(t)

    @property
    def base_url(self) -> str:
        """Effective API root including the version prefix."""
        return self._transport.base_url

    async def aclose(self) -> None:
        """Close the underlying HTTP connection pool (unless one was injected)."""
        await self._transport.aclose()

    async def __aenter__(self) -> Arquivix:
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()
