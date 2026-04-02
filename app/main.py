from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.scheduler import scrape_and_save, start_scheduler, stop_scheduler
from app.storage import load_cars


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Initial sync on startup (best effort), then daily scheduler.
    try:
        await scrape_and_save()
    except Exception:
        pass

    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="Million Miles Test", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def index() -> FileResponse:
    return FileResponse("static/index.html")


@app.get("/api/cars")
async def cars() -> dict:
    return load_cars()


@app.post("/api/sync")
async def sync_now() -> dict:
    try:
        count = await scrape_and_save()
        return {"ok": True, "count": count}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
