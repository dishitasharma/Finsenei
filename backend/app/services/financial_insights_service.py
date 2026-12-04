import pandas as pd

from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.category import Category
from datetime import date
from sqlalchemy import func

from app.models.budget import Budget

def get_spending_insights(db: Session, user_id: int):
    transactions = (
        db.query(Transaction, Category.name)
        .outerjoin(
            Category,
            Transaction.category_id == Category.id
        )
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense"
        )
        .order_by(Transaction.transaction_date.desc())
        .all()
    )

    if not transactions:
        return []

    df = pd.DataFrame([
        {
            "amount": float(transaction.amount),
            "description": transaction.description,
            "category": category_name or "Uncategorized",
            "date": transaction.transaction_date
        }
        for transaction, category_name in transactions
    ])

    insights = []

    # 1. Identify the highest-spending category
    category_spending = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    total_spending = df["amount"].sum()

    if total_spending > 0 and not category_spending.empty:
        top_category = category_spending.index[0]
        top_amount = float(category_spending.iloc[0])
        percentage = (top_amount / total_spending) * 100

        insights.append({
            "type": "top_spending_category",
            "title": f"Highest spending: {top_category}",
            "message": (
                f"{top_category} accounts for "
                f"{percentage:.1f}% of your recorded expenses."
            ),
            "amount": round(top_amount, 2),
            "percentage": round(percentage, 2)
        })

        
    # 3. Compare equivalent month-to-date periods
    df["date"] = pd.to_datetime(df["date"])

    today = date.today()

    current_month_start = today.replace(day=1)

    previous_month_end = current_month_start - timedelta(days=1)
    previous_month_start = previous_month_end.replace(day=1)

    comparison_day = min(today.day, previous_month_end.day)

    previous_comparison_end = previous_month_start.replace(
        day=comparison_day
    )

    current_period = df[
        (df["date"].dt.date >= current_month_start)
        & (df["date"].dt.date <= today)
    ]

    previous_period = df[
        (df["date"].dt.date >= previous_month_start)
        & (df["date"].dt.date <= previous_comparison_end)
    ]

    current_total = float(current_period["amount"].sum())
    previous_total = float(previous_period["amount"].sum())

    if previous_total > 0:
        change = (
            (current_total - previous_total) / previous_total
        ) * 100

        direction = "increased" if change > 0 else "decreased"

        message = (
            f"Your spending {direction} by {abs(change):.1f}% "
            f"compared with the equivalent period last month."
        )

        if previous_total > 0 and current_total > previous_total * 3:
            message += (
                " This percentage change is amplified because "
                "spending in the previous period was relatively low."
            )

        insights.append({
            "type": "monthly_spending_trend",
            "title": "Monthly spending trend",
            "message": message,
            "current_month": current_month_start.strftime("%Y-%m"),
            "previous_month": previous_month_start.strftime("%Y-%m"),
            "current_period": {
                "start": str(current_month_start),
                "end": str(today)
            },
            "previous_period": {
                "start": str(previous_month_start),
                "end": str(previous_comparison_end)
            },
            "current_amount": round(current_total, 2),
            "previous_amount": round(previous_total, 2),
            "change_percentage": round(change, 2)
        })

    else:
        insights.append({
            "type": "monthly_spending_trend",
            "title": "Monthly spending trend",
            "message": (
                "There is no recorded spending in the equivalent "
                "period last month, so a percentage comparison "
                "cannot be calculated."
            ),
            "current_month": current_month_start.strftime("%Y-%m"),
            "previous_month": previous_month_start.strftime("%Y-%m"),
            "current_amount": round(current_total, 2),
            "previous_amount": round(previous_total, 2),
            "change_percentage": None
        })

    # 4. Detect budget overspending risks
    today = date.today()

    active_budgets = (
        db.query(Budget, Category.name)
        .join(Category, Budget.category_id == Category.id)
        .filter(
            Budget.user_id == user_id,
            Budget.period_start <= today,
            Budget.period_end >= today
        )
        .all()
    )

    for budget, category_name in active_budgets:
        spent = (
            db.query(func.coalesce(func.sum(Transaction.amount), 0))
            .filter(
                Transaction.user_id == user_id,
                Transaction.category_id == budget.category_id,
                Transaction.type == "expense",
                Transaction.transaction_date >= budget.period_start,
                Transaction.transaction_date <= budget.period_end
            )
            .scalar()
        )

        spent = float(spent)
        budget_amount = float(budget.amount)

        usage_percentage = (spent / budget_amount) * 100

        if usage_percentage > 100:
            alert_status = "exceeded"
            title = "Budget exceeded"
        elif usage_percentage >= 90:
            alert_status = "critical"
            title = "Critical budget alert"
        elif usage_percentage >= 80:
            alert_status = "warning"
            title = "Budget warning"
        else:
            continue

        insights.append({
            "type": "budget_alert",
            "title": title,
            "message": (
                f"You have used {usage_percentage:.1f}% of your "
                f"{category_name} budget."
            ),
            "category": category_name,
            "budget_amount": round(budget_amount, 2),
            "spent_amount": round(spent, 2),
            "remaining_amount": round(budget_amount - spent, 2),
            "usage_percentage": round(usage_percentage, 2),
            "status": alert_status
        })

    # 5. Analyze savings rate
    income_transactions = (
        db.query(Transaction)
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "income"
        )
        .all()
    )

    total_income = sum(
        float(transaction.amount)
        for transaction in income_transactions
    )

    total_expenses = float(df["amount"].sum())

    if total_income > 0:
        net_savings = total_income - total_expenses
        savings_rate = (net_savings / total_income) * 100

        if savings_rate >= 30:
            savings_status = "excellent"
            message = (
                "Your savings rate is excellent. "
                "You're retaining a strong portion of your income."
            )
        elif savings_rate >= 20:
            savings_status = "healthy"
            message = (
                "Your savings rate is healthy. "
                "Keep maintaining your current financial habits."
            )
        elif savings_rate >= 10:
            savings_status = "moderate"
            message = (
                "Your savings rate is moderate. "
                "Consider reducing discretionary expenses."
            )
        else:
            savings_status = "low"
            message = (
                "Your savings rate is low. "
                "Review your spending and identify opportunities to save."
            )

        insights.append({
            "type": "savings_rate",
            "title": "Your savings health",
            "message": message,
            "total_income": round(total_income, 2),
            "total_expenses": round(total_expenses, 2),
            "net_savings": round(net_savings, 2),
            "savings_rate": round(savings_rate, 2),
            "status": savings_status
        })

    
    # 6. Generate spending reduction recommendations
    # Avoid automatically recommending cuts to fixed or essential costs.
    fixed_and_essential_categories = {
        "Rent & Housing",
        "Bills & Utilities",
        "Healthcare"
    }

    if not category_spending.empty:
        discretionary_spending = category_spending.drop(
            labels=list(fixed_and_essential_categories),
            errors="ignore"
        )

        for category, amount in discretionary_spending.head(3).items():
            potential_savings = float(amount) * 0.10

            insights.append({
                "type": "spending_recommendation",
                "title": f"Review spending on {category}",
                "message": (
                    f"Reducing spending in {category} by 10% "
                    f"could save approximately ₹{potential_savings:.2f} "
                    "over the same recorded period. This is an "
                    "illustrative savings estimate, not a guarantee."
                ),
                "category": category,
                "current_spending": round(float(amount), 2),
                "potential_savings": round(potential_savings, 2),
                "suggested_reduction_percentage": 10
            })

    return insights


