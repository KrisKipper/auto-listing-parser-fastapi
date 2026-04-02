from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "cars.json"

# ENCAR search page (examples can be customized with query params).
ENCAR_LIST_URL = "https://www.encar.com/dc/dc_carsearchlist.do?carType=kor"

# How many cards to collect in one run.
MAX_CARS = 40
