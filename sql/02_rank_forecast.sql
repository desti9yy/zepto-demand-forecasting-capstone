-- Part B3: top 3 SKUs per category by 4-week forecast INR value,
-- with each SKU's share of its category's total forecast value.
WITH sku_value AS (
    SELECT
        f.sku_id,
        m.category,
        SUM(f.forecast_units) AS forecast_units_4w,
        SUM(f.value_inr) AS value_inr_4w
    FROM forecast_next4w f
    JOIN sku_master m
        ON f.sku_id = m.sku_id
    GROUP BY f.sku_id, m.category
),
ranked AS (
    SELECT
        sku_id,
        category,
        forecast_units_4w,
        value_inr_4w,
        RANK() OVER (
            PARTITION BY category
            ORDER BY value_inr_4w DESC
        ) AS rank_in_category,
        value_inr_4w / SUM(value_inr_4w) OVER (PARTITION BY category)
            AS share_of_category
    FROM sku_value
)
SELECT
    category,
    rank_in_category,
    sku_id,
    ROUND(forecast_units_4w, 1) AS forecast_units_4w,
    ROUND(value_inr_4w, 0) AS value_inr_4w,
    ROUND(100 * share_of_category, 1) AS share_of_category_pct
FROM ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;
