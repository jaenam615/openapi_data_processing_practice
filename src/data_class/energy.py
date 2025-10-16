from pydantic import BaseModel

class EnergyData(BaseModel):
    electricity: str
    gas: str
    water: str
    heat: str
    year: int
    season: str



