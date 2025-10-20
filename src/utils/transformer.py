from src.data_class.energy import EnergyData

class Transformer:
    def transform(self, row: dict, year: int, month: int) -> EnergyData:
        season = self._get_season(month=month)

        return EnergyData(
            electricity = float(row.get("EUS")),
            gas= float(row.get("GUS")),
            water=float(row.get("WUS")),
            heat=float(row.get("HUS")),
            year=year,
            season=season
        )

    @staticmethod
    def _get_season(month) -> str:
        if 3 <= month <= 5:
            return "Spring"
        if 6 <= month <= 8:
            return "Summer"
        if 9 <= month <= 11:
            return "Autumn"
        else:
            return "Winter"

