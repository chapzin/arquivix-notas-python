# Changelog

## Unreleased

### Docs

- README (en/pt-BR), AI agents (MCP) section: 24 tools now return a preview with `confirmation_token` first; `schedule_update`, `schedule_cancel`, `nfe_correct` and `nfe_settings_update` joined the list. Another token or changed arguments return `CONFIRMATION_INVALID`. Third-party text in MCP results is listed in `_meta["arquivix/untrusted_fields"]`; treat it as data. MCP-only change: REST contract and SDK code unchanged.
- README (en/pt-BR): "First invoice in 5 steps" block for MCP agents. Call `company_fiscal_status` first and follow its new `next_step` (`{ code, message, tools }`, `null` only when nothing is pending; codes `company_blocked`, `company_setup_incomplete`, `certificate_missing`, `certificate_expired`, `invoice_in_review`, `service_code_missing`, `ready_first_invoice`; not in `company_list`/`company_get`; NFS-e only). Also fixes a missing comma in the confirmation paragraph.

## 0.9.0 (2026-12-17)

REST contract unchanged (0.8.0, 150 operations).

### Added

- Webhook signature with timestamp, `ArquivixWebhooks.verify_signature_v1(raw_body, timestamp, signature, secret, *, tolerance=300, now=None)`. The verifier checks `X-Arquivix-Timestamp` and `X-Arquivix-Signature-V1: v1=<hex>`, the HMAC-SHA256 of `<timestamp>.<raw body>`. It rejects a timestamp more than 5 minutes (300 s, adjustable) away from the clock in either direction, a header outside `v1=` + 64 lowercase hex, and compares in constant time. Tested with the shared vector (`whsec_test_123`, timestamp `1797528000`).

### Deprecated

- `ArquivixWebhooks.verify_signature` (`DeprecationWarning`): `X-Arquivix-Signature: sha256=<hex>` signs the body only, with no timestamp, so it does not stop replays. The API keeps sending it until 2027-06-30; move to the v1 verifier.

### Docs

- README (en and pt-BR): the AI agents (MCP) section now covers the three ways to connect: sign in with the account (OAuth), the API key in the `Authorization: Bearer` or `X-API-Key` header (never in the URL; start with the test key) and the local program `npx -y arquivix-notas-mcp`. Server name `arquivix`; config for each assistant at <https://notas.arquivix.com/en/connect>.
- README (en and pt-BR): the AI agents (MCP) section now says the agent confirms an action with `confirm: true` plus the `confirmation_token` from the preview, after the person's yes (MCP server change of 2026-12-17; REST contract 0.8.0 and types unchanged).
- README (en and pt-BR): the webhook verification example uses the v1 verifier; the pt-BR README gains that section.

## 0.8.0 (2026-12-04)

Follows the public API contract of `spec/openapi.json` (150 operations; `info.version` 0.8.0).

### Added

- `integration_connections.update(id, {"issueOnPayment"})` (`PATCH /integrations/connections/{id}`), type `IntegrationConnectionUpdateParams`: `False` (the default for a new connection) marks as paid the authorized NFS-e already issued and never issues; `True` issues an invoice per paid sale. Turning it on in live answers `409 ERROR_INTEGRATION_ISSUE_ON_PAYMENT_LOCKED` (Test only for now, Production coming soon). `integration_connections.create` takes `issueOnPayment` too.
- `IntegrationConnection.issueOnPayment` and `credentialHints` (last 4 characters of each secret you gave, `None` when shorter than 12; a secret is never returned whole).
- `IntegrationOperation` and `IntegrationOperationDetail` carry `paymentMatch` (`matched`, `already_paid`, `ambiguous`, `unmatched`, `undone` or `None`; an unknown value passes through unchanged) and `paidInvoiceId`.
- `integration_payments.list_unmatched(environment=, limit=)` (`GET /integrations/payments/unmatched`): payments that marked no invoice, with `candidates` (types `IntegrationUnmatchedPayment`, `IntegrationPaymentCandidate`).
- `integration_operations.match_payment(id, {"invoiceId"})` (`POST /integrations/operations/{id}/match`), type `IntegrationMatchPaymentParams`. Errors `409 ERROR_PAYMENT_NOT_PENDING`, `ERROR_PAYMENT_INVOICE_INVALID`, `ERROR_PAYMENT_INVOICE_ALREADY_PAID`; `resolve` and `complete_customer` of a payment answer `409 ERROR_OPERATION_IS_PAYMENT`.

