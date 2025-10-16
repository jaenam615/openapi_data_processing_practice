from src.utils.request_wrapper import RequestWrapper
import httpx
import asyncio
import pandas as pd

from src.utils.transformer import Transformer

pd.set_option('display.max_columns', None)
API_KEY = "6f506567776a6165363243476f7176"

def parse_month_to_string(month:int) -> str:
    if len(str(month)) == 1:
        return "0" + str(month)
    return str(month)

def build_api_endpoint(year: int, month: str) -> str:
    return f"http://openapi.seoul.go.kr:8088/{API_KEY}/json/energyUseDataSummaryInfo/1/5/{year}/{month}"

async def main():
    client = httpx.AsyncClient()
    wrapper = RequestWrapper(
        client=client
    )
    transformer = Transformer()

    df = pd.DataFrame()
    year = 2015

    while year <= 2024:
        month = 0
        while month < 12:
            month += 1
            str_month = parse_month_to_string(month=month)

            api_endpoint = build_api_endpoint(
                year=year,
                month=str_month
            )

            raw_response = await wrapper.request(
                method="GET",
                url=api_endpoint,
            )
            if raw_response.status_code == 200:
                print("API 호출 성공")
            else:
                print(f"API 호출 실패: {raw_response.status_code} - {raw_response.body}")

            response_json = raw_response.json()

            info = response_json.get("energyUseDataSummaryInfo")
            if not info:
                continue
            rows = response_json.get("energyUseDataSummaryInfo").get("row")

            if not rows:
                continue

            for row in rows:
                if row.get("MM_TYPE") != "개인":
                    continue
                energy = transformer.transform(row=row, year=year, month=month)
                df = pd.concat([df, pd.DataFrame([energy.model_dump()])], ignore_index=True)

        year += 1

    season_order = ["Spring", "Summer", "Autumn", "Winter"]
    df['season'] = pd.Categorical(df['season'], categories=season_order, ordered=True)

    aggregated_df = df.groupby(['year', 'season'], sort=False).agg({
        'electricity': 'sum',
        'gas': 'sum',
        'water': 'sum',
        'heat': 'sum',
    }).reset_index()
    print(aggregated_df)
    aggregated_df.to_excel("energy.xlsx", index=False)

if __name__ == "__main__":
    asyncio.run(main())