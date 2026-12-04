import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

import calendar
import random
from datetime import date
from decimal import Decimal

from sqlalchemy import select, delete

from app.database.connection import SessionLocal
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction


DEMO_PREFIX = "[FINSENSEI_DEMO]"
RANDOM_SEED = 42

random.seed(RANDOM_SEED)

# Number of regular transactions generated per month.
EXPENSE_PATTERNS = {
    "Food & Dining": {
        "count": 5,
        "min": 150,
        "max": 900,
        "descriptions": [
            "SWIGGY FOOD ORDER",
            "ZOMATO FOOD ORDER",
            "RESTAURANT DINNER",
            "CAFE PAYMENT",
            "FOOD DELIVERY",
        ],
    },
    "Transport": {
        "count": 3,
        "min": 100,
        "max": 700,
        "descriptions": [
            "UBER CAB PAYMENT",
            "OLA RIDE",
            "METRO TRAVEL",
        ],
    },
    "Groceries": {
        "count": 3,
        "min": 400,
        "max": 1800,
        "descriptions": [
            "GROCERY STORE",
            "SUPERMARKET PURCHASE",
            "MONTHLY GROCERY SHOPPING",
        ],
    },
    "Entertainment": {
        "count": 1,
        "min": 200,
        "max": 1200,
        "descriptions": [
            "MOVIE TICKETS",
            "NETFLIX SUBSCRIPTION",
            "ENTERTAINMENT PAYMENT",
        ],
    },
    "Healthcare": {
        "count": 1,
        "min": 200,
        "max": 1500,
        "descriptions": [
            "PHARMACY PURCHASE",
            "MEDICAL EXPENSE",
        ],
    },
    "Bills & Utilities": {
        "count": 2,
        "min": 500,
        "max": 2500,
        "descriptions": [
            "ELECTRICITY BILL PAYMENT",
            "INTERNET BILL PAYMENT",
            "MOBILE RECHARGE",
        ],
    },
    "Rent & Housing": {
        "count": 1,
        "min": 10000,
        "max": 15000,
        "descriptions": [
            "MONTHLY HOUSE RENT",
        ],
    },
    "Shopping": {
        "count": 1,
        "min": 500,
        "max": 3500,
        "descriptions": [
            "AMAZON ONLINE PURCHASE",
            "CLOTHING PURCHASE",
            "ONLINE SHOPPING",
        ],
    },
}


def get_transaction_date(year, month):
    today = date.today()
    last_day = calendar.monthrange(year, month)[1]

    if year == today.year and month == today.month:
        last_day = today.day

    return date(
        year,
        month,
        random.randint(1, last_day),
    )


def get_last_12_months():
    today = date.today()
    months = []

    for offset in range(11, -1, -1):
        month_index = today.month - offset
        year = today.year

        while month_index <= 0:
            month_index += 12
            year -= 1

        months.append((year, month_index))

    return months


def build_transaction(
    user_id,
    category_id,
    amount,
    description,
    transaction_date,
    transaction_type,
):
    return Transaction(
        user_id=user_id,
        category_id=category_id,
        amount=Decimal(str(round(amount, 2))),
        description=f"{DEMO_PREFIX} {description}",
        transaction_date=transaction_date,
        type=transaction_type,
        source="manual",
    )


def seed_demo_data():
    print("\nFinSensei Demo Data Seeder")
    print("=" * 40)

    user_input = input("Enter your FinSensei user ID: ").strip()

    if not user_input.isdigit() or int(user_input) <= 0:
        print("Invalid user ID. Please enter a positive numeric ID.")
        return

    user_id = int(user_input)

    with SessionLocal() as db:
        user = db.get(User, user_id)

        if not user:
            print(f"No user found with ID {user_id}.")
            return

        print(f"\nSelected user: {user_id}")

        confirm = input(
            "Continue? Only previously generated FinSensei demo "
            "transactions for this user will be replaced. (yes/no): "
        ).strip().lower()

        if confirm != "yes":
            print("Cancelled. No data was changed.")
            return

        category_rows = db.execute(
            select(Category).where(
                Category.type == "expense",
                (
                    (Category.user_id.is_(None))
                    | (Category.user_id == user_id)
                ),
            )
        ).scalars().all()

        # Prefer the user's custom category if one exists.
        category_map = {}

        for category in category_rows:
            if (
                category.name not in category_map
                or category.user_id == user_id
            ):
                category_map[category.name] = category.id

        missing_categories = [
            name
            for name in EXPENSE_PATTERNS
            if name not in category_map
        ]

        if missing_categories:
            print("\nMissing expense categories:")
            for name in missing_categories:
                print(f" - {name}")

            print(
                "\nCreate these categories in FinSensei first, "
                "then rerun this script."
            )
            return

        # Remove only this script's previous demo records.
        db.execute(
            delete(Transaction).where(
                Transaction.user_id == user_id,
                Transaction.description.startswith(DEMO_PREFIX),
            )
        )

        transactions = []
        months = get_last_12_months()

        for month_number, (year, month) in enumerate(months):
            # Monthly salary.
            salary = random.randint(45000, 55000)

            transactions.append(
                build_transaction(
                    user_id=user_id,
                    category_id=None,
                    amount=salary,
                    description="MONTHLY SALARY",
                    transaction_date=get_transaction_date(year, month),
                    transaction_type="income",
                )
            )

            # Regular expenses across all categories.
            for category_name, pattern in EXPENSE_PATTERNS.items():
                for _ in range(pattern["count"]):
                    amount = random.uniform(
                        pattern["min"],
                        pattern["max"],
                    )

                    description = random.choice(
                        pattern["descriptions"]
                    )

                    transactions.append(
                        build_transaction(
                            user_id=user_id,
                            category_id=category_map[category_name],
                            amount=amount,
                            description=description,
                            transaction_date=get_transaction_date(
                                year, month
                            ),
                            transaction_type="expense",
                        )
                    )

            # Add occasional unusual purchases for anomaly testing.
            if month_number in (3, 7, 10):
                transactions.append(
                    build_transaction(
                        user_id=user_id,
                        category_id=category_map["Shopping"],
                        amount=random.choice([35000, 48000, 60000]),
                        description="UNUSUAL HIGH VALUE PURCHASE",
                        transaction_date=get_transaction_date(year, month),
                        transaction_type="expense",
                    )
                )

        db.add_all(transactions)
        db.commit()

        expense_count = sum(
            1 for transaction in transactions
            if transaction.type == "expense"
        )

        income_count = sum(
            1 for transaction in transactions
            if transaction.type == "income"
        )

        print("\nDemo data successfully generated!")
        print("-" * 40)
        print(f"User ID: {user_id}")
        print(f"Months covered: {len(months)}")
        print(f"Expense transactions: {expense_count}")
        print(f"Income transactions: {income_count}")
        print(f"Total transactions: {len(transactions)}")
        print(f"Categories covered: {len(EXPENSE_PATTERNS)}")
        print("\nYour existing non-demo transactions were preserved.")


if __name__ == "__main__":
    try:
        seed_demo_data()
    except Exception as error:
        print(f"\nSeeding failed: {error}")
        raise
