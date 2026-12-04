
from sqlalchemy import text

from app.database.connection import engine


def test_database_connection():
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT version()")
        )
        print(result.scalar())


if __name__ == "__main__":
    test_database_connection()

