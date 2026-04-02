from pydantic import BaseModel


class Car(BaseModel):
    brand: str
    model: str
    year: str
    mileage: str
    price: str
    photo: str
    source_url: str
