import json
from datetime import datetime, timezone
from pathlib import Path

from app.config import DATA_DIR, DATA_FILE
from app.models import Car


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def save_cars(cars: list[Car]) -> None:
    ensure_data_dir()
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(cars),
        "cars": [car.model_dump() for car in cars],
    }
    DATA_FILE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_cars(path: Path = DATA_FILE) -> dict:
    if not path.exists():
        return {"updated_at": None, "count": 0, "cars": []}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"updated_at": None, "count": 0, "cars": []}
