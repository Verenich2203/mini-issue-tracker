"""Провайдери тексту для рекомендацій. Провайдер бачить лише переданий prompt."""

from collections import deque
from typing import Protocol


class ProviderUnavailable(Exception):
    """Сервіс моделі недоступний."""


class TextProvider(Protocol):
    def generate(self, prompt: str) -> str: ...


class MockLLM:
    """Тестовий двійник: черга заданих відповідей або винятків."""

    def __init__(self, *responses: str | Exception) -> None:
        self.responses = deque(responses)
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self.responses:
            raise AssertionError("Незапланований виклик провайдера")
        response = self.responses.popleft()
        if isinstance(response, Exception):
            raise response
        return response
