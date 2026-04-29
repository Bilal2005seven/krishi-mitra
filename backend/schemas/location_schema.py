from pydantic import BaseModel

class LocationInput(BaseModel):
    lat: float
    lon: float