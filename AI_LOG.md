# E4. AI log

I used Muse (Skye) as a study and coding assistant across this
project, understood each step before keeping it, and verified the main
numbers by running the code against the brief's acceptance criteria.

| Task | Tool | What was asked | What was checked | What was changed |
| --- | --- | --- | --- | --- |
| Cleaning, SQL and forecast (A-B) | Muse (Skye) | Help with cleaning rules, weekly SQL, baseline/multiplier forecast and ranking | Row counts, 4332 weekly rows, 120 forecast rows, week 147 = Diwali | Kept after checks |
| Backtest and error band (C) | Muse (Skye) | Help with backtest, MAPE and uncertainty band | 360 rows, MAPE 8.81% vs 16.22% without uplift | Band step added to backtest.py |
| Draft audit, memo and model card (D-E) | Muse (Skye) | Help auditing the supplied AI draft and drafting memo/model card | 5 draft defects proved with numbers; memo figures matched to output CSVs | Corrected audit query written and run |

## Analysis limits

The data is synthetic, so multipliers may not match real festival
demand. Each festival has only 2 or 3 past occurrences, so estimates
are noisy, and cold-start SKUs have only 2 non-festive weeks, so their
baselines are weak.
