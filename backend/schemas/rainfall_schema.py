from pydantic import BaseModel


class RainfallLocationInput(BaseModel):
    lat: float
    lon: float