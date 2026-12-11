"""Normalize the downloaded UCI regression datasets for the course."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extracted", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    auto_columns = [
        "mpg",
        "cylinders",
        "displacement",
        "horsepower",
        "weight",
        "acceleration",
        "model_year",
        "origin",
        "car_name",
    ]
    auto = pd.read_csv(
        args.extracted / "auto-mpg" / "auto-mpg.data",
        sep=r"\s+",
        names=auto_columns,
        na_values="?",
        quotechar='"',
    )
    auto.to_csv(args.output / "auto-mpg.csv", index=False)

    concrete_path = args.output / "concrete-strength.csv"
    concrete = pd.read_csv(concrete_path, sep=";", decimal=",")
    concrete.columns = [
        "cement",
        "blast_furnace_slag",
        "fly_ash",
        "water",
        "superplasticizer",
        "coarse_aggregate",
        "fine_aggregate",
        "age_days",
        "strength",
    ]
    concrete.to_csv(concrete_path, index=False)


if __name__ == "__main__":
    main()
