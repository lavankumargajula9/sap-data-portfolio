WITH keys AS (
    SELECT order_id, item FROM source
    UNION
    SELECT order_id, item FROM target
)
SELECT k.order_id, k.item, s.currency AS source_currency,
       t.currency AS target_currency, s.cents AS source_cents,
       t.cents AS target_cents,
       CASE WHEN s.item IS NULL THEN 'extra'
            WHEN t.item IS NULL THEN 'missing'
            WHEN s.currency <> t.currency THEN 'currency_mismatch'
            WHEN s.cents <> t.cents THEN 'amount_mismatch'
            ELSE 'matched' END AS status
FROM keys k
LEFT JOIN source s USING(order_id, item)
LEFT JOIN target t ON k.order_id=t.order_id AND k.item=t.item
ORDER BY k.order_id,k.item;
