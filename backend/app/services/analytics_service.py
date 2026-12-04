from datetime import date
from decimal import Decimal

import pandas as pd
import numpy as np

from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.category import Category

def get_financial_summary(
    db: Session,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None
) -> dict:

    query = db.query(Transaction).filter(
        Transaction.user_id == user_id
    )

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    transactions = query.all()

    if not transactions:
        return {
            "total_income": 0.0,
            "total_expenses": 0.0,
            "net_savings": 0.0,
            "savings_rate": 0.0,
            "transaction_count": 0
        }

    df = pd.DataFrame([
        {
            "amount": float(transaction.amount),
            "type": transaction.type
        }
        for transaction in transactions
    ])

    total_income = float(
        df.loc[df["type"] == "income", "amount"].sum()
    )

    total_expenses = float(
        df.loc[df["type"] == "expense", "amount"].sum()
    )

    net_savings = float(
        np.round(total_income - total_expenses, 2)
    )

    savings_rate = (
        round((net_savings / total_income) * 100, 2)
        if total_income > 0
        else 0.0
    )

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "net_savings": net_savings,
        "savings_rate": savings_rate,
        "transaction_count": len(transactions)
    }


def get_category_wise_expenses(
    db: Session,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None
) -> list[dict]:

    query = (
        db.query(Transaction, Category.name)
        .outerjoin(
            Category,
            Transaction.category_id == Category.id
        )
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense"
        )
    )

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    results = query.all()

    if not results:
        return []

    df = pd.DataFrame([
        {
            "category": category_name or "Uncategorized",
            "amount": float(transaction.amount)
        }
        for transaction, category_name in results
    ])

    category_totals = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    total_expenses = category_totals.sum()

    breakdown = []

    for category, amount in category_totals.items():
        percentage = (
            (amount / total_expenses) * 100
            if total_expenses > 0
            else 0
        )

        breakdown.append({
            "category": category,
            "amount": round(float(amount), 2),
            "percentage": round(float(percentage), 2)
        })

    return breakdown


def get_monthly_financial_trends(
    db: Session,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None
) -> list[dict]:

    query = db.query(Transaction).filter(
        Transaction.user_id == user_id
    )

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    transactions = query.all()

    if not transactions:
        return []

    df = pd.DataFrame([
        {
            "date": transaction.transaction_date,
            "amount": float(transaction.amount),
            "type": transaction.type
        }
        for transaction in transactions
    ])

    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M")

    monthly = (
        df.pivot_table(
            index="month",
            columns="type",
            values="amount",
            aggfunc="sum",
            fill_value=0
        )
        .reset_index()
    )

    if "income" not in monthly.columns:
        monthly["income"] = 0.0

    if "expense" not in monthly.columns:
        monthly["expense"] = 0.0

    monthly["net_savings"] = (
        monthly["income"] - monthly["expense"]
    )

    trends = []

    for _, row in monthly.iterrows():
        trends.append({
            "month": str(row["month"]),
            "income": round(float(row["income"]), 2),
            "expenses": round(float(row["expense"]), 2),
            "net_savings": round(float(row["net_savings"]), 2)
        })

    return trends


def get_daily_spending(
    db: Session,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None
) -> list[dict]:

    query = db.query(Transaction).filter(
        Transaction.user_id == user_id,
        Transaction.type == "expense"
    )

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    transactions = query.all()

    if not transactions:
        return []

    df = pd.DataFrame([
        {
            "date": transaction.transaction_date,
            "amount": float(transaction.amount)
        }
        for transaction in transactions
    ])

    daily_totals = (
        df.groupby("date")["amount"]
        .sum()
        .sort_index()
    )

    return [
        {
            "date": str(transaction_date),
            "total_expenses": round(float(amount), 2)
        }
        for transaction_date, amount in daily_totals.items()
    ]


