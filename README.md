# Zepto — SKU-Level Demand-Forecasting Model

Forecast of SKU-level weekly demand for one Mumbai dark-store cluster for
weeks 145–148 (6 October – 2 November 2025), the four weeks around Diwali,
with an honest error statement from backtesting.

In this project I cleaned the raw daily sales data (Part A), built the
baseline-plus-festival-multiplier forecast in Python and SQL (Part B),
backtested it at three past origins to measure its error honestly
(Part C), audited a supplied AI draft and found five defects in it
(Part D), and wrote the decision memo, model card and cold-start
forecast (Part E). Every number in this README comes from running the
scripts in the order given in E5, and I verified each one against the
brief's acceptance criteria.

## A3. Data-quality log

`clean_data.py` reads `data/raw_daily_sales.csv` (30,374 rows, 96 distinct
`sku_id` values) and applies the five rules in order:

| Rule | What it does | Rows affected | Proof check |
| --- | --- | --- | --- |
| 1. Drop exact duplicates | Removes rows that are identical in every column | 50 rows removed, 30,374 → 30,324 | Row count printed before/after |
| 2. Strip + uppercase `sku_id` | `' sku007 '` and `'SKU007'` become the same product | Distinct SKU IDs 96 → 33, no rows removed | Distinct count printed before/after |
| 3. Price to `price_inr` | Text like `₹560` / `Rs. 560` becomes the whole number 560 | All 30,324 rows, new column | Prices range INR 85–1,070, 29 distinct values, no text left |
| 4. Blank entry errors | `units_sold` above 1000 is set blank (largest was 8,294, not a real day's sales) | 12 values blanked | Count of values above 1000 printed |
| 5. Keep blanks blank | Blank `units_sold` is never filled with zero | 254 blanks kept (242 already blank + 12 from rule 4) | Blank count printed at the end |

Why blank stays blank: blank means "we do not know how much sold that
day", while zero means "nothing sold". Filling blanks with zero would
make those days look like zero-sales days and pull every weekly average
and forecast down. Instead, weekly demand (R1) averages only the
non-blank days and multiplies by 7, so a missing day does not shrink
the week.

## B3. Top 3 SKUs per category by 4-week forecast value

Output of `sql/02_rank_forecast.sql` (CTEs + `RANK()` window function,
share from a window sum over each category):

| category | rank | sku_id | forecast_units_4w | value_inr_4w | share_of_category_pct |
| --- | --- | --- | --- | --- | --- |
| Beverages | 1 | SKU025 | 3881.6 | 1009205 | 30.5 |
| Beverages | 2 | SKU024 | 2607.2 | 860389 | 26.0 |
| Beverages | 3 | SKU022 | 4907.6 | 760681 | 23.0 |
| Diyas & Decor | 1 | SKU012 | 2230.6 | 1070670 | 37.1 |
| Diyas & Decor | 2 | SKU011 | 1641.5 | 878183 | 30.4 |
| Diyas & Decor | 3 | SKU015 | 1617.2 | 363876 | 12.6 |
| Dry Fruits | 1 | SKU006 | 1811.9 | 1938768 | 24.5 |
| Dry Fruits | 2 | SKU007 | 1830.2 | 1894293 | 23.9 |
| Dry Fruits | 3 | SKU008 | 1749.1 | 1609152 | 20.3 |
| Snacks | 1 | SKU016 | 6054.0 | 1119986 | 36.6 |
| Snacks | 2 | SKU020 | 3286.6 | 591581 | 19.4 |
| Snacks | 3 | SKU018 | 4530.7 | 475725 | 15.6 |
| Staples | 1 | SKU029 | 5475.4 | 3449487 | 28.4 |
| Staples | 2 | SKU026 | 3447.4 | 2982038 | 24.6 |
| Staples | 3 | SKU030 | 4818.3 | 2794611 | 23.0 |
| Sweets | 1 | SKU005 | 2344.6 | 1582579 | 27.9 |
| Sweets | 2 | SKU004 | 2830.3 | 1273620 | 22.5 |
| Sweets | 3 | SKU002 | 1520.1 | 1254076 | 22.1 |

## C2. Backtest accuracy (MAPE)

Backtest at origins 94, 113, 134 (`backtest.py`, 360 rows). MAPE is the
mean absolute percentage error against actual weekly units.

| Slice | Model MAPE | No-uplift MAPE |
| --- | --- | --- |
| Overall | 8.81% | 16.22% |
| Festive weeks (150 rows) | 10.39% | 28.17% |
| Non-festive weeks (210 rows) | 7.69% | 7.69% |
| Beverages | 7.93% | 11.05% |
| Diyas & Decor | 10.07% | 20.11% |
| Dry Fruits | 10.10% | 18.59% |
| Snacks | 8.70% | 16.27% |
| Staples | 8.17% | 9.21% |
| Sweets | 7.92% | 22.10% |

- Overall, the festive-uplift model (8.81%) is far more accurate than
  forecasting the plain baseline every week (16.22%).
- In festive weeks the multiplier is doing the work: 10.39% error with
  it versus 28.17% without, because baseline alone misses the festival
  surge almost entirely.
- In non-festive weeks both are identical (7.69%), as expected, since
  the multiplier is 1 and the two forecasts are the same number.
- By category, Sweets gains most from the multiplier (22.10% down to
  7.92%) and Staples least (9.21% to 8.17%), matching how festival-driven
  each category is; Diyas & Decor and Dry Fruits remain the hardest to
  forecast even with the multiplier (about 10.1% each).

## C3. Error bounds

Relative error e = (actual - forecast) / forecast over the 360 backtest
rows: mean mu = 0.0192, standard deviation s = 0.1115.

- 66.9% of errors fall within mu +/- 1s, close to the empirical-rule
  expectation of about 68%.
- 96.9% fall within mu +/- 2s, close to the empirical-rule expectation
  of about 95%.
- 96.7% of actuals fall inside forecast x (1 + mu +/- 1.96s), i.e.
  between 0.801x and 1.238x the forecast.
- Verdict: the errors behave close to the empirical rule, so the band
  forecast x (1 + mu +/- 1.96s) is an honest roughly-95% range; the
  small positive mu (0.0192) means the model under-forecasts by about
  2% on average.

`lower_units` and `upper_units` using this band are added to
`outputs/forecast_next4w.csv`.

## E3. Cold-start SKUs (SKU031-SKU033)

(a) `sql/03_cold_start.sql` lists SKUs with fewer than 4 non-festive weeks
in weeks 133-144: SKU031 (2), SKU032 (2), SKU033 (2). No other SKU is
listed.

(b) `outputs/forecast_cold_start.csv` has 12 rows (3 SKUs x weeks
145-148), each SKU's own non-festive baseline (n = 2 weeks) times the
Part B category multipliers. Their 4-week total is 8,748 units,
INR 4,043,766, kept separate from the main cluster forecast.

(c) Reality check on Navratri weeks 143-144, predicted = own baseline x
category Navratri multiplier (Sweets 1.248, Diyas & Decor 1.108). Note
the multipliers already include these two weeks for the 30 main SKUs,
so this check is partly in-sample and flatters the forecast.

| sku_id | week_no | predicted | actual | ape % |
| --- | --- | --- | --- | --- |
| SKU031 | 143 | 764.8 | 886 | 13.68 |
| SKU031 | 144 | 764.8 | 718 | 6.51 |
| SKU032 | 143 | 630.7 | 804 | 21.56 |
| SKU032 | 144 | 630.7 | 791 | 20.27 |
| SKU033 | 143 | 337.4 | 409 | 17.51 |
| SKU033 | 144 | 337.4 | 370 | 8.81 |

All 6 actuals came in above prediction, so these baselines may already
understate the new SKUs; cause unknown from 2 weeks of data.

(d) Baseline intervals, baseline +/- 1.96 x (SD / sqrt(n)), sample SD:

| sku_id | n | baseline | SD | interval |
| --- | --- | --- | --- | --- |
| SKU031 | 2 | 613.0 | 59.4 | 530.7 to 695.3 |
| SKU032 | 2 | 505.5 | 84.1 | 388.9 to 622.1 |
| SKU033 | 2 | 304.5 | 43.1 | 244.7 to 364.3 |

Trust these three far less than the 30 main SKUs: each baseline rests on
a sample size of only n = 2 non-festive weeks, against 8 or more for
main SKUs. With n = 2 a t-multiplier (12.71 rather than 1.96) would make
each interval about 6.5 times wider, so these intervals are optimistic.
Order conservatively and re-forecast after Diwali week actuals arrive.

## E2. Model card

Forecast: weekly units and INR value per SKU for weeks 145-148
(6 Oct - 2 Nov 2025), 30 established SKUs, plus a separate cold-start
forecast for SKU031-SKU033. Data: synthetic daily sales from
`generate_data.py`, 2 Jan 2023 - 5 Oct 2025 (144 weeks), cleaned in
Part A; not real Zepto data.

Method in five lines:
1. Clean daily sales (dedupe, fix SKU IDs, numeric price, blank errors).
2. Weekly units = 7 x average of non-blank daily units (SQL).
3. Baseline = mean of non-festive weeks among the previous 12 (R2).
4. Category-festival multiplier = mean past festive ratio (R3, R4).
5. Forecast = baseline x multiplier; INR = units x price (R5).

Accuracy: backtest MAPE 8.81% overall (10.39% festive, 7.69%
non-festive) against 16.22% for no-uplift; relative-error band
0.801x-1.238x held 96.7% of backtest actuals (C2, C3).

Drift risks and re-fit triggers:
- Latest 4 weeks' average ape above 1.5 x 8.81% (13.2%): re-fit
  multipliers before the next order.
- Any category's festive ape above 15% in a festival week: re-estimate
  that category's multipliers with the new occurrence included.
- Baseline shift: 4-week mean weekly units moving more than 20% from
  the baseline used: rebuild baselines and check for a level change.

Limitations: the data is synthetic, so multipliers describe the
generator, not real shoppers; each festival has only 2 or 3 past
occurrences, so multipliers are averages of very few events; the model
has no price, promotion, stock-out or competitor effects, and cold-start
baselines rest on n = 2 weeks.

## E5. Run order

From a clean checkout, in this order:

```bash
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python backtest.py
python run_sql.py sql/02_rank_forecast.sql
python run_sql.py sql/03_cold_start.sql
```

Pasted output of the main scripts:

```text
30374 raw rows written
raw: rows=30374, distinct_sku=96
rule 1 drop duplicates: rows=30324, distinct_sku=96
rule 2 strip + upper sku_id: rows=30324, distinct_sku=33
rule 3 price_inr: rows=30324, distinct_sku=33
rule 4 blanked 12 values above 1000
rule 5 blank units_sold kept blank: 254
saved data/clean_daily_sales.csv: rows=30324
forecast rows: 120
cold-start SKUs omitted: SKU031, SKU032, SKU033
week 145: 17603.7 units, INR 6908891
week 146 Diwali run-up: 23751.0 units, INR 9592995
week 147 Diwali: 29851.7 units, INR 12222899
week 148 Post-Diwali: 16500.8 units, INR 6245979
cold-start forecast rows: 12
backtest rows: 360
MAPE model: 8.81%
MAPE no-uplift: 16.22%
band mu=0.0192 s=0.1115; lower/upper added to forecast
```
