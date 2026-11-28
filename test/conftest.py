"""Shared fixtures and helpers for the arquivix-notas test suite."""

from __future__ import annotations

from typing import Any, AsyncIterator, List

import pytest

from arquivix_notas import Arquivix

API_KEY = "arquivix_test_0123456789abcdef0123456789abcdef01234567"
BASE_URL = "https://api.notas.arquivix.com"


@pytest.fixture
def arquivix() -> Arquivix:
    return Arquivix(api_key=API_KEY, base_url=BASE_URL)


async def collect(iterator: AsyncIterator[Any]) -> List[Any]:
    """Drain an async generator into a list."""
    return [item async for item in iterator]
