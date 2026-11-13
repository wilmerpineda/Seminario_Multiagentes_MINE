from __future__ import annotations

import platform
import subprocess
import sys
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
    try:
        ollama_status = subprocess.run(
            ["ollama", "list"], capture_output=True, text=True, check=False
        ).returncode
    except FileNotFoundError:
        ollama_status = 127

    print(f"Python: {platform.python_version()}")
    print(f"Pandas: {pd.__version__}")
    print(f"Pydantic: {pydantic.__version__}")
    print(f"Backend offline: {len(response.content)} caracteres")
    print(f"Ollama disponible: {'sí' if ollama_status == 0 else 'no'}")


if __name__ == "__main__":
    main()
