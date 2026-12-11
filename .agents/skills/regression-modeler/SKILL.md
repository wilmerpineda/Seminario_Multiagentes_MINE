---
name: regression-modeler
description: Build and compare supervised regression models from a local CSV when the user provides a continuous target and needs reproducible metrics, diagnostics, and a short model card. Do not use for classification, causal inference, or unsupported deployment claims.
---

# Regression modeler

Use the bundled script for deterministic data preparation, model comparison, and reporting. Keep business interpretation separate from measured predictive performance.

## Workflow

1. Confirm the CSV path, continuous target, columns that must be excluded, and whether the split is random or chronological.
2. For the three course datasets, read [references/datasets.md](references/datasets.md) before choosing exclusions or split strategy.
3. Run `scripts/train_regression.py` with an explicit output directory.
4. Inspect `regression-report.json` and `model-card.md` before summarizing results.
5. Report data warnings, cross-validation MAE, held-out MAE/RMSE/R2, and the selected model. Do not imply causality.

## Command

```powershell
python .agents/skills/regression-modeler/scripts/train_regression.py `
  --data data/session3/regression/auto-mpg.csv `
  --target mpg `
  --exclude car_name `
  --output artifacts/auto-mpg
```

Use `--split time --time-column dteday` for time-ordered data. Exclude identifiers and any feature derived from the target. If the target, time column, or requested exclusions are missing, stop and explain the validation error rather than guessing.

## Boundaries

- The script compares a median baseline, Ridge regression, and a random forest.
- Model selection uses cross-validation on the training partition; the test partition is only for final reporting.
- A good score is not evidence of fairness, causal effect, production readiness, or future stability.
- Do not silently remove suspicious features. Surface warnings and request a decision when exclusions are unclear.