### Changed

- `spec/openapi.json` follows the API contract 0.8.0.

## 0.7.0 (2026-12-04)

Follows the public API contract of `spec/openapi.json` (147 operations; `info.version` 0.7.0).

### Added

- Due date and reminder per NFS-e: `invoices.set_payment_terms(id, {"dueDate", "reminder"})` (`PUT /invoices/{id}/payment-terms`), type `PaymentTermsParams`; both keys required, `None` removes the date or follows the company reminder. Errors `409 ERROR_INVOICE_NOT_PAYABLE` and `422 ERROR_PAYMENT_DUE_DATE_INVALID`. `Invoice` carries `paymentDueDate` and `paymentReminder`.
- `invoices.list|iterate` take `payment` (`receivable`, `viewed`, `paid`; type `InvoicePaymentFilter`); `OverviewCounts.receivable`.
- `InvoicePix.unavailable` (`InvoicePixUnavailable` `{code, message}` or None): why a note goes without a Pix when the amount is in doubt.
- Service tax profiles carry the INSS withholding of the Simples Nacional Anexo IV (`inssWithholding`, `inssWithholdingService`, `inssWithholdingWaiver`); `Applicability.inssWithholding`.
- `RevenueSummary.proximo_das` (type `RevenueSummaryProximo_das`): the next DAS-MEI of a MEI (`vencimento` YYYY-MM-DD, `competencia` YYYY-MM, `adiado_por` `sábado` | `domingo` | `feriado nacional` | None). Always present; None outside the MEI.

### Changed

- The vendored contract follows the API again (`info.version` 0.7.0, 147 operations): `MunicipalityAgreement` status may be `no_national_issuer` (the municipality is not set up for the national issuers, E0039), and the descriptions of the calculation `pendencias` and of the agreement status were updated. The SDK keeps any status it does not know yet as it came. The contract notes `spec/CHANGELOG.md` and `spec/README.md` were added.

## 0.6.0 (2026-12-03)

Follows the public API contract of `spec/openapi.json` (146 operations; `info.version` 0.6.0).

### Added

- Payment reminder to the customer: `companies.get_payment_reminder|set_payment_reminder` (`GET`/`PUT /companies/{id}/payment-reminder`), type `PaymentReminder`. Errors `ERROR_PAYMENT_REMINDER_DAYS_INVALID` and `ERROR_PAYMENT_REMINDER_REPLY_TO_INVALID`.
- External invoices, read only: `external_invoices.list|iterate|get` (`/external-invoices`, filters `company_id`, `direction`, `year`), type `ExternalInvoice`. Cancelling or replacing one answers `409 ERROR_EXTERNAL_INVOICE_READ_ONLY`.
- `invoices.overview` takes `source` (`arquivix`, `all`, `external`); the answer carries `source` and may list `OverviewExternalItem` lines.
- `companies.revenue_summary` takes `origem` (`todas`, `arquivix`, `externa`); the answer carries `origem` and `faturado_por_origem`.
- Push notices of a signed-in person: `devices.register|remove` (`POST /devices`, `DELETE /devices/{id}`) and `notification_preferences.get|update` (`/notification-preferences`). An API key gets `403 ERROR_USER_REQUIRED`.

