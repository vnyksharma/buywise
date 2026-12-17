"""Tools the BuyWise agent can call. user_id always comes from the login, never from the model."""
import os
from datetime import datetime, timezone

from backend.database.db import SessionLocal
from backend.database.models import PriceAlert, PriceHistory, User, UserPreference, OfferSubscription
from backend.services.product_filter import load_laptops


def _find(name: str):
    words = str(name).lower().split()
    matches = [p for p in load_laptops() if all(w in p["name"].lower() for w in words)]
    if len(matches) != 1:
        options = [p["name"] for p in (matches or load_laptops())][:10]
        raise ValueError(f"'{name}' is not one exact laptop. Choose from: {options}")
    return matches[0]


def search_laptops(user_id, max_budget, min_ram_gb=0, min_storage_gb=0, brand=None, processor=None,
                   needs_graphics_card=False, max_weight_kg=None):
    found = [
        p for p in load_laptops()
        if p["price"] <= float(max_budget)
        and p["ram_gb"] >= int(min_ram_gb)
        and p["storage_gb"] >= int(min_storage_gb)
        and (not brand or p["brand"].lower() == str(brand).lower())
        and (not processor or str(processor).lower() in p["processor"].lower())
    ]
    unknown = []
    if str(needs_graphics_card).lower() == "true":
        unknown += [p["name"] for p in found if not p.get("gpu")]
        found = [p for p in found if p.get("gpu") and p["gpu"].lower() != "integrated"]
    if max_weight_kg:
        unknown += [p["name"] for p in found if not p.get("weight_kg")]
        found = [p for p in found if p.get("weight_kg") and p["weight_kg"] <= float(max_weight_kg)]
    found.sort(key=lambda p: (-p["rating"], p["price"]))
    return {"total": len(found), "laptops": found[:5], "left_out_no_data": sorted(set(unknown))}


# How much each factor matters: (RAM, storage, rating, low price)
WEIGHTS = {
    "gaming": (0.35, 0.20, 0.30, 0.15),
    "coding": (0.40, 0.20, 0.25, 0.15),
    "student": (0.15, 0.15, 0.30, 0.40),
    "general": (0.25, 0.20, 0.30, 0.25),
}


def recommend_laptops(user_id, max_budget, use_case="general"):
    found = [p for p in load_laptops() if p["price"] <= float(max_budget)]
    if not found:
        return {"laptops": [], "cheapest_available": min(p["price"] for p in load_laptops())}
    ram, storage, rating, price = WEIGHTS.get(str(use_case).lower(), WEIGHTS["general"])
    top_ram = max(p["ram_gb"] for p in found)
    top_storage = max(p["storage_gb"] for p in found)
    low_price = min(p["price"] for p in found)

    def score(p):
        return round(100 * (ram * p["ram_gb"] / top_ram + storage * p["storage_gb"] / top_storage
                            + rating * p["rating"] / 5 + price * low_price / p["price"]), 1)

    base_score = score
    lightest = min((p["weight_kg"] for p in found if p.get("weight_kg")), default=None)
    longest = max((p["battery_hours"] for p in found if p.get("battery_hours")), default=None)
    # Portability only counts when every candidate has the data, to keep it fair.
    portable = str(use_case).lower() == "student" and all(
        p.get("weight_kg") and p.get("battery_hours") for p in found)

    def score(p):
        value = base_score(p)
        if portable:
            value = 0.7 * value + 15 * lightest / p["weight_kg"] + 15 * p["battery_hours"] / longest
        return round(value, 1)

    ranked = sorted(({**p, "score": score(p)} for p in found), key=lambda p: -p["score"])
    return {"laptops": ranked[:3], "not_considered": "graphics performance" if portable else "graphics performance, battery life, weight"}


def save_preference(user_id, topic, value):
    db = SessionLocal()
    try:
        row = db.query(UserPreference).filter_by(user_id=user_id, topic=str(topic)[:40]).first()
        if not row:
            row = UserPreference(user_id=user_id, topic=str(topic)[:40])
            db.add(row)
        row.value = str(value)[:200]
        db.commit()
        return {"remembered": {row.topic: row.value}}
    finally:
        db.close()


def load_preferences(user_id):
    db = SessionLocal()
    try:
        return {r.topic: r.value for r in db.query(UserPreference).filter_by(user_id=user_id)}
    finally:
        db.close()


def remove_price_alert(user_id, name):
    product = _find(name)
    db = SessionLocal()
    try:
        count = db.query(PriceAlert).filter_by(user_id=user_id, product_id=product["id"]).delete()
        db.commit()
        return {"removed": count}
    finally:
        db.close()


def email_me(user_id, subject, body):
    """Sends only to the logged-in user's own address; the model cannot choose a recipient."""
    from backend.services.notify import send_email
    db = SessionLocal()
    try:
        user = db.get(User, user_id)
    finally:
        db.close()
    if user and send_email(user.email, f"BuyWise: {subject}", body):
        return {"sent": True, "to": user.email}
    return {"sent": False, "reason": "Email is not set up or sending failed."}


