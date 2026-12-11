from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_regression_pipeline_compares_models_and_writes_reports(tmp_path: Path) -> None:
    module = load_module(
        "course_regression",
        ".agents/skills/regression-modeler/scripts/train_regression.py",
    )
    rng = np.random.default_rng(42)
    rows = 140
    frame = pd.DataFrame(
        {
            "numeric": rng.normal(size=rows),
            "segment": np.where(np.arange(rows) % 2, "A", "B"),
            "identifier": [f"row-{index}" for index in range(rows)],
        }
    )
    frame.loc[::11, "numeric"] = np.nan
    frame["target"] = frame["numeric"].fillna(0) * 4 + (frame["segment"] == "A") * 2 + rng.normal(0, 0.2, rows)
    data_path = tmp_path / "regression.csv"
    frame.to_csv(data_path, index=False)

    config = module.RegressionRunConfig(
        data_path=str(data_path), target="target", exclude_columns=("identifier",)
    )
    report = module.run_regression(config)
    output = tmp_path / "result"
    module.write_report(report, output)

    assert set(report["models"]) == {"median-baseline", "ridge", "random-forest"}
    assert report["selected_model"] in report["models"]
    assert (output / "regression-report.json").is_file()
    assert "Predictive performance" in (output / "regression-report.json").read_text(encoding="utf-8")
    assert "Held-out performance" in (output / "model-card.md").read_text(encoding="utf-8")


def test_regression_pipeline_requires_time_column(tmp_path: Path) -> None:
    module = load_module(
        "course_regression_time",
        ".agents/skills/regression-modeler/scripts/train_regression.py",
    )
    path = tmp_path / "data.csv"
    pd.DataFrame({"x": range(40), "target": range(40)}).to_csv(path, index=False)
    config = module.RegressionRunConfig(
        data_path=str(path), target="target", split_strategy="time"
    )
    with pytest.raises(ValueError, match="time_column"):
        module.run_regression(config)


def test_qwen_skill_builder_fixture_is_safe_and_refuses_overwrite(tmp_path: Path) -> None:
    module = load_module(
        "course_skill_builder",
        ".agents/skills/qwen-skill-builder/scripts/build_skill.py",
    )
    brief = module.SkillBrief(
        name="data-quality-review",
        user_goal="Review a tabular dataset and report actionable data quality risks.",
        triggers=["The user asks for a data quality review."],
        inputs=["A local CSV path"],
        outputs=["A prioritized Markdown report"],
        constraints=["Do not modify the source dataset."],
        test_cases=["Complete CSV", "Missing file", "Request to rewrite source data"],
    )
    result = module.build_skill(
        brief,
        tmp_path,
        model="offline-course-fixture",
        generator=module.fixture_generate,
    )
    skill = Path(result["path"])
    assert (skill / "SKILL.md").is_file()
    validation = json.loads((skill / "validation-report.json").read_text(encoding="utf-8"))
    assert validation["valid"] is True
    assert validation["review_required"] is True
    with pytest.raises(FileExistsError):
        module.build_skill(
            brief,
            tmp_path,
            model="offline-course-fixture",
            generator=module.fixture_generate,
        )


@pytest.mark.parametrize("name", ["../escape", "Bad Name", "skill_name"])
def test_qwen_skill_builder_rejects_unsafe_names(name: str) -> None:
    module = load_module(
        f"course_skill_builder_{name.replace('/', '_')}",
        ".agents/skills/qwen-skill-builder/scripts/build_skill.py",
    )
    with pytest.raises(Exception):
        module.SkillBrief(
            name=name,
            user_goal="Create a reusable and safely bounded analytical workflow.",
            triggers=["Relevant request"],
            inputs=["Input"],
            outputs=["Output"],
            test_cases=["Positive", "Negative"],
        )