- `ExplainedError` (in `explainedError` of a rejected note) carries `tela` (the panel screen where the field is fixed: `nota.cliente`, `nota.servico`, `nota.data`, `empresa`, `empresa.numeracao`, `empresa.certificado` or `null`) and `onde_corrigir` (where to fix it, in plain Portuguese); `acao` may be `falar_com_suporte`.
- `companies.revenue_summary` carries `limite_base` (`producao`): the limit fields count only production notes.

### Docs

- README: "AI agents (MCP)" section with the one-line connection for Claude Code and Cursor, a sample prompt and the link to the prompt recipes.

## 0.5.0 (2026-12-03)

Follows the public API contract of `spec/openapi.json` (138 operations, 51 webhook events; `info.version` 0.5.0).

### Added

- Revenue summary: `excesso` (`ate_20`, `acima_20` or null), `excesso_efeito` and `aviso_ano_anterior` (Portuguese text or null) for a MEI above the limit (LC 123/2006, art. 18-A, §7º); all three are null outside the MEI.
- Pix, static by the company key, with no automatic reconciliation (a note is marked paid by hand): `companies.get_pix_key|set_pix_key|delete_pix_key` (`/companies/{id}/pix-key`), `invoices.pix|mark_paid|unmark_paid` (`GET /invoices/{id}/pix`, `POST` and `DELETE /invoices/{id}/paid`).
- E-mail preferences (`GET`/`PUT /email-preferences`, `dasMeiReminder`): `email_preferences.get|update`.
- Invoice fields: `ExplainedError`, `Pendency`, `viewedAt`, `paidAt`, `counts.viewed|paid` in the generated models.
- Webhook event `nfse.invoice.viewed`.

### Changed

- `service_codes.suggest` is part of the contract now; it is no longer a preview.

## 0.4.0 (2026-12-03)

Follows the public API contract 0.4.0 (`spec/openapi.json`, 129 operations, 50 webhook events).

### Added

- `companies.revenue_summary(company_id, year=None)` (`GET /companies/{id}/revenue-summary`): revenue of the year against the limit of the regime, month by month, with top customers and services.
- NF-e and NFC-e (homologação only for now): `invoices.validate`, `resubmit`, `correct`, `discard`, `sync`, `event_xml`, `numbering`, `number_gaps`, `get_by_external_id`, `create_inutilization`, `list_inutilizations`, `inutilization_xml`; `companies.get_nfe_settings` / `update_nfe_settings`. `invoices.create` and `calculate` take `type: "nfe" | "nfce"` in the body.
- CT-e (homologação only for now): new `cte` namespace with `create`, `list`, `iterate`, `get`, `events`, `readiness`, `resubmit`, `sync`, `cancel`, `correct`, `discard`, `pdf`, `xml`, `event_xml`.
- `dps_sequence.check` / `confirm`, `certificates.procurador`, `integration_operations.list_pending|get|resolve|ignore`.
- New optional filters: `invoices.list(type=, origin=)`, `invoices.pdf(layout=)`, `schedules.list|list_runs(type=)`, `service_favorites.list(kind=)`, `webhooks.deliveries.list(invoice_id=, document_id=, event_type=, status=)`.
- `WEBHOOK_EVENTS` has the 50 events of the contract (`nfe.*`, `nfce.*`, `cte.*`).
- Preview, outside the contract: `service_codes.suggest(q, company_id=None)` for `GET /service-codes/suggest`. The route is not published yet and may answer `404` until it is.
- `README.pt-BR.md`.

### Changed

- Generated models follow the contract: `CustomerAddress` lost `country` and `municipalityCode` and gained `cityCode`, `complement`, `district`, `number`.
- Lint and format fixes from `ruff`.

## 0.3.0

