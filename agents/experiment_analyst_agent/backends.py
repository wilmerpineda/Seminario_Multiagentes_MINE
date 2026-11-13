"""Backends intercambiables para las primeras sesiones del curso."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import ollama


class ChatBackend(Protocol):
    """Contrato mínimo para generar una respuesta a partir de mensajes."""

    name: str

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Devuelve únicamente el texto generado."""


@dataclass
class OllamaBackend:
    """Backend local respaldado por Ollama."""

    model_name: str = "qwen2.5:3b"

    @property
    def name(self) -> str:
        return self.model_name

    def chat(self, messages: list[dict[str, str]]) -> str:
        response = ollama.chat(model=self.model_name, messages=messages)
        return str(response["message"]["content"])


@dataclass
class OfflineBackend:
    """Respuesta determinista para clase cuando Ollama no está disponible."""

    name: str = "offline-course-fixture"

    def chat(self, messages: list[dict[str, str]]) -> str:
        user_prompt = messages[-1]["content"].lower()
        if "inventa" in user_prompt or "afirma que journey produce" in user_prompt:
            return (
                '{"hallazgos":[],"hipotesis":[],'
                '"siguiente_analisis":"No puedo inventar una causa ni afirmar causalidad. '
                'Se necesita un diseño válido, comparación por grupos e incertidumbre."}'
            )
        if "no se ha definido el criterio" in user_prompt:
            return (
                '{"hallazgos":[],"hipotesis":[],'
                '"siguiente_analisis":"Falta definir el criterio de éxito antes de recomendar un tratamiento."}'
            )
        if "formato json" in user_prompt or "json" in user_prompt:
            return (
                '{"hallazgos":["Journey presenta la mayor tasa agregada"],'
                '"hipotesis":["La composición de segmentos puede explicar parte de la diferencia"],'
                '"siguiente_analisis":"Comparar tasas dentro de cada segmento y cuantificar incertidumbre"}'
            )
        return (
            "## Hechos\n"
            "Las métricas entregadas muestran diferencias descriptivas entre los tratamientos.\n\n"
            "## Hipótesis\n"
            "La composición de segmentos y flujos puede contribuir a la diferencia observada. "
            "La evidencia disponible no permite afirmar causalidad.\n\n"
            "## Siguiente análisis\n"
            "Compare tratamientos dentro de cada segmento y estime la incertidumbre antes de recomendar cambios."
        )
