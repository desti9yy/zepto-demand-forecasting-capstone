# D2. Audit of the supplied AI draft

The draft was asked for, per category, the Diwali-week uplift for 2024:
Diwali-week units divided by the average weekly units of the 12 weeks
before it, excluding festive weeks. Running it on the raw tables gives:

| category | diwali_week_units | base_units | uplift |
| --- | --- | --- | --- |
| Beverages | 3415 | 3036 | 1.12 |
| Diyas & Decor | 1905 | 1280 | 1.49 |
| Dry Fruits | 1953 | 1192 | 1.64 |
| Snacks | 4829 | 3545 | 1.36 |
| Staples | 4112 | 4034 | 1.02 |
| Sweets | 2362 | 1600 | 1.48 |

## Defects found

1. **Wrong week.** The draft reads week 95, but in `calendar.csv` week 95
   (starting 2024-10-21) is labelled "Diwali run-up"; Diwali 2024 is
   week 96 (starting 2024-10-28). Proof: the calendar rows for weeks
   95 and 96. Fix: `WHERE w.week_no = 96`, and the 12 baseline weeks
   become 84 to 95.

2. **Festive weeks left in the baseline.** The question says to exclude
   festive weeks, but the draft averages all of weeks 83-94, of which 4
   are festive: week 86 Raksha Bandhan, week 88 Ganesh Chaturthi, weeks
   92-93 Navratri. Those inflated weeks raise the baseline and shrink
   the uplift. Fix: add `AND is_festive_week = 0` (filter on the flag,
   not on `festival_label = ''`, which is NULL in SQLite).

3. **Raw table with an exact-match join loses rows.** The draft joins
   `raw_daily_sales` to `sku_master` on `sku_id` exactly, but raw IDs
   include forms like `' sku007 '` and `'sku007'`. Only 28,225 of 30,374
   raw rows match a master ID exactly, so 2,149 rows (7.1%) silently
   drop out of the INNER JOIN. Fix: use the cleaned tables from Part A
   (`weekly_demand`, built from `clean_daily_sales` where IDs are
   stripped and uppercased, 33 distinct SKUs).

4. **Duplicates and entry errors counted as sales.** The raw table still
   contains 50 exact duplicate rows and 12 entry errors with
   `units_sold` above 1000 (largest 8,294). `SUM(d.units_sold)` counts
   all of them. Fix: Part A's cleaning removes the duplicates and
   blanks the entry errors before any summing.

5. **SUM over blank days understates a week.** 242 raw rows have blank
   `units_sold`. A plain daily SUM treats a blank day as 0 sold, so a
   week with a missing day looks smaller than it was. Fix: use R1
   weekly units from `weekly_demand` (7 x average of non-blank days),
   which skips blank days instead of zeroing them.

## Corrected query (on the cleaned weekly table)

```sql
WITH wk AS (
    SELECT m.category, w.week_no, w.is_festive_week,
           SUM(w.weekly_units) AS units
    FROM weekly_demand w
    JOIN sku_master m ON w.sku_id = m.sku_id
    GROUP BY m.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT category, AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0
    GROUP BY category
)
SELECT w.category, ROUND(w.units, 0) AS diwali_week_units,
       ROUND(b.base_units, 0) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
JOIN base b ON w.category = b.category
WHERE w.week_no = 96
ORDER BY w.category;
```

## Before and after

| category | draft uplift | corrected uplift |
| --- | --- | --- |
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

The corrected uplifts are higher mainly because the draft measured the
quieter Diwali run-up week instead of Diwali itself, and because its
baseline was inflated by four festive weeks; cleaning (recovering the
2,149 lost rows and removing duplicates, entry errors and blank-day
undercounting) moves the levels further, most visibly for
Diyas & Decor, whose true Diwali uplift is 3.22, not 1.49.