Follows the public API contract 0.3.0 ([openapi.json](https://notas.arquivix.com/openapi.json), 94 operations).

### Breaking

- Plan slugs changed: `developer`, `growth`, `scale` and `volume` are gone; the slugs are `free`, `solo`, `equipe`, `empresa`, `escala`. `CreditPlan.slug` is an open string now.
- `invoices.create()` with `options.type` `SCHEDULE` (and the new `RECURRING`) returns the **schedule** (snake_case fields), not an invoice. Follow it with `schedules.list_runs()`.
- `credits.balance()`: `overageUnits` and `overageAmountCents` removed; `planRemaining` and `avulsoBalance` added, and `balance` includes the loose notes.
- `billing.plan()`: `usage.overage_units` and `usage.overage_amount_cents` removed; `usage.avulso_balance`, `subscription.stripe_portal_available`, `stripe_subscription` and `pix_subscription` added; the 404 of a workspace without a plan has `code == "ERROR_NO_PLAN_ASSIGNED"`.
- The purchase preview is `credits.preview_purchase(units)` (`GET /credits/purchase/preview?units=N`); the old `POST` only answered `410`.
- Invoice and webhook types follow the contract: `documentsReadyAt`, `documentsStatus`, `emailStatus`, `stage`, `lastEmailStatus`, `lastEmailSentAt` (no `documentsReady`/`lastEmail`); 12 webhook event types, with `nfse.invoice.taker_rejected`.
- Webhooks created with a `arquivix_test_` key only see test events and cannot manage live webhooks; destinations on private networks are refused (API behavior, no code change).
- Wire types are now the generated `arquivix_notas.types.models` (re-exported under the old names). `Invoice`, `Company`, `CreditPlan`, `Webhook*` and the billing sections may have more or different keys; check them against the contract.
- Binary downloads (`invoices.pdf()`, `xml()` and the new ones) now return the API error when the status is 4xx/5xx instead of a file holding the error body.

### Added

- Public plan prices without an API key: `plans.list(cycle=...)` (`GET /plans`) and `plans.get(slug, cycle=...)` (`GET /plans/{slug}`), typed as `PlanPrice` (replaces `PlanQuote`).
- 51 operations: `customers.*`, `cnpj.lookup`, `service_favorites.*`, `accountant_package.*`, `invoice_package.*`, `invoices.substitute/overview/review`, `schedules.*`, `imports.*` (multipart upload, template and errors CSV), `fiscal_profiles.*`, `service_tax_profiles.*`, `dps_sequence.*`, `integrations.*`, `integration_connections.*`, `integration_operations.*`, `credits.preview_purchase`, `fiscal_portal.status`.
- `invoices.list(customerTaxId=...)`, `invoices.send_email(email=...)`; `RECURRING` options and `customer.foreign`, `purchaseOrder`, `notes` in the request types.
- `ArquivixApiError.rate_limit` (`X-RateLimit-*`), error `details` as an object or a list, `User-Agent: arquivix-notas-python/<version>`, path segments percent-encoded.
- `spec/openapi.json` (vendored contract), `scripts/gen_models.py` and `test/test_contract_coverage.py` (every `operationId` must have an SDK method).

### Changed

- Contract corrections: `invoice_package.summary()` returns `total` as a decimal string (`"1234.50"`); company, invoice, schedule and webhook fields the API may answer with `null` are `Optional` (`tradeName`, `address*`, `municipalReg`, `defaultServiceCode`, tax rates, `emailStatus`, `lastEmailStatus`, `cancellationReason`, `portalFlag`, and `classification`/`applicability`/`calculation` of `invoices.calculate`); `nfseNumber`, `dpsNumber` and `DpsSequence.lastNumber` are integers; batch error `details` is a list of issues or an object; `stripe_subscription` is a boolean and `pix_subscription` an object or `None`.
- `companies.update()` no longer accepts `taxId`: the CNPJ is immutable.
- `imports.emit()` sends no body when called without params; `invoices.send_email()` already sent none.
- The generator reads `{"enum": [null]}` and `null` enum members as `Optional`.
- CI: Python 3.10 to 3.13, `ruff` lint and format, generated models checked against the spec. The publish workflow also runs `ruff`.
