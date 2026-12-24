-- Part A2: weekly demand per SKU.
-- Joins clean daily sales to the calendar so every sale date knows
-- which week it belongs to, then groups by SKU and week.
-- weekly_units = 7 x average of the non-blank daily units_sold (R1),
-- so a blank day is skipped, never treated as zero.
SELECT
    s.sku_id,
    c.week_no,
    c.week_start,
    c.is_festive_week,
    c.festival_label,
    7 * AVG(s.units_sold) AS weekly_units,
    MAX(s.price_inr) AS price_inr
FROM clean_daily_sales s
JOIN calendar c
    ON s.sale_date = c.date
GROUP BY
    s.sku_id,
    c.week_no,
    c.week_start,
    c.is_festive_week,
    c.festival_label
ORDER BY
    s.sku_id,
    c.week_no;
