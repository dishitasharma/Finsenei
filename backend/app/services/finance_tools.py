
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session
from datetime import date
from app.services.analytics_service import (
    get_financial_summary,
    get_category_wise_expenses,
    get_monthly_financial_trends,
)
from app.services.financial_insights_service import (
    get_spending_insights,
    calculate_financial_health_score,
    get_spending_comparison,
    generate_personalized_recommendations,
)
from app.services.budget_service import (
    get_user_budgets,
    get_budget_progress,
)
from app.services.savings_goal_service import (
    get_user_savings_goals,
    get_savings_goal_progress,
)
from app.services.ml_service import (
    get_transaction_anomalies,
    get_expense_forecast,
    get_spending_segments,
)


def _serialize(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialize(item) for item in value]
    return value


def get_summary(db: Session, user_id: int):
    return _serialize(
        get_financial_summary(db=db, user_id=user_id)
    )



def get_category_breakdown(
    db: Session,
    user_id: int,
    start_date: str = None,
    end_date: str = None
):
    parsed_start = (
        date.fromisoformat(start_date)
        if start_date else None
    )

    parsed_end = (
        date.fromisoformat(end_date)
        if end_date else None
    )

    if parsed_start and parsed_end and parsed_start > parsed_end:
        raise ValueError("Start date cannot be after end date.")

    return _serialize(
        get_category_wise_expenses(
            db=db,
            user_id=user_id,
            start_date=parsed_start,
            end_date=parsed_end
        )
    )



def get_monthly_trends(db: Session, user_id: int):
    return _serialize(
        get_monthly_financial_trends(db=db, user_id=user_id)
    )


def get_insights(db: Session, user_id: int):
    return _serialize(
        get_spending_insights(db=db, user_id=user_id)
    )


def get_health_score(db: Session, user_id: int):
    return _serialize(
        calculate_financial_health_score(db=db, user_id=user_id)
    )


def get_comparison(db: Session, user_id: int):
    return _serialize(
        get_spending_comparison(db=db, user_id=user_id)
    )


def get_recommendations(db: Session, user_id: int):
    return _serialize(
        generate_personalized_recommendations(
            db=db,
            user_id=user_id
        )
    )


def get_budgets(db: Session, user_id: int):
    budgets = get_user_budgets(db=db, user_id=user_id)

    results = []

    for budget in budgets:
        progress = get_budget_progress(
            db=db,
            user_id=user_id,
            budget_id=budget.id
        )

        if progress is not None:
            results.append(_serialize(progress))

    return results


def get_savings_goals(db: Session, user_id: int):
    goals = get_user_savings_goals(db=db, user_id=user_id)

    results = []

    for goal in goals:
        progress = get_savings_goal_progress(
            db=db,
            user_id=user_id,
            goal_id=goal.id
        )

        if progress is not None:
            results.append(_serialize(progress))

    return results




def get_anomalies(db: Session, user_id: int):
    result = get_transaction_anomalies(
        db=db,
        user_id=user_id
    )

    transactions = result.get("transactions", [])

    anomalies = [
        transaction
        for transaction in transactions
        if transaction.get("is_anomaly")
    ]

    # Highest anomaly severity first.
    anomalies.sort(
        key=lambda item: item.get("anomaly_score", 0),
        reverse=True
    )

    selected_anomalies = anomalies[:10]

    # Pass explicit, useful fields to the AI.
    selected_anomalies = [
        {
            "amount": item.get("amount"),
            "transaction_date": item.get("transaction_date"),
            "category": item.get("category"),
            "is_anomaly": item.get("is_anomaly"),
            "anomaly_score": item.get("anomaly_score"),
            "risk_level": item.get("risk_level"),
            "anomaly_reason": item.get("anomaly_reason"),
            "category_transaction_count": item.get(
                "category_transaction_count"
            ),
            "category_median_amount": item.get(
                "category_median_amount"
            ),
            "robust_z_score": item.get("robust_z_score")
        }
        for item in selected_anomalies
    ]

    return {
        "currency": "INR",
        "total_transactions_analyzed": result.get(
            "total_transactions_analyzed", 0
        ),
        "anomalies_found": len(anomalies),
        "anomalies_returned": len(selected_anomalies),
        "transactions": selected_anomalies,
        "note": (
            "All amounts are in INR. These are potentially unusual "
            "transactions, not confirmed fraud. The anomaly_reason "
            "field contains the ML model's explanation. Use that "
            "explanation rather than interpreting anomaly_score "
            "as an Isolation Forest decision score."
        )
    }




