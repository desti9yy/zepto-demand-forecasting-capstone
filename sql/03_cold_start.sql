-- Part E3(a): cold-start SKUs.
-- Lists every SKU with fewer than 4 non-festive weeks in weeks 133-144,
-- the baseline window for the week-145 forecast (R2).
SELECT
    m.sku_id,
    COUNT(w.week_no) AS non_festive_weeks_133_144
FROM sku_master m
LEFT JOIN weekly_demand w
    ON w.sku_id = m.sku_id
    AND w.week_no BETWEEN 133 AND 144
    AND w.is_festive_week = 0
GROUP BY m.sku_id
HAVING COUNT(w.week_no) < 4
ORDER BY m.sku_id;
