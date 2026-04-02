from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.scraper import scrape_cars
from app.storage import save_cars


scheduler = AsyncIOScheduler(timezone="UTC")


async def scrape_and_save() -> int:
    cars = await scrape_cars()
    save_cars(cars)
    return len(cars)


def start_scheduler() -> None:
    if scheduler.running:
        return

    scheduler.add_job(
        scrape_and_save,
        trigger="interval",
        days=1,
        id="daily_encar_sync",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
