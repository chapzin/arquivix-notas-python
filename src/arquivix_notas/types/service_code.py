"""Preview: ``GET /service-codes/suggest`` is not in the published contract yet.

The shape follows the API code and may change before it is published.
"""

from __future__ import annotations

from typing import List, Literal, Optional, TypedDict


class ServiceCodeCandidate(TypedDict):
    cTribNac: str
    item_lc116: str
    descricao: str
    motivo: str
    confianca: Literal["alta", "media", "baixa"]


class ServiceCodeMeiWarning(TypedDict):
    ocupacao: str
    mensagem: str
    fonte: str


class ServiceCodeSuggestion(TypedDict):
    candidatos: List[ServiceCodeCandidate]
    aviso_mei: Optional[ServiceCodeMeiWarning]
