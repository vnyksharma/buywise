from backend.database.db import SessionLocal
from backend.database.models import PriceAlert, User
from backend.services.notify import send_alert_email
from backend.services.product_filter import load_laptops
from backend.services.offers import send_due_offers
from backend.services.price_tracker import save_price_history


def check_price_alerts():

    laptops = {p["id"]: p for p in load_laptops()}
    save_price_history(list(laptops.values()))

    db = SessionLocal()

    reached = []

    try:
        for alert in db.query(PriceAlert).filter(PriceAlert.is_active == True).all():
            product = laptops.get(alert.product_id)
            if product and product["price"] <= alert.target_price:
                alert.triggered_price = product["price"]
                alert.is_active = False
                user = db.get(User, alert.user_id)
                if user:
                    reached.append((user.email, alert.product_name, product["price"], alert.target_price))
        db.commit()

    finally:
        db.close()

    # Send after the database work is finished, so a slow mail server holds no lock.
    for details in reached:
        send_alert_email(*details)


def monitor_products():

    check_price_alerts()
    send_due_offers()
