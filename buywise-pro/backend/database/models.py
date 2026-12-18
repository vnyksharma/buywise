from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Boolean,
    JSON,
    ForeignKey
)

from backend.database.db import Base


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, index=True)
    product_name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    website = Column(String)
    product_url = Column(String)

    recorded_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class SearchRequest(Base):
    __tablename__ = "search_requests"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    budget = Column(Float, nullable=False)
    min_ram_gb = Column(Integer, nullable=False)
    min_storage_gb = Column(Integer, nullable=False)

    preferred_processors = Column(JSON, default=list)

    min_rating = Column(Float, default=4.0)
    free_shipping = Column(Boolean, default=True)
    deadline_days = Column(Integer, default=90)

    preferred_brand = Column(String, nullable=True)

    is_active = Column(Boolean, default=True)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(
        String,
        nullable=False,
        default=""
    )

    email = Column(String, unique=True, index=True, nullable=False)

    hashed_password = Column(String, nullable=False)

    is_active = Column(Boolean, default=True)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class ChatConversation(Base):
    __tablename__ = "chat_conversations"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    title = Column(String, default="New Conversation")

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)

    conversation_id = Column(
        Integer,
        ForeignKey("chat_conversations.id"),
        nullable=False,
        index=True
    )

    role = Column(String, nullable=False)

    content = Column(String, nullable=False)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class PriceAlert(Base):
    __tablename__ = "price_alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, nullable=False)
    product_name = Column(String, nullable=False)
    target_price = Column(Float, nullable=False)
    triggered_price = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    topic = Column(String, nullable=False)
    value = Column(String, nullable=False)


class OfferSubscription(Base):
    __tablename__ = "offer_subscriptions"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    every_days = Column(Integer, nullable=False)
    next_due = Column(DateTime, nullable=False)