def calculate_financial_health_score(
    db: Session,
    user_id: int
):
    # Fetch income and expense transactions
    transactions = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .all()
    )

    total_income = sum(
        float(t.amount)
        for t in transactions
        if t.type == "income"
    )

    total_expenses = sum(
        float(t.amount)
        for t in transactions
        if t.type == "expense"
    )

    score = 0
    breakdown = {}

    # 1. Savings rate — maximum 40 points
    if total_income > 0:
        savings_rate = (
            (total_income - total_expenses) / total_income
        ) * 100

        savings_points = min(
            max(savings_rate, 0) / 30 * 40,
            40
        )
    else:
        savings_rate = 0
        savings_points = 0

    breakdown["savings_rate"] = {
        "value": round(savings_rate, 2),
        "points": round(savings_points, 2),
        "maximum_points": 40
    }

    score += savings_points

    # 2. Expense-to-income ratio — maximum 30 points
    if total_income > 0:
        expense_ratio = (
            total_expenses / total_income
        ) * 100

        expense_points = max(
            0,
            30 - (expense_ratio / 100 * 30)
        )
    else:
        expense_ratio = 0
        expense_points = 0

    breakdown["expense_ratio"] = {
        "value": round(expense_ratio, 2),
        "points": round(expense_points, 2),
        "maximum_points": 30
    }

    score += expense_points

    # 3. Budget utilization — maximum 20 points
    from datetime import date
    from app.models.budget import Budget

    today = date.today()

    budgets = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.period_start <= today,
            Budget.period_end >= today
        )
        .all()
    )

    if budgets:
        total_budget = sum(float(b.amount) for b in budgets)

        total_budget_spent = 0

        for budget in budgets:
            spent = (
                db.query(func.coalesce(func.sum(Transaction.amount), 0))
                .filter(
                    Transaction.user_id == user_id,
                    Transaction.category_id == budget.category_id,
                    Transaction.type == "expense",
                    Transaction.transaction_date >= budget.period_start,
                    Transaction.transaction_date <= budget.period_end
                )
                .scalar()
            )

            total_budget_spent += float(spent)

        budget_utilization = (
            total_budget_spent / total_budget
        ) * 100 if total_budget > 0 else 0

        budget_points = max(
            0,
            20 - (budget_utilization / 100 * 20)
        )
    else:
        budget_utilization = None
        budget_points = 0

    breakdown["budget_utilization"] = {
        "value": (
            round(budget_utilization, 2)
            if budget_utilization is not None else None
        ),
        "points": round(budget_points, 2),
        "maximum_points": 20
    }

    score += budget_points

    # 4. Savings consistency — maximum 10 points
    if total_income > 0 and transactions:
        monthly_savings = {}

        for transaction in transactions:
            month = transaction.transaction_date.strftime("%Y-%m")

            if month not in monthly_savings:
                monthly_savings[month] = {
                    "income": 0,
                    "expenses": 0
                }

            if transaction.type == "income":
                monthly_savings[month]["income"] += float(
                    transaction.amount
                )
            elif transaction.type == "expense":
                monthly_savings[month]["expenses"] += float(
                    transaction.amount
                )

        months_with_savings = sum(
            1
            for values in monthly_savings.values()
            if values["income"] > 0
            and values["income"] > values["expenses"]
        )

        consistency_percentage = (
            months_with_savings / len(monthly_savings)
        ) * 100

        consistency_points = (
            consistency_percentage / 100 * 10
        )
    else:
        consistency_percentage = 0
        consistency_points = 0

    breakdown["savings_consistency"] = {
        "value": round(consistency_percentage, 2),
        "points": round(consistency_points, 2),
        "maximum_points": 10
    }

    score += consistency_points

    # Overall score and rating
    final_score = round(min(score, 100), 2)

    if final_score >= 80:
        rating = "excellent"
    elif final_score >= 60:
        rating = "good"
    elif final_score >= 40:
        rating = "fair"
    else:
        rating = "needs_improvement"

    return {
        "user_id": user_id,
        "financial_health_score": final_score,
        "rating": rating,
        "breakdown": breakdown
    }

def get_spending_comparison(
    db: Session,
    user_id: int
):
    today = date.today()

    # Current month-to-date period
    current_month_start = today.replace(day=1)

    # Equivalent period in the previous calendar month
    previous_month_end = current_month_start - timedelta(days=1)
    previous_month_start = previous_month_end.replace(day=1)

    comparison_day = min(today.day, previous_month_end.day)
    previous_month_comparison_end = previous_month_start.replace(
        day=comparison_day
    )

    def get_expense_total(start_date, end_date):
        total = (
            db.query(func.coalesce(func.sum(Transaction.amount), 0))
            .filter(
                Transaction.user_id == user_id,
                Transaction.type == "expense",
                Transaction.transaction_date >= start_date,
                Transaction.transaction_date <= end_date
            )
            .scalar()
        )

        return float(total)

    def get_comparison_context(current, previous):
        if previous > 0 and current > previous * 3:
            return (
                "The percentage increase is amplified because "
                "spending in the previous period was relatively low."
            )

        return None

    current_month_total = get_expense_total(
        current_month_start,
        today
    )

    previous_month_total = get_expense_total(
        previous_month_start,
        previous_month_comparison_end
    )

    monthly_change = (
        ((current_month_total - previous_month_total)
         / previous_month_total) * 100
        if previous_month_total > 0
        else None
    )

    # Current and previous seven-day periods
    current_week_start = today - timedelta(days=6)
    previous_week_end = current_week_start - timedelta(days=1)
    previous_week_start = previous_week_end - timedelta(days=6)

    current_week_total = get_expense_total(
        current_week_start,
        today
    )

    previous_week_total = get_expense_total(
        previous_week_start,
        previous_week_end
    )

    weekly_change = (
        ((current_week_total - previous_week_total)
         / previous_week_total) * 100
        if previous_week_total > 0
        else None
    )

    return {
        "monthly_comparison": {
            "current_month": current_month_start.strftime("%Y-%m"),
            "previous_month": previous_month_start.strftime("%Y-%m"),
            "current_period": {
                "start": str(current_month_start),
                "end": str(today)
            },
            "previous_period": {
                "start": str(previous_month_start),
                "end": str(previous_month_comparison_end)
            },
            "current_spending": round(current_month_total, 2),
            "previous_spending": round(previous_month_total, 2),
            "change_percentage": (
                round(monthly_change, 2)
                if monthly_change is not None else None
            ),
            "change_context": get_comparison_context(
                current_month_total,
                previous_month_total
            )
        },
        "weekly_comparison": {
            "current_period": {
                "start": str(current_week_start),
                "end": str(today)
            },
            "previous_period": {
                "start": str(previous_week_start),
                "end": str(previous_week_end)
            },
            "current_spending": round(current_week_total, 2),
            "previous_spending": round(previous_week_total, 2),
            "change_percentage": (
                round(weekly_change, 2)
                if weekly_change is not None else None
            ),
            "change_context": get_comparison_context(
                current_week_total,
                previous_week_total
            )
        }
    }



