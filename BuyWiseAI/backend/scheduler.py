
from apscheduler.schedulers.background import BackgroundScheduler

from backend.services.monitoring import monitor_products


scheduler = BackgroundScheduler()


def start_scheduler():

    if not scheduler.running:

        scheduler.add_job(
            monitor_products,
            trigger="interval",
            minutes=1,
            id="laptop_monitor",
            replace_existing=True
        )

        scheduler.start()

        print("BuyWise automatic monitoring is active!")


def stop_scheduler():

    if scheduler.running:
        scheduler.shutdown()
        print("BuyWise scheduler stopped.")
