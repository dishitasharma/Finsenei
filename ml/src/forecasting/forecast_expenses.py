
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import TimeSeriesSplit


FEATURE_COLUMNS = [
    "month_number",
    "lag_1",
    "lag_2",
    "rolling_mean_3"
]


def prepare_monthly_data(df):
    required = {"amount", "transaction_date", "type"}

    if not required.issubset(df.columns):
        raise ValueError(
            "Data must contain amount, transaction_date and type."
        )

    data = df.copy()

    data["amount"] = pd.to_numeric(
        data["amount"], errors="coerce"
    )
    data["transaction_date"] = pd.to_datetime(
        data["transaction_date"], errors="coerce"
    )

    data = data.dropna(
        subset=["amount", "transaction_date", "type"]
    )

    expenses = data[
        data["type"].astype(str).str.lower() == "expense"
    ].copy()

    expenses = expenses[expenses["amount"] > 0]

    if expenses.empty:
        raise ValueError("No valid expense transactions found.")

    expenses["month"] = (
        expenses["transaction_date"].dt.to_period("M")
    )

    monthly = (
        expenses.groupby("month")["amount"]
        .sum()
        .sort_index()
        .reset_index()
    )

    # Include missing calendar months as zero-spend months.
    full_months = pd.period_range(
        monthly["month"].min(),
        monthly["month"].max(),
        freq="M"
    )

    monthly = (
        monthly.set_index("month")
        .reindex(full_months, fill_value=0)
        .rename_axis("month")
        .reset_index()
    )

    monthly["amount"] = monthly["amount"].astype(float)
    monthly["month_number"] = np.arange(len(monthly))

    return monthly


def create_features(monthly):
    data = monthly.copy()

    data["lag_1"] = data["amount"].shift(1)
    data["lag_2"] = data["amount"].shift(2)
    data["rolling_mean_3"] = (
        data["amount"].shift(1).rolling(3).mean()
    )

    return data.dropna().copy()


def build_model():
    return RandomForestRegressor(
        n_estimators=200,
        max_depth=5,
        min_samples_leaf=2,
        random_state=42
    )


def backtest_forecaster(monthly):
    training_data = create_features(monthly)

    if len(training_data) < 6:
        raise ValueError(
            "At least 9 months of history are required "
            "for a meaningful backtest."
        )

    X = training_data[FEATURE_COLUMNS]
    y = training_data["amount"]

    splitter = TimeSeriesSplit(n_splits=3)

    model_errors = []
    baseline_errors = []

    for train_indices, test_indices in splitter.split(X):
        X_train = X.iloc[train_indices]
        X_test = X.iloc[test_indices]

        y_train = y.iloc[train_indices]
        y_test = y.iloc[test_indices]

        model = build_model()
        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        model_errors.extend(
            np.abs(y_test.to_numpy() - predictions).tolist()
        )

        # Baseline: predict the previous month's expense total.
        baseline_predictions = X_test["lag_1"].to_numpy()

        baseline_errors.extend(
            np.abs(
                y_test.to_numpy() - baseline_predictions
            ).tolist()
        )

    model_mae = float(np.mean(model_errors))
    baseline_mae = float(np.mean(baseline_errors))

    return {
        "model_mae": round(model_mae, 2),
        "baseline_mae": round(baseline_mae, 2),
        "beats_baseline": model_mae < baseline_mae
    }


def forecast_expenses(df, forecast_months=3):
    if not 1 <= forecast_months <= 12:
        raise ValueError(
            "forecast_months must be between 1 and 12."
        )

    monthly = prepare_monthly_data(df)

    if len(monthly) < 9:
        raise ValueError(
            "At least 9 months of expense history are required."
        )

    evaluation = backtest_forecaster(monthly)

    training_data = create_features(monthly)

    X = training_data[FEATURE_COLUMNS]
    y = training_data["amount"]

    model = build_model()
    model.fit(X, y)

    
    history = monthly["amount"].tolist()
    next_month_number = int(monthly["month_number"].iloc[-1]) + 1
    next_forecast_period = monthly["month"].iloc[-1] + 1

    use_random_forest = evaluation["beats_baseline"]

    predictions = []

    for _ in range(forecast_months):
        if use_random_forest:
            features = pd.DataFrame([{
                "month_number": next_month_number,
                "lag_1": history[-1],
                "lag_2": history[-2],
                "rolling_mean_3": float(np.mean(history[-3:]))
            }])

            predicted_amount = float(
                model.predict(features[FEATURE_COLUMNS])[0]
            )

            method = "RandomForestRegressor"
        else:
            predicted_amount = float(history[-1])
            method = "LastMonthBaseline"

        predicted_amount = max(0.0, predicted_amount)

        predictions.append({
            "forecast_month": str(next_forecast_period),
            "predicted_expenses": round(predicted_amount, 2),
            "method": method
        })

        history.append(predicted_amount)
        next_month_number += 1
        next_forecast_period += 1

    return {
        "historical_months": len(monthly),
        "forecast_months": forecast_months,
        "predictions": predictions,
        "evaluation": evaluation,
        "selected_method": (
            "RandomForestRegressor"
            if use_random_forest
            else "LastMonthBaseline"
        )
    }



if __name__ == "__main__":
    sample_data = pd.DataFrame({
        "amount": [
            12000, 15000, 14000, 16000, 15500, 17000,
            16500, 18000, 17500, 19000, 18500, 20000
        ],
        "type": ["expense"] * 12,
        "transaction_date": pd.date_range(
            start="2025-01-01",
            periods=12,
            freq="MS"
        )
    })

    print(forecast_expenses(sample_data))
