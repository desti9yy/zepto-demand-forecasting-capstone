# Prompt library

## D1. Prompt for the multiplier step (R3 and R4, with the R2 baseline)

**Task:** Write Python (pandas) functions `baseline(weekly, sku_id, week)`,
`festive_multipliers(weekly, origin)` and `make_forecast(weekly, calendar,
origin)` that compute festive multipliers and a 4-week forecast exactly by
the rules in Constraints. Do not use any time-series package.

**Context:** One Mumbai dark-store cluster, 33 SKUs, 144 weeks of history
(week_no 1-144), forecast origin 144, forecast weeks 145-148. Tables:

- `weekly_demand`: sku_id (text, e.g. 'SKU001'), week_no (integer 1-144),
  week_start (date text 'YYYY-MM-DD'), is_festive_week (integer 0/1),
  festival_label (text, blank/NaN in non-festive weeks), weekly_units
  (float), price_inr (integer).
- `sku_master`: sku_id (text), sku_name (text), category (text, 6 values),
  launch_date (date text).
- `calendar`: date (date text), week_start (date text), week_no (integer),
  festival_label (text, blank in non-festive weeks), is_festive_week
  (integer 0/1).

**Constraints:**

- R2 baseline: for SKU and week W, mean weekly_units of its non-festive
  weeks (is_festive_week = 0) among weeks W-12 to W-1. Fewer than 4 such
  weeks means cold-start: return None and exclude the SKU.
- R3 festive ratio: for a festive week W of a qualifying SKU,
  weekly_units of W divided by baseline for W.
- R4 multiplier: for origin O, the multiplier of a (category,
  festival_label) pair is the mean R3 ratio over all qualifying SKUs of
  that category and all festive weeks with that label and week_no <= O.
  Nothing after O may be used anywhere.
- R5 forecast: for week O+h (h = 1 to 4), baseline for week O+1 times the
  multiplier of that week's festival_label, or times 1 if the week has no
  label. value_inr = forecast_units x price_inr.
- Use only the columns listed above. Do not invent columns, tables or
  values.
- List assumptions instead of guessing: if anything above is ambiguous,
  write the assumption you made at the top of your reply rather than
  silently choosing.
- Filter non-festive weeks with is_festive_week = 0, never with
  festival_label = '' (blank labels are NaN/NULL).
- Money is INR. No dollar signs.

**Format:** One Python code block with the three functions, each with a
docstring and snake_case names, no absolute paths, followed by a short
list of the assumptions you made and 3 checks I can run to verify the
output (for example expected row counts).

## D3. Reusable library entry

- **Name:** Festive multiplier and 4-week forecast from weekly demand
- **Use When:** You have a cleaned weekly demand table and need a
  baseline-plus-festival-multiplier forecast for the next 4 weeks from a
  chosen origin week, with cold-start SKUs excluded.
- **Inputs:** {weekly_table}, {sku_master_table}, {calendar_table},
  {origin_week}, {baseline_window_weeks}, {minimum_baseline_weeks}
- **Prompt:** "Write Python (pandas) functions baseline, festive_multipliers
  and make_forecast for {weekly_table} joined to {sku_master_table} for
  category, with festival weeks from {calendar_table}. Baseline for week W
  is the mean weekly_units of non-festive weeks (is_festive_week = 0) among
  the {baseline_window_weeks} weeks before W; a SKU with fewer than
  {minimum_baseline_weeks} such weeks is cold-start and excluded. Festive
  ratio for a festive week is its weekly_units divided by its baseline.
  The multiplier for a (category, festival_label) pair at origin
  {origin_week} is the mean ratio over qualifying SKUs and festive weeks
  with that label and week_no <= {origin_week}; use nothing after the
  origin. Forecast week {origin_week}+h is baseline for {origin_week}+1
  times that week's multiplier, or times 1 with no label. Use only the
  columns I list; list assumptions instead of guessing; money in INR.
  Return one code block with docstrings, then your assumptions and 3
  verification checks with expected numbers."
- **Check Before Sending:**
  - Week numbers checked against the calendar: is the named festival week
    really the week I think it is, not the run-up week before it?
  - Baseline window excludes festive weeks (is_festive_week = 0), and the
    window is the 12 weeks before the forecast week, not before some
    other week.
  - Input is the cleaned table, not the raw table, so duplicate rows and
    entry errors are already removed.
  - Join keys match exactly after cleaning (stripped, uppercased IDs), so
    no rows silently drop out of an inner join; row counts before and
    after the join are stated.
  - Blank values are skipped, not summed as zero (weekly units are
    7 x average of non-blank days).
  - Nothing after the origin week is used in baselines or multipliers.
  - Cold-start rule (minimum baseline weeks) is stated, and excluded SKUs
    are named in the output.
  - Column names, types and output format are listed; the prompt says
    "use only the columns listed" and "list assumptions instead of
    guessing".
- **Last Updated:** 2026-12-24
