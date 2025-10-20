from pandas import DataFrame

from src.utils.request_wrapper import RequestWrapper
import httpx
import asyncio
import pandas as pd
import matplotlib.pyplot as plt

from src.utils.transformer import Transformer

pd.set_option('display.max_columns', None)
API_KEY = "6f506567776a6165363243476f7176"
plt.rc('font', family='Gulim')


def plot_seasonal_gas_average(df: DataFrame, suffix: str):
    seasonal_avg = df.groupby("season")["gas"].mean().reindex(["Spring", "Summer", "Autumn", "Winter"])

    plt.figure(figsize=(8, 6))
    bars = plt.bar(seasonal_avg.index, seasonal_avg.values, color='skyblue')

    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, height, f'{height:,.0f}', ha='center', va='bottom', fontsize=10)

    plt.title(f"계절별 가스 사용량 평균 - {suffix}")
    plt.ylabel("가스 사용량 평균")
    plt.xlabel("계절")
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(f"seasonal_gas_avg_{suffix}.png", dpi=300)
    plt.close()

def plot_yearly_total(df: DataFrame, suffix: str):
    yearly_total = (
        df.groupby("year")[["electricity", "gas", "water", "heat"]]
        .sum()
        .sum(axis=1)
        .reset_index(name="total_energy")
    )

    plt.figure(figsize=(10, 6))
    plt.plot(yearly_total["year"], yearly_total["total_energy"], marker='o', color='b', linewidth=2)
    plt.title(f"연도별 에너지 사용 총액 변화 - {suffix}")
    plt.xlabel("연도")
    plt.ylabel("총 에너지 사용량")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"energy_trend_{suffix}.png", dpi=300)
    plt.close()

def parse_month_to_string(month:int) -> str:
    if len(str(month)) == 1:
        return "0" + str(month)
    return str(month)

def build_api_endpoint(year: int, month: str) -> str:
    return f"http://openapi.seoul.go.kr:8088/{API_KEY}/json/energyUseDataSummaryInfo/1/10/{year}/{month}"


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

    aggregated_df = df.groupby(['year', 'season'], sort=False, observed=False).agg({
        'electricity': 'sum',
        'gas': 'sum',
        'water': 'sum',
        'heat': 'sum',
    }).reset_index()
    print(aggregated_df)

    suffix = "test-jaehee"

    plot_yearly_total(df=aggregated_df, suffix=suffix)
    plot_seasonal_gas_average(df=aggregated_df, suffix=suffix)


if __name__ == "__main__":
    asyncio.run(main())