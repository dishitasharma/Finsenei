
import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest


MIN_CATEGORY_HISTORY = 5
MIN_ISOLATION_FOREST_HISTORY = 20
ROBUST_Z_THRESHOLD = 3.5
IF_SUPPORTING_Z_THRESHOLD = 2.5


def validate_transactions(df):
    required = {"amount", "transaction_date"}

    if not required.issubset(df.columns):
        raise ValueError(
            "Data must contain amount and transaction_date."
        )

    data = df.copy()

    data["amount"] = pd.to_numeric(
        data["amount"], errors="coerce"
    )

    data["transaction_date"] = pd.to_datetime(
        data["transaction_date"], errors="coerce"
    )

    data = data.dropna(
        subset=["amount", "transaction_date"]
    )

    data = data[data["amount"] > 0].copy()

    if "category" not in data.columns:
        data["category"] = "Uncategorized"

    data["category"] = (
        data["category"]
        .fillna("Uncategorized")
        .astype(str)
        .str.strip()
        .replace("", "Uncategorized")
    )

    if len(data) < 20:
        raise ValueError(
            "At least 20 valid transactions are required."
        )

    return data


def calculate_category_baseline(amounts):
    """
    Calculate robust category-level statistics.

    Median and MAD are less affected by unusually large
    transactions than mean and standard deviation.
    """
    median = float(amounts.median())

    absolute_deviations = (amounts - median).abs()
    mad = float(absolute_deviations.median())

    q1 = float(amounts.quantile(0.25))
    q3 = float(amounts.quantile(0.75))
    iqr = q3 - q1

    return {
        "median": median,
        "mad": mad,
        "q1": q1,
        "q3": q3,
        "iqr": iqr
    }


def calculate_robust_z_score(amount, baseline):
    """
    Calculate a robust z-score using MAD.

    Fall back to IQR when MAD is zero.
    """
    median = baseline["median"]
    mad = baseline["mad"]

    if mad > 0:
        return 0.6745 * (amount - median) / mad

    iqr = baseline["iqr"]

    if iqr > 0:
        return (amount - median) / (iqr / 1.349)

    # When nearly all category transactions have the same
    # amount, compare against that stable baseline.
    if median > 0:
        if amount > median:
            return (amount - median) / median

    return 0.0


def run_category_isolation_forest(amounts, contamination):
    """
    Use Isolation Forest as a supporting signal for categories
    with sufficient transaction history.

    It is not used alone to flag an anomaly.
    """
    values = np.log1p(
        amounts.to_numpy(dtype=float)
    ).reshape(-1, 1)

    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        random_state=42
    )

    predictions = model.fit_predict(values)
    scores = model.decision_function(values)

    return predictions == -1, scores


def detect_anomalies(df, contamination=0.05):
    if not 0 < contamination < 0.5:
        raise ValueError(
            "Contamination must be greater than 0 and less than 0.5."
        )

    data = validate_transactions(df)

    results = data.copy()

    results["is_anomaly"] = False
    results["anomaly_score"] = 0.0
    results["risk_level"] = "Normal"
    results["anomaly_reason"] = (
        "Transaction is within the expected category range."
    )
    results["category_transaction_count"] = 0
    results["category_median_amount"] = 0.0
    results["robust_z_score"] = 0.0

    # Analyze each category independently.
    for category, group in data.groupby("category"):
        indices = group.index
        amounts = group["amount"].astype(float)

        category_count = len(group)

        results.loc[
            indices, "category_transaction_count"
        ] = category_count

        if category_count < MIN_CATEGORY_HISTORY:
            results.loc[
                indices, "anomaly_reason"
            ] = (
                "Not enough transaction history in this category "
                "to establish a reliable baseline."
            )
            continue

        baseline = calculate_category_baseline(amounts)

        results.loc[
            indices, "category_median_amount"
        ] = round(baseline["median"], 2)

        robust_scores = amounts.apply(
            lambda amount: calculate_robust_z_score(
                amount, baseline
            )
        )

        results.loc[
            indices, "robust_z_score"
        ] = robust_scores.round(4)

        # Isolation Forest is only a supporting signal.
        if category_count >= MIN_ISOLATION_FOREST_HISTORY:
            if_flags, if_scores = run_category_isolation_forest(
                amounts,
                contamination
            )
        else:
            if_flags = np.zeros(category_count, dtype=bool)
            if_scores = np.zeros(category_count, dtype=float)

        for position, index in enumerate(indices):
            amount = float(amounts.loc[index])
            robust_score = float(robust_scores.loc[index])

            is_robust_outlier = (
                robust_score >= ROBUST_Z_THRESHOLD
            )

            is_supported_outlier = (
                bool(if_flags[position])
                and robust_score >= IF_SUPPORTING_Z_THRESHOLD
            )

            is_anomaly = (
                is_robust_outlier or is_supported_outlier
            )

            # Positive severity score: larger means more unusual.
            severity = max(0.0, robust_score)

            if is_anomaly:
                reason = (
                    f"₹{amount:,.2f} is unusually high for "
                    f"{category}. The category median is "
                    f"₹{baseline['median']:,.2f}."
                )

                if is_supported_outlier and not is_robust_outlier:
                    reason += (
                        " Isolation Forest also identified "
                        "this transaction as unusual."
                    )

                risk_level = (
                    "High" if robust_score >= 5.0 else "Review"
                )
            else:
                reason = (
                    f"Transaction is within the expected range "
                    f"for {category}."
                )
                risk_level = "Normal"

            results.at[index, "is_anomaly"] = is_anomaly
            results.at[index, "anomaly_score"] = round(
                severity, 4
            )
            results.at[index, "risk_level"] = risk_level
            results.at[index, "anomaly_reason"] = reason

    results["is_anomaly"] = results["is_anomaly"].astype(bool)

    return results



if __name__ == "__main__":
    shopping_amounts = [
        120, 250, 180, 300, 220,
        150, 275, 190, 210, 230,
        160, 280, 200, 240, 170,
        260, 195, 215, 185, 125,
        50000
    ]

    rent_amounts = [
        14000, 14200, 14100, 14300, 13900,
        14050, 14150, 14250, 14000, 14100
    ]

    amounts = shopping_amounts + rent_amounts

    sample_data = pd.DataFrame({
        "amount": amounts,
        "transaction_date": pd.date_range(
            start="2026-01-01",
            periods=len(amounts),
            freq="D"
        ),
        "category": (
            ["Shopping"] * len(shopping_amounts)
            + ["Rent & Housing"] * len(rent_amounts)
        )
    })

    results = detect_anomalies(sample_data)

    print(
        results[[
            "amount",
            "category",
            "is_anomaly",
            "anomaly_score",
            "risk_level",
            "anomaly_reason"
        ]].to_string(index=False)
    )
