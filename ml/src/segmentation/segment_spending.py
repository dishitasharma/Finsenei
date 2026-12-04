
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


def segment_spending(df, number_of_clusters=3):
    required = {"amount", "category", "type"}

    if not required.issubset(df.columns):
        raise ValueError(
            "Data must contain amount, category and type."
        )

    if not 2 <= number_of_clusters <= 3:
        raise ValueError(
            "Number of clusters must be 2 or 3."
        )

    data = df.copy()

    data["amount"] = pd.to_numeric(
        data["amount"], errors="coerce"
    )

    data = data.dropna(
        subset=["amount", "category", "type"]
    )

    expenses = data[
        (data["type"].astype(str).str.lower() == "expense")
        & (data["amount"] > 0)
    ]

    if expenses.empty:
        raise ValueError("No expense transactions found.")

    category_stats = (
        expenses.groupby("category")
        .agg(
            total_spending=("amount", "sum"),
            average_transaction=("amount", "mean"),
            transaction_count=("amount", "count")
        )
        .reset_index()
    )

    if len(category_stats) < number_of_clusters:
        raise ValueError(
            "Not enough distinct categories for clustering."
        )

    feature_columns = [
        "total_spending",
        "average_transaction",
        "transaction_count"
    ]

    scaler = StandardScaler()

    scaled_features = scaler.fit_transform(
        category_stats[feature_columns]
    )

    model = KMeans(
        n_clusters=number_of_clusters,
        random_state=42,
        n_init=10
    )

    category_stats["cluster"] = model.fit_predict(
        scaled_features
    )

    cluster_spending = (
        category_stats.groupby("cluster")["total_spending"]
        .mean()
        .sort_values()
    )

    if number_of_clusters == 2:
        profile_names = ["Lower Spending", "Higher Spending"]
    else:
        profile_names = [
            "Low Spending",
            "Moderate Spending",
            "High Spending"
        ]

    profile_mapping = {
        cluster_id: profile_names[index]
        for index, cluster_id in enumerate(
            cluster_spending.index
        )
    }

    category_stats["spending_profile"] = (
        category_stats["cluster"].map(profile_mapping)
    )

    return category_stats.sort_values(
        "total_spending",
        ascending=False
    )


if __name__ == "__main__":
    sample_data = pd.DataFrame({
        "amount": [
            500, 700, 300, 1200, 1500, 900,
            3000, 3500, 2500, 400, 450, 600,
            5000, 5500, 4500, 800, 900, 1000
        ],
        "category": [
            "Food & Dining", "Food & Dining", "Food & Dining",
            "Shopping", "Shopping", "Shopping",
            "Rent & Housing", "Rent & Housing", "Rent & Housing",
            "Transport", "Transport", "Transport",
            "Rent & Housing", "Rent & Housing", "Rent & Housing",
            "Healthcare", "Healthcare", "Healthcare"
        ],
        "type": ["expense"] * 18
    })

    print(
        segment_spending(sample_data).to_string(index=False)
    )
