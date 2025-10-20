from pydantic import BaseModel

class EnergyData(BaseModel):
    electricity: float
    gas: float
    water: float
    heat: float
    year: int
    season: str