def get_forecast(db: Session, user_id: int):
    return _serialize(
        get_expense_forecast(db=db, user_id=user_id)
    )



def get_segments(
    db: Session,
    user_id: int,
    start_date: str = None,
    end_date: str = None
):
    parsed_start = (
        date.fromisoformat(start_date)
        if start_date else None
    )

    parsed_end = (
        date.fromisoformat(end_date)
        if end_date else None
    )

    if parsed_start and parsed_end and parsed_start > parsed_end:
        raise ValueError("Start date cannot be after end date.")

    return _serialize(
        get_spending_segments(
            db=db,
            user_id=user_id,
            start_date=parsed_start,
            end_date=parsed_end
        )
    )



TOOL_FUNCTIONS = {
    "get_financial_summary": get_summary,
    "get_category_breakdown": get_category_breakdown,
    "get_monthly_trends": get_monthly_trends,
    "get_spending_insights": get_insights,
    "get_financial_health_score": get_health_score,
    "get_spending_comparison": get_comparison,
    "get_personalized_recommendations": get_recommendations,
    "get_budgets": get_budgets,
    "get_savings_goals": get_savings_goals,
    "get_transaction_anomalies": get_anomalies,
    "get_expense_forecast": get_forecast,
    "get_spending_segments": get_segments,
}


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_financial_summary",
            "description": "Get the user's total recorded income, expenses, net savings, savings rate and transaction count.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },  
    {
        "type": "function",
        "function": {
            "name": "get_category_breakdown",
            "description": (
                "Get expense totals and percentages grouped by spending "
                "category. Accept optional start_date and end_date in "
                "YYYY-MM-DD format to analyze a specific date range. "
                "If the user requests a specific period, provide the "
                "corresponding dates. Otherwise, analyze all recorded "
                "expense transactions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Optional inclusive start date (YYYY-MM-DD)."
                    },
                    "end_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Optional inclusive end date (YYYY-MM-DD)."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_monthly_trends",
            "description": "Get monthly income, expenses and net savings trends.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_spending_insights",
            "description": "Get existing spending insights, unusual expenses, budget alerts and savings insights.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_financial_health_score",
            "description": "Get the calculated financial health score and its breakdown. Explain that it is a heuristic score.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_spending_comparison",
            "description": "Compare current and previous calendar month spending and the latest seven-day periods.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_personalized_recommendations",
            "description": "Get the existing personalized financial recommendations.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_budgets",
            "description": "Get all of the user's budgets with their spending progress and remaining amounts.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_savings_goals",
            "description": "Get the user's savings goals, progress and remaining target amounts.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_transaction_anomalies",
            "description": (
                "Retrieve unusual expense transactions detected by the "
                "category-aware anomaly detection model. Each flagged "
                "transaction includes an anomaly_reason generated by the "
                "ML service. Explain anomalies using anomaly_reason and "
                "category_median_amount. Higher anomaly_score means greater "
                "severity. Do not interpret anomaly_score as an Isolation "
                "Forest decision_function score. Do not invent explanations "
                "or describe unusual transactions as confirmed fraud."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_expense_forecast",
            "description": "Forecast the user's monthly expenses using the existing forecasting model. Requires sufficient historical data.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_spending_segments",
            "description": (
                "Group the user's spending categories into relative "
                "spending segments using the existing ML model. "
                "Accept optional start_date and end_date in YYYY-MM-DD "
                "format to analyze a specific date range. If the user "
                "requests a specific period, provide the corresponding "
                "dates. If no period is requested, analyze all recorded "
                "expense transactions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Optional inclusive start date (YYYY-MM-DD)."
                    },
                    "end_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Optional inclusive end date (YYYY-MM-DD)."
                    }
                },
                "required": []
            }
        }
    }

]
