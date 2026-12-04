
from sqlalchemy.orm import Session

from app.models.category import Category


DEFAULT_CATEGORIES = [
    {"name": "Food & Dining", "type": "expense"},
    {"name": "Groceries", "type": "expense"},
    {"name": "Transport", "type": "expense"},
    {"name": "Shopping", "type": "expense"},
    {"name": "Entertainment", "type": "expense"},
    {"name": "Bills & Utilities", "type": "expense"},
    {"name": "Healthcare", "type": "expense"},
    {"name": "Education", "type": "expense"},
    {"name": "Travel", "type": "expense"},
    {"name": "Personal Care", "type": "expense"},
    {"name": "Rent & Housing", "type": "expense"},
    {"name": "Miscellaneous", "type": "expense"},
    {"name": "Salary", "type": "income"},
    {"name": "Freelance", "type": "income"},
    {"name": "Investments", "type": "income"},
    {"name": "Business", "type": "income"},
    {"name": "Gifts", "type": "income"},
    {"name": "Other Income", "type": "income"},
]


def seed_default_categories(db: Session) -> None:
    """Create missing shared default categories."""

    existing = {
        (category.name, category.type)
        for category in db.query(Category)
        .filter(Category.user_id.is_(None))
        .all()
    }

    for item in DEFAULT_CATEGORIES:
        key = (item["name"], item["type"])

        if key not in existing:
            db.add(
                Category(
                    name=item["name"],
                    type=item["type"],
                    user_id=None
                )
            )

    db.commit()


def get_user_categories(
    db: Session,
    user_id: int,
    category_type: str | None = None
) -> list[Category]:
    query = db.query(Category).filter(
        (Category.user_id.is_(None)) |
        (Category.user_id == user_id)
    )

    if category_type:
        query = query.filter(Category.type == category_type)

    return query.order_by(Category.type, Category.name).all()


def create_custom_category(
    db: Session,
    user_id: int,
    name: str,
    category_type: str
) -> Category:
    category = Category(
        name=name.strip(),
        type=category_type,
        user_id=user_id
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


def delete_custom_category(
    db: Session,
    user_id: int,
    category_id: int
) -> bool:
    category = (
        db.query(Category)
        .filter(
            Category.id == category_id,
            Category.user_id == user_id
        )
        .first()
    )

    if category is None:
        return False

    db.delete(category)
    db.commit()

    return True



CATEGORY_KEYWORDS = {
    "Food & Dining": [
        "restaurant", "swiggy", "zomato", "cafe",
        "food", "dining", "pizza", "burger",
        "coffee", "dominos", "mcdonalds"
    ],
    "Groceries": [
        "grocery", "groceries", "supermarket",
        "bigbasket", "blinkit", "zepto",
        "vegetables", "fruits"
    ],
    "Transport": [
        "uber", "ola", "rapido", "metro",
        "bus", "train", "petrol", "fuel",
        "cab", "parking"
    ],
    "Shopping": [
        "amazon", "flipkart", "myntra",
        "shopping", "purchase", "mall"
    ],
    "Entertainment": [
        "netflix", "spotify", "prime video",
        "movie", "cinema", "concert",
        "hotstar", "subscription"
    ],
    "Bills & Utilities": [
        "electricity", "water bill", "gas bill",
        "internet", "broadband", "recharge",
        "mobile bill", "utility"
    ],
    "Healthcare": [
        "hospital", "doctor", "pharmacy",
        "medicine", "medical", "clinic",
        "healthcare"
    ],
    "Education": [
        "college", "university", "tuition",
        "course", "udemy", "coursera",
        "education", "books"
    ],
    "Travel": [
        "hotel", "flight", "airbnb",
        "booking.com", "holiday", "vacation",
        "trip"
    ],
    "Personal Care": [
        "salon", "spa", "beauty",
        "cosmetics", "skincare"
    ],
    "Rent & Housing": [
        "rent", "landlord", "housing",
        "maintenance"
    ],
    "Salary": [
        "salary", "payroll", "monthly pay"
    ],
    "Freelance": [
        "freelance", "freelancing", "client payment"
    ],
    "Investments": [
        "dividend", "mutual fund", "stock",
        "investment", "interest earned"
    ],
    "Business": [
        "business income", "sales revenue",
        "business payment"
    ],
    "Gifts": [
        "gift", "cashback gift", "present"
    ]
}


def suggest_category(
    db: Session,
    user_id: int,
    description: str,
    transaction_type: str
) -> Category | None:
    """
    Suggest a category based on transaction description.

    Only returns categories accessible to the current user.
    Returns None when no reliable keyword match is found.
    """

    description_lower = description.casefold()

    for category_name, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in description_lower for keyword in keywords):

            category = (
                db.query(Category)
                .filter(
                    Category.name == category_name,
                    Category.type == transaction_type,
                    (
                        Category.user_id.is_(None) |
                        (Category.user_id == user_id)
                    )
                )
                .first()
            )

            if category:
                return category

    return None
