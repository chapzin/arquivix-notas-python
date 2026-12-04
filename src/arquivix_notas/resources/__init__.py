"""Resource namespaces mounted on the Arquivix client."""

from __future__ import annotations

from .accountant_package import AccountantPackage
from .billing import Billing
from .certificates import Certificates
from .companies import Companies
from .company_setup import DpsSequences, FiscalProfiles, ServiceTaxProfiles
from .credits import Credits
from .cte import CteResource
from .customers import Cnpj, Customers
from .devices import Devices, NotificationPreferences
from .email_preferences import EmailPreferences
from .external_invoices import ExternalInvoices
from .fiscal_portal import FiscalPortal
from .health import Health
from .imports import Imports
from .integrations import (
    IntegrationConnections,
    IntegrationOperations,
    IntegrationPayments,
    Integrations,
)
from .invoice_package import InvoicePackage
from .invoices import Invoices
from .plans import Plans
from .schedules import Schedules
from .service_codes import ServiceCodes
from .service_favorites import ServiceFavorites
from .webhooks import Deliveries, Webhooks

__all__ = [
    "AccountantPackage",
    "Billing",
    "Certificates",
    "Cnpj",
    "Companies",
    "Credits",
    "CteResource",
    "Customers",
    "Deliveries",
    "Devices",
    "EmailPreferences",
    "ExternalInvoices",
    "DpsSequences",
    "FiscalPortal",
    "FiscalProfiles",
    "Health",
    "Imports",
    "IntegrationConnections",
    "IntegrationOperations",
    "IntegrationPayments",
    "Integrations",
    "InvoicePackage",
    "Invoices",
    "NotificationPreferences",
    "Plans",
    "Schedules",
    "ServiceCodes",
    "ServiceFavorites",
    "ServiceTaxProfiles",
    "Webhooks",
]
