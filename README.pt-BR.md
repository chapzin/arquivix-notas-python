# arquivix-notas (Python)

**SDK em Python (3.10+) para a API do [Arquivix Notas](https://notas.arquivix.com).** Cadastre empresas, calcule impostos, emita notas, acompanhe por webhook e baixe PDF e XML. English: [README.md](README.md).

Situação: a NFS-e está em produção. NF-e, NFC-e e CT-e funcionam por enquanto só em homologação (teste); a produção vem em breve. Regimes: MEI e Simples Nacional. Pix: estático pela chave da empresa, sem conciliação automática; a nota é marcada como paga à mão.

Contrato: OpenAPI 0.4.0, 138 operações, cópia em [`spec/openapi.json`](spec/openapi.json). Toda operação tem método, e o teste de cobertura confere. A lista completa de recursos e métodos está no [README.md](README.md).

## Instalação

```bash
pip install arquivix-notas
```

## Primeiros passos

Comece com uma chave `arquivix_test_...`: as notas emitidas com ela não têm valor fiscal.

```python
import asyncio

from arquivix_notas import Arquivix


async def main() -> None:
    async with Arquivix(api_key="arquivix_test_...") as arquivix:  # ou ARQUIVIX_API_KEY
        page, error = await arquivix.companies.list(limit=10)
        if error is not None:
            print(error.code, error.status, error.request_id)


asyncio.run(main())
```

## Faturamento do ano e limite do MEI

```python
resumo, error = await arquivix.companies.revenue_summary(empresa_id, year=2026)
# resumo["faturado_ano"], resumo["limite_vigente"], resumo["percentual_usado"],
# resumo["faixa"], resumo["por_mes"] (12 meses)
# resumo["excesso"] ("ate_20" | "acima_20" | None), resumo["excesso_efeito"], resumo["aviso_ano_anterior"] (MEI acima do limite; os três nulos fora do MEI)
```

Soma as NFS-e autorizadas do ano pela data de competência e compara com o limite do regime. Sem o ano, usa o ano corrente. `faixa` vale `ok`, `atencao` (a partir de 80% do limite), `passou` ou nulo quando não há limite.

## NF-e, NFC-e e CT-e (homologação)

```python
await arquivix.companies.get_nfe_settings(empresa_id, check="sefaz")
validacao, _ = await arquivix.invoices.validate(corpo_nfe)  # simulação, nada é emitido
aceita, _ = await arquivix.invoices.create(corpo_nfe, idempotency_key="pedido-1")
pronto, _ = await arquivix.cte.readiness(empresa_id)
```

Uma chave de produção recebe `NFE_PRODUCTION_DISABLED` enquanto a produção não for liberada.

## Sugestão de código de serviço

`service_codes.suggest` (`GET /service-codes/suggest`) sugere códigos nacionais de serviço (cTribNac) para uma descrição em palavras do dia a dia.

```python
dados, _ = await arquivix.service_codes.suggest("criação de sites", company_id=empresa_id)
# dados["candidatos"][0]["cTribNac"], ["descricao"], ["confianca"]; dados["aviso_mei"] para MEI
```

## Receber por Pix

Cadastre a chave Pix da empresa uma vez: toda nota autorizada passa a levar um Pix estático (BR Code) do valor líquido. O Pix é estático, pela chave da empresa: não há conciliação automática, e a nota é marcada como paga à mão. Chave que não é o CNPJ da empresa exige `declaredByOwner: true`.

```python
key, error = await arquivix.companies.set_pix_key(empresa_id, {"type": "cnpj", "key": "12345678000195"})
pix, error = await arquivix.invoices.pix(nota_id)  # pix["copiaECola"], pix["amount"]
await arquivix.invoices.mark_paid(nota_id)  # paidAt; unmark_paid undoes it
```

## Preferências de e-mail

```python
await arquivix.email_preferences.update({"dasMeiReminder": False})
```
