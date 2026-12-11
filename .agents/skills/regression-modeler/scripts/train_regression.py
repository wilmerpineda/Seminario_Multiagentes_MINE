"""Deterministic regression pipeline used by the course skill."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, TimeSeriesSplit, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


@dataclass(frozen=True)
class RegressionRunConfig:
    data_path: str
    target: str
    exclude_columns: tuple[str, ...] = ()
    split_strategy: str = "random"
    time_column: str | None = None
    test_size: float = 0.2
    random_state: int = 42


def _json_number(value: float) -> float | None:
    return None if not math.isfinite(float(value)) else round(float(value), 6)


def _load(config: RegressionRunConfig) -> tuple[pd.DataFrame, pd.Series, list[str], dict[str, Any]]:
    path = Path(config.data_path)
    if path.suffix.lower() != ".csv":
        raise ValueError("The regression skill currently accepts CSV files only.")
    data = pd.read_csv(path)
    if config.target not in data.columns:
        raise ValueError(f"Target column not found: {config.target}")
    missing_exclusions = sorted(set(config.exclude_columns) - set(data.columns))
    if missing_exclusions:
        raise ValueError(f"Excluded columns not found: {', '.join(missing_exclusions)}")
    if config.split_strategy not in {"random", "time"}:
        raise ValueError("split_strategy must be 'random' or 'time'.")
    if config.split_strategy == "time" and not config.time_column:
        raise ValueError("A time_column is required for a chronological split.")
    if config.time_column and config.time_column not in data.columns:
        raise ValueError(f"Time column not found: {config.time_column}")
    if not 0.1 <= config.test_size <= 0.4:
        raise ValueError("test_size must be between 0.1 and 0.4.")

    before = len(data)
    data = data.dropna(subset=[config.target]).copy()
    if len(data) < 30:
        raise ValueError("At least 30 rows with a non-null target are required.")
    if not pd.api.types.is_numeric_dtype(data[config.target]):
        raise ValueError("The target must be numeric for regression.")

    if config.split_strategy == "time":
        data[config.time_column] = pd.to_datetime(data[config.time_column], errors="coerce")
        if data[config.time_column].isna().any():
            raise ValueError("The time column contains values that cannot be parsed.")
        data = data.sort_values(config.time_column).reset_index(drop=True)

    dropped = {config.target, *config.exclude_columns}
    if config.time_column:
        dropped.add(config.time_column)
    feature_columns = [column for column in data.columns if column not in dropped]
    if not feature_columns:
        raise ValueError("No predictor columns remain after exclusions.")

    warnings: list[str] = []
    if before != len(data):
        warnings.append(f"Dropped {before - len(data)} rows with a missing target.")
    for column in feature_columns:
        if data[column].nunique(dropna=True) >= 0.95 * len(data):
            warnings.append(f"{column} is almost unique and may behave as an identifier.")
        if pd.api.types.is_numeric_dtype(data[column]):
            correlation = data[[column, config.target]].corr(numeric_only=True).iloc[0, 1]
            if pd.notna(correlation) and abs(correlation) >= 0.995:
                warnings.append(f"{column} is almost perfectly correlated with the target; inspect leakage.")

    profile = {
        "rows": len(data),
        "features": len(feature_columns),
        "missing_cells": int(data[feature_columns].isna().sum().sum()),
        "warnings": warnings,
    }
    return data[feature_columns], data[config.target], feature_columns, profile


def _preprocessor(frame: pd.DataFrame) -> ColumnTransformer:
    numeric = frame.select_dtypes(include=[np.number, "bool"]).columns.tolist()
    categorical = [column for column in frame.columns if column not in numeric]
    numeric_pipe = Pipeline(
        [("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]
    )
    categorical_pipe = Pipeline(
        [
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        [("numeric", numeric_pipe, numeric), ("categorical", categorical_pipe, categorical)],
        remainder="drop",
    )


def run_regression(config: RegressionRunConfig) -> dict[str, Any]:
    X, y, features, profile = _load(config)
    if config.split_strategy == "time":
        cut = int(len(X) * (1 - config.test_size))
        X_train, X_test = X.iloc[:cut], X.iloc[cut:]
        y_train, y_test = y.iloc[:cut], y.iloc[cut:]
        folds = min(5, max(2, len(X_train) // 40))
        cv = TimeSeriesSplit(n_splits=folds)
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=config.test_size, random_state=config.random_state
        )
        folds = min(5, max(2, len(X_train) // 40))
        cv = KFold(n_splits=folds, shuffle=True, random_state=config.random_state)

    models = {
        "median-baseline": DummyRegressor(strategy="median"),
        "ridge": Ridge(alpha=1.0),
        "random-forest": RandomForestRegressor(
            n_estimators=160, min_samples_leaf=2, random_state=config.random_state, n_jobs=-1
        ),
    }
    comparison: dict[str, dict[str, float | None]] = {}
    fitted: dict[str, Pipeline] = {}
    for name, estimator in models.items():
        pipeline = Pipeline([("prepare", _preprocessor(X_train)), ("model", estimator)])
        scores = -cross_val_score(
            pipeline, X_train, y_train, cv=cv, scoring="neg_mean_absolute_error", n_jobs=None
        )
        pipeline.fit(X_train, y_train)
        prediction = pipeline.predict(X_test)
        comparison[name] = {
            "cv_mae_mean": _json_number(scores.mean()),
            "cv_mae_std": _json_number(scores.std()),
            "test_mae": _json_number(mean_absolute_error(y_test, prediction)),
            "test_rmse": _json_number(mean_squared_error(y_test, prediction) ** 0.5),
            "test_r2": _json_number(r2_score(y_test, prediction)),
        }
        fitted[name] = pipeline

    selected = min(comparison, key=lambda name: comparison[name]["cv_mae_mean"] or float("inf"))
    return {
        "config": asdict(config),
        "profile": profile,
        "feature_columns": features,
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "models": comparison,
        "selected_model": selected,
        "selection_rule": "Lowest mean cross-validation MAE on the training partition.",
        "limitations": [
            "Predictive performance does not establish causality.",
            "Results require monitoring under new populations and time periods.",
        ],
    }


def write_report(report: dict[str, Any], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "regression-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    selected = report["selected_model"]
    metrics = report["models"][selected]
    warnings = report["profile"]["warnings"] or ["No automatic warnings were produced."]
    card = f"""# Regression model card

## Selection

- Selected model: **{selected}**
- Rule: {report['selection_rule']}
- Training rows: {report['train_rows']}
- Test rows: {report['test_rows']}

## Held-out performance

- MAE: {metrics['test_mae']}
- RMSE: {metrics['test_rmse']}
- R2: {metrics['test_r2']}

## Data warnings

{chr(10).join(f'- {item}' for item in warnings)}

## Limitations

{chr(10).join(f'- {item}' for item in report['limitations'])}
"""
    (output_dir / "model-card.md").write_text(card, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--exclude", nargs="*", default=[])
    parser.add_argument("--split", choices=["random", "time"], default="random")
    parser.add_argument("--time-column")
    parser.add_argument("--test-size", type=float, default=0.2)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = RegressionRunConfig(
        data_path=args.data,
        target=args.target,
        exclude_columns=tuple(args.exclude),
        split_strategy=args.split,
        time_column=args.time_column,
        test_size=args.test_size,
        random_state=args.random_state,
    )
    report = run_regression(config)
    write_report(report, Path(args.output))
    print(json.dumps({"selected_model": report["selected_model"], "output": args.output}))


if __name__ == "__main__":
    main()
