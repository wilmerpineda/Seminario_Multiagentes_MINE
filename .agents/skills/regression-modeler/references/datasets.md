# Course regression datasets

## Auto MPG

- Target: `mpg`.
- Exclude `car_name`; it behaves as an identifier.
- Use a random split.
- `horsepower` contains missing values and exercises numeric imputation.
- Source: UCI Machine Learning Repository, DOI `10.24432/C5859H`, CC BY 4.0.

## Concrete compressive strength

- Target: `strength`.
- Use a random split.
- All predictors are numeric and the response is nonlinear.
- Source: UCI Machine Learning Repository, DOI `10.24432/C5PK67`, CC BY 4.0.

## Bike sharing daily

- Target: `cnt`.
- Exclude `instant`, `casual`, and `registered`; the latter two add up to the target and cause leakage.
- Use a chronological split with `dteday` as the time column.
- Source: UCI Machine Learning Repository, DOI `10.24432/C5W894`, CC BY 4.0.
