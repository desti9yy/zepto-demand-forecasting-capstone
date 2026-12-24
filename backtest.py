"""Part C1: backtest the forecast at past origins 94, 113 and 134.

At each origin the forecast is made using only data up to that origin,
then compared with what actually sold in the next 4 weeks. Also compares
against a no-uplift forecast (baseline only, no festival multiplier).
Saves outputs/backtest.csv (360 rows).
"""

import pandas as pd

from forecast import load_data, make_forecast

ORIGINS = [94, 113, 134]


def ape(actual, forecast):
    """Absolute percentage error: |actual - forecast| / actual x 100."""
    return abs(actual - forecast) / actual * 100


def main():
    weekly, calendar = load_data()
    actuals = weekly.set_index(["sku_id", "week_no"])["weekly_units"]
    categories = weekly.drop_duplicates("sku_id").set_index("sku_id")["category"]

    frames = []
    for origin in ORIGINS:
        forecast, _ = make_forecast(weekly, calendar, origin)
        forecast["origin"] = origin
        forecast["actual_units"] = [
            actuals.loc[(row.sku_id, row.week_no)]
            for row in forecast.itertuples()
        ]
        forecast["category"] = forecast["sku_id"].map(categories)
        forecast["no_uplift_units"] = forecast["baseline_units"]
        forecast["ape_model"] = ape(
            forecast["actual_units"], forecast["forecast_units"]
        )
        forecast["ape_no_uplift"] = ape(
            forecast["actual_units"], forecast["no_uplift_units"]
        )
        frames.append(forecast)

    backtest = pd.concat(frames, ignore_index=True)
    columns = [
        "origin", "sku_id", "category", "week_no", "week_start",
        "festival_label", "baseline_units", "multiplier",
        "forecast_units", "no_uplift_units", "actual_units",
        "ape_model", "ape_no_uplift",
    ]
    backtest = backtest[columns]
    backtest.to_csv("outputs/backtest.csv", index=False)
    print(f"backtest rows: {len(backtest)}")
    print(f"MAPE model: {backtest['ape_model'].mean():.2f}%")
    print(f"MAPE no-uplift: {backtest['ape_no_uplift'].mean():.2f}%")
    print("saved outputs/backtest.csv")

    # C3: relative-error band, added to the week 145-148 forecast.
    rel_error = (
        (backtest["actual_units"] - backtest["forecast_units"])
        / backtest["forecast_units"]
    )
    mu, s = rel_error.mean(), rel_error.std(ddof=1)
    forecast = pd.read_csv("outputs/forecast_next4w.csv")
    forecast["lower_units"] = forecast["forecast_units"] * (1 + mu - 1.96 * s)
    forecast["upper_units"] = forecast["forecast_units"] * (1 + mu + 1.96 * s)
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    print(f"band mu={mu:.4f} s={s:.4f}; lower/upper added to forecast")


if __name__ == "__main__":
    main()