def set_offer_emails(user_id, frequency):
    days = {"daily": 1, "weekly": 7, "off": 0}[str(frequency).lower()]
    db = SessionLocal()
    try:
        sub = db.get(OfferSubscription, user_id)
        if not days:
            if sub:
                db.delete(sub)
        else:
            if not sub:
                sub = OfferSubscription(user_id=user_id)
                db.add(sub)
            sub.every_days = days
            sub.next_due = datetime.now(timezone.utc).replace(tzinfo=None)
        db.commit()
        return {"offer_emails": str(frequency).lower(),
                "email_configured": bool(os.getenv("SMTP_USER") and os.getenv("SMTP_PASSWORD"))}
    finally:
        db.close()


def compare_laptops(user_id, names):
    return {"laptops": [_find(n) for n in names]}


def price_history(user_id, name):
    product = _find(name)
    db = SessionLocal()
    try:
        rows = (db.query(PriceHistory).filter(PriceHistory.product_id == product["id"])
                .order_by(PriceHistory.id.desc()).limit(10).all())
        return {
            "name": product["name"],
            "current_price": product["price"],
            "history": [{"price": r.price, "date": r.recorded_at.date().isoformat()} for r in rows],
        }
    finally:
        db.close()


def set_price_alert(user_id, name, target_price):
    product = _find(name)
    db = SessionLocal()
    try:
        alert = db.query(PriceAlert).filter_by(
            user_id=user_id, product_id=product["id"], is_active=True).first()
        if not alert:
            alert = PriceAlert(user_id=user_id, product_id=product["id"], product_name=product["name"])
            db.add(alert)
        alert.target_price = float(target_price)
        alert.triggered_price = None
        db.commit()
        return {"saved": True, "name": product["name"], "target_price": alert.target_price,
                "current_price": product["price"]}
    finally:
        db.close()


def my_price_alerts(user_id):
    db = SessionLocal()
    try:
        rows = db.query(PriceAlert).filter_by(user_id=user_id).all()
        return {"alerts": [{"name": a.product_name, "target_price": a.target_price,
                            "reached": a.triggered_price is not None,
                            "reached_at_price": a.triggered_price} for a in rows]}
    finally:
        db.close()


def search_guides(user_id, query):
    from backend.rag.vector_store import search_knowledge
    return {"results": [r["content"][:1500] for r in search_knowledge(query, n_results=3)]}


def search_web(user_id, query):
    from backend.rag.web_research import search_web_and_save
    result = search_web_and_save(query, max_results=3)
    return {"status": result["status"],
            "results": [{"title": r["title"], "text": r["content"][:400], "url": r["url"]}
                        for r in result["results"]]}


def _spec(fn, description, required, **props):
    return {"type": "function", "function": {
        "name": fn.__name__, "description": description,
        "parameters": {"type": "object", "properties": props, "required": required}}}


S, N = {"type": "string"}, {"type": "number"}

TOOLS = {f.__name__: f for f in (set_offer_emails, email_me, recommend_laptops, save_preference, remove_price_alert,
                                 search_laptops, compare_laptops, price_history, set_price_alert,
                                 my_price_alerts, search_guides, search_web)}

TOOL_SPECS = [
    _spec(set_offer_emails, "Start or stop regular offer emails to the user. Only when they ask.",
          ["frequency"], frequency={"type": "string", "enum": ["daily", "weekly", "off"]}),
    _spec(email_me, "Email the user a summary, comparison or recommendation. Only when they ask. "
          "Put the full details in body.", ["subject", "body"], subject=S, body=S),
    _spec(recommend_laptops, "Rank the best laptops for a budget and purpose. Use for 'which should I buy'.",
          ["max_budget"], max_budget=N,
          use_case={"type": "string", "enum": list(WEIGHTS)}),
    _spec(save_preference, "Remember a lasting fact the user states about themselves "
          "(budget, use, favourite brand).", ["topic", "value"], topic=S, value=S),
    _spec(remove_price_alert, "Delete the price alert for a laptop when the user asks.", ["name"], name=S),
    _spec(search_laptops, "Find laptops in the store catalogue. Prices are in INR.", ["max_budget"],
          max_budget=N, min_ram_gb=N, min_storage_gb=N, brand=S, processor=S,
          needs_graphics_card={"type": "boolean"}, max_weight_kg=N),
    _spec(compare_laptops, "Get full details of named catalogue laptops to compare them.", ["names"],
          names={"type": "array", "items": S}),
    _spec(price_history, "Recorded price history of one laptop.", ["name"], name=S),
    _spec(set_price_alert, "Alert the user when a laptop reaches a target price. Only when they ask.",
          ["name", "target_price"], name=S, target_price=N),
    _spec(my_price_alerts, "List the user's price alerts and whether any were reached.", []),
    _spec(search_guides, "Search laptop buying guides for concepts (CPU, GPU, battery, display).",
          ["query"], query=S),
    _spec(search_web, "Search the web for information not in the catalogue or guides.", ["query"], query=S),
]
