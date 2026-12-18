from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "buywise.db"

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def init_db():
    from backend.database.models import (
        PriceHistory,
        SearchRequest,
        User,
        ChatConversation,
        ChatMessage,
        PriceAlert,
        UserPreference,
        OfferSubscription
    )

    # Create tables that do not already exist.
    Base.metadata.create_all(bind=engine)

    # Safely add full_name to an existing SQLite users table.
    with engine.begin() as connection:

        columns = connection.exec_driver_sql(
            "PRAGMA table_info(users)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "full_name" not in column_names:

            connection.exec_driver_sql(
                """
                ALTER TABLE users
                ADD COLUMN full_name VARCHAR NOT NULL DEFAULT ''
                """
            )