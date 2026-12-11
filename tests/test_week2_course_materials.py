from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_week2_release_and_public_files_exist() -> None:
    release = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
    week = release["weeks"][1]
    assert week["week"] == 2
    assert week["status"] == "released"
    assert week["release_date"] == "2026-12-11"

    groups = [week["slides"], [week["notebook"]], week["lab"], week["extras"]]
    for group in groups:
        for item in group:
            path = item["path"] if isinstance(item, dict) else item
            assert (ROOT / path).exists(), path


def test_week2_notebooks_are_clean_and_valid() -> None:
    notebooks = sorted((ROOT / "notebooks" / "semana-02").glob("*.ipynb"))
    assert len(notebooks) == 2
    for path in notebooks:
        notebook = json.loads(path.read_text(encoding="utf-8"))
        assert notebook["nbformat"] == 4
        assert any(cell["cell_type"] == "markdown" for cell in notebook["cells"])
        assert all(
            not cell.get("outputs")
            for cell in notebook["cells"]
            if cell["cell_type"] == "code"
        )


def test_week2_slides_follow_course_contract() -> None:
    slides = sorted((ROOT / "slides" / "semana-02").glob("*.qmd"))
    assert len(slides) == 2
    for path in slides:
        source = path.read_text(encoding="utf-8")
        assert "theme: simple" in source
        assert "css: ../../assets/styles/course.css" in source
        assert "chalkboard: true" in source
        assert "title-slide: false" in source
        assert "180 minutos" in source


def test_regression_datasets_have_expected_targets() -> None:
    data_dir = ROOT / "data" / "session3" / "regression"
    cases = {
        "auto-mpg.csv": ("mpg", 390),
        "concrete-strength.csv": ("strength", 1000),
        "bike-sharing-day.csv": ("cnt", 700),
    }
    for filename, (target, minimum_rows) in cases.items():
        frame = pd.read_csv(data_dir / filename)
        assert target in frame.columns
        assert len(frame) >= minimum_rows


def test_public_homepage_links_sessions_3_and_4() -> None:
    homepage = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    assert 'id="panel-s3"' in homepage
    assert 'id="panel-s4"' in homepage
    assert "regression-modeler.zip" in homepage
    assert "qwen-skill-builder.zip" in homepage