def generate_personalized_recommendations(
    db: Session,
    user_id: int
):
    recommendations = []

    # Get existing financial insights
    insights = get_spending_insights(db, user_id)

    # 1. Prioritize budget alerts
    for insight in insights:
        if insight["type"] == "budget_alert":
            recommendations.append({
                "priority": "high",
                "category": "budget_management",
                "title": insight["title"],
                "recommendation": (
                    f"Review your {insight['category']} spending. "
                    f"You have used {insight['usage_percentage']}% "
                    "of your allocated budget."
                ),
                "potential_savings": max(
                    0,
                    insight["remaining_amount"]
                )
            })

    # 2. Recommend improvements based on savings rate
    for insight in insights:
        if insight["type"] == "savings_rate":
            savings_rate = insight["savings_rate"]

            if savings_rate < 20:
                recommendations.append({
                    "priority": "high",
                    "category": "savings",
                    "title": "Improve your savings rate",
                    "recommendation": (
                        "Consider setting aside at least 20% "
                        "of your recorded income as a savings target."
                    ),
                    "current_savings_rate": savings_rate,
                    "suggested_savings_rate": 20
                })

    # 3. Recommend reducing high-category spending
    for insight in insights:
        if insight["type"] == "spending_recommendation":
            recommendations.append({
                "priority": "medium",
                "category": "expense_optimization",
                "title": insight["title"],
                "recommendation": insight["message"],
                "potential_savings": insight["potential_savings"]
            })

    # 4. Highlight unusual transactions
    for insight in insights:
        if insight["type"] == "unusual_expense":
            recommendations.append({
                "priority": "medium",
                "category": "spending_awareness",
                "title": "Review an unusual expense",
                "recommendation": (
                    f"Review your transaction: "
                    f"{insight['message']}"
                )
            })

    priority_order = {
        "high": 1,
        "medium": 2,
        "low": 3
    }

    recommendations.sort(
        key=lambda item: priority_order[item["priority"]]
    )

    return {
        "user_id": user_id,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }
