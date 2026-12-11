from __future__ import annotations

import platform
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


def main() -> None:
    if not ((3, 11) <= sys.version_info[:2] < (3, 15)):
        raise SystemExit(f"Se requiere Python 3.11 a 3.14; se encontró {platform.python_version()}")

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))

    import pandas as pd
    import pydantic

    from agents.experiment_analyst_agent import ExperimentAnalystAgent, OfflineBackend

    data_path = root / "data" / "data_activations.csv"
    agent = ExperimentAnalystAgent(backend=OfflineBackend())
    response = agent.analyze("Prueba de entorno", "Separa hechos de hipótesis.", str(data_path))
    ollama_models: list[str] = []
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as http_response:
            payload = json.load(http_response)
            ollama_models = [model["name"] for model in payload.get("models", [])]
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        pass

    print(f"Python: {platform.python_version()}")
    print(f"Pandas: {pd.__version__}")
    print(f"Pydantic: {pydantic.__version__}")
    print(f"Backend offline: {len(response.content)} caracteres")
    print(f"Ollama disponible: {'sí' if ollama_models else 'no'}")
    print(f"Modelos Ollama: {', '.join(ollama_models) if ollama_models else 'ninguno visible'}")
    print(f"Qwen para la sesión 4: {'listo' if 'qwen3:1.7b' in ollama_models else 'no disponible'}")


if __name__ == "__main__":
    main()
