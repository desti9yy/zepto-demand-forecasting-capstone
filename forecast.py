"""Part B: festive-uplift forecast.

Method (brief rules R2-R5):
- Baseline for a week = mean weekly_units of the non-festive weeks among
  the previous 12 weeks. A SKU needs at least 4 such weeks, otherwise it
  is cold-start and left out of the main forecast.
- For every past festive week, ratio = weekly_units / baseline of that
  week. The multiplier for a (category, festival) pair is the mean ratio
  over qualifying SKUs and festive weeks with that label, using only
  weeks up to the forecast origin.
- Forecast for week origin+h = baseline for origin+1 x that week's
  festival multiplier (x1 when the week has no festival label).
  INR value = forecast units x price_inr.

Run directly to forecast weeks 145-148 from origin 144 and save
outputs/forecast_next4w.csv.
"""

import pandas as pd

WEEKLY = "data/weekly_demand.csv"
MASTER = "data/sku_master.csv"
CALENDAR = "data/calendar.csv"


def load_data():
    """Load weekly demand (with category) and the calendar."""
    weekly = pd.read_csv(WEEKLY)
    master = pd.read_csv(MASTER)[["sku_id", "category"]]
    weekly = weekly.merge(master, on="sku_id", how="left")
    calendar = pd.read_csv(CALENDAR)
    return weekly, calendar


def baseline(weekly, sku_id, week):
    """Baseline units for one SKU in one week (R2).

    Mean weekly_units of non-festive weeks among weeks week-12..week-1.
    Returns None when fewer than 4 such weeks exist (cold-start).
    """
    window = weekly[
        (weekly["sku_id"] == sku_id)
        & (weekly["week_no"] >= week - 12)
        & (weekly["week_no"] <= week - 1)
        & (weekly["is_festive_week"] == 0)
    ]
    if len(window) < 4:
        return None
    return window["weekly_units"].mean()


def festive_multipliers(weekly, origin):
    """Multiplier per (category, festival_label) using weeks <= origin (R3, R4)."""
    festive = weekly[
        (weekly["is_festive_week"] == 1) & (weekly["week_no"] <= origin)
    ]
    ratios = []
    for row in festive.itertuples():
        base = baseline(weekly, row.sku_id, row.week_no)
        if base is None or base == 0:
            continue
        ratios.append(
            {
                "category": row.category,
                "festival_label": row.festival_label,
                "ratio": row.weekly_units / base,
            }
        )
    ratios = pd.DataFrame(ratios)
    return ratios.groupby(["category", "festival_label"])["ratio"].mean()


def make_forecast(weekly, calendar, origin):
    """Forecast weeks origin+1..origin+4 for every qualifying SKU (R5).

    Returns (forecast DataFrame, list of cold-start SKUs omitted).
    """
    multipliers = festive_multipliers(weekly, origin)
    weeks = (
        calendar[calendar["week_no"].between(origin + 1, origin + 4)]
        .drop_duplicates("week_no")
        .sort_values("week_no")
    )
    rows = []
    cold_start = []
    for sku_id in sorted(weekly["sku_id"].unique()):
        base = baseline(weekly, sku_id, origin + 1)
        if base is None:
            cold_start.append(sku_id)
            continue
        sku_rows = weekly[weekly["sku_id"] == sku_id]
        category = sku_rows["category"].iloc[0]
        price = sku_rows["price_inr"].iloc[0]
        for week in weeks.itertuples():
            label = week.festival_label
            if pd.isna(label):
                multiplier = 1.0
            else:
                multiplier = multipliers.get((category, label), 1.0)
            forecast_units = base * multiplier
            rows.append(
                {
                    "sku_id": sku_id,
                    "week_no": week.week_no,
                    "week_start": week.week_start,
                    "festival_label": label,
                    "baseline_units": base,
                    "multiplier": multiplier,
                    "forecast_units": forecast_units,
                    "price_inr": price,
                    "value_inr": forecast_units * price,
                }
            )
    return pd.DataFrame(rows), cold_start


def make_cold_start_forecast(weekly, calendar, origin, cold_start):
    """E3(b): forecast cold-start SKUs from their own non-festive weeks.

    Baseline is the mean of the SKU's own non-festive weeks (n_weeks of
    them, fewer than 4), times the Part B category multipliers.
    """
    multipliers = festive_multipliers(weekly, origin)
    weeks = (
        calendar[calendar["week_no"].between(origin + 1, origin + 4)]
        .drop_duplicates("week_no")
        .sort_values("week_no")
    )
    rows = []
    for sku_id in cold_start:
        sku_rows = weekly[weekly["sku_id"] == sku_id]
        non_festive = sku_rows[sku_rows["is_festive_week"] == 0]
        base = non_festive["weekly_units"].mean()
        category = sku_rows["category"].iloc[0]
        price = sku_rows["price_inr"].iloc[0]
        for week in weeks.itertuples():
            label = week.festival_label
            if pd.isna(label):
                multiplier = 1.0
            else:
                multiplier = multipliers.get((category, label), 1.0)
            forecast_units = base * multiplier
            rows.append(
                {
                    "sku_id": sku_id,
                    "week_no": week.week_no,
                    "festival_label": label,
                    "n_weeks": len(non_festive),
                    "baseline_units": base,
                    "multiplier": multiplier,
                    "forecast_units": forecast_units,
                    "price_inr": price,
                    "value_inr": forecast_units * price,
                }
            )
    return pd.DataFrame(rows)


def main():
    weekly, calendar = load_data()
    origin = 144
    forecast, cold_start = make_forecast(weekly, calendar, origin)
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    print(f"forecast rows: {len(forecast)}")
    print(f"cold-start SKUs omitted: {', '.join(cold_start)}")
    summary = forecast.groupby(["week_no", "festival_label"], dropna=False)[
        ["forecast_units", "value_inr"]
    ].sum()
    print(summary.to_string())
    print("saved outputs/forecast_next4w.csv")
    cold = make_cold_start_forecast(weekly, calendar, origin, cold_start)
    cold.to_csv("outputs/forecast_cold_start.csv", index=False)
    print(f"cold-start forecast rows: {len(cold)}")
    print("saved outputs/forecast_cold_start.csv")


if __name__ == "__main__":
    main()
