"""Offer emails for users who asked for them. Uses only the prices in the catalogue."""
from datetime import datetime, timedelta, timezone

from backend.database.db import SessionLocal
from backend.database.models import OfferSubscription, PriceHistory, User, UserPreference
from backend.services.notify import send_email
from backend.services.product_filter import load_laptops


def build_offers(db, user_id, days):
    laptops = load_laptops()
    pref = db.query(UserPreference).filter_by(user_id=user_id, topic="budget").first()
    digits = "".join(c for c in (pref.value if pref else "") if c.isdigit())
    if digits and int(digits) >= 10000:
        laptops = [p for p in laptops if p["price"] <= int(digits)]

    since = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=days)
    drops = []
    for p in laptops:
        rows = (db.query(PriceHistory).filter(PriceHistory.product_id == p["id"])
                .order_by(PriceHistory.id.desc()).limit(2).all())
        if len(rows) == 2 and rows[0].price < rows[1].price and rows[0].recorded_at >= since:
            drops.append(f"- {p['name']}: Rs. {rows[1].price:,.0f} -> Rs. {rows[0].price:,.0f}")

    best = sorted(laptops, key=lambda p: (-p["rating"], p["price"]))[:3]
    lines = ["Price drops:", *(drops or ["- No new price drops."]), "", "Top rated for you:"]
    lines += [f"- {p['name']}: Rs. {p['price']:,.0f}, {p['ram_gb']}GB RAM, rating {p['rating']}" for p in best]
    lines += ["", "To stop these emails, tell BuyWise chat: stop offer emails."]
    return "\n".join(lines)


def send_due_offers():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        for sub in db.query(OfferSubscription).filter(OfferSubscription.next_due <= now).all():
            user = db.get(User, sub.user_id)
            if not user or not user.is_active:
                continue
            sent = send_email(user.email, "BuyWise: latest laptop offers",
                              build_offers(db, user.id, sub.every_days))
            # A failed send is retried after an hour, not every minute.
            sub.next_due = now + (timedelta(days=sub.every_days) if sent else timedelta(hours=1))
            db.commit()
    finally:
        db.close()
