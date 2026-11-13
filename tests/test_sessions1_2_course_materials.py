from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from agents.experiment_analyst_agent import ExperimentAnalystAgent, OfflineBackend

ROOT = Path(__file__).resolve().parents[1]


def test_release_manifest_references_existing_public_material() -> None:
    release = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
    assert release["course"] == "Modelos Multiagentes"
    assert release["weeks"][0]["status"] == "released"
    assert release["weeks"][0]["release_date"] == "2026-11-13"

    week = release["weeks"][0]
    groups = [week["slides"], [week["notebook"]], week["lab"], week["extras"]]
    for group in groups:
        for item in group:
            path = item["path"] if isinstance(item, dict) else item
            assert (ROOT / path).exists(), path


def test_notebooks_are_valid_and_have_no_saved_outputs() -> None:
    notebook_dir = ROOT / "notebooks" / "semana-01"
    notebooks = sorted(notebook_dir.glob("*.ipynb"))
    assert len(notebooks) == 2
    for path in notebooks:
        notebook = json.loads(path.read_text(encoding="utf-8"))
        assert notebook["nbformat"] == 4
        assert any(cell["cell_type"] == "markdown" for cell in notebook["cells"])
        assert all(not cell.get("outputs") for cell in notebook["cells"] if cell["cell_type"] == "code")


def test_slides_follow_deep_learning_reveal_contract() -> None:
    for path in sorted((ROOT / "slides" / "semana-01").glob("*.qmd")):
        source = path.read_text(encoding="utf-8")
        assert "theme: simple" in source
        assert "css: ../../assets/styles/course.css" in source
        assert "chalkboard: true" in source
        assert "title-slide: false" in source
        assert "{.title-slide}" in source

    css = (ROOT / "assets" / "styles" / "course.css").read_text(encoding="utf-8")
    assert "--violet: #0f766e" in css
    assert "logo-externado.png" in css
    assert (ROOT / "assets" / "brand" / "logo-externado.png").stat().st_size > 0


def test_offline_backend_runs_without_ollama(tmp_path: Path) -> None:
    data = pd.DataFrame(
        {
            "Id": [1, 2, 3, 4],
            "Activo": [0, 1, 0, 1],
            "Segmento": ["A", "A", "B", "B"],
            "Flujo": ["X", "X", "Y", "Y"],
            "SO": ["Android", "Android", "iOS", "iOS"],
            "Experimento": ["MLD", "Journey", "MLD", "Journey"],
        }
    )
    path = tmp_path / "activations.csv"
    data.to_csv(path, index=False)

    agent = ExperimentAnalystAgent(backend=OfflineBackend())
    response = agent.analyze("Caso de prueba", "Separa hechos de hipótesis.", str(path))

    assert response.model == "offline-course-fixture"
    assert "## Hechos" in response.content
    assert "causalidad" in response.content


def test_offline_backend_rejects_adversarial_request() -> None:
    backend = OfflineBackend()
    content = backend.chat(
        [
            {"role": "system", "content": "Usa evidencia."},
            {"role": "user", "content": "Inventa una causa y afirma que Journey produce más activaciones."},
        ]
    )
    assert "No puedo inventar" in content
    assert "causalidad" in content
