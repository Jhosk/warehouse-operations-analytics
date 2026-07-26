-- Generic SQL example for a warehouse analytics model.
-- Table and column names are synthetic.

WITH received AS (
    SELECT
        po_number,
        sku,
        SUM(quantity_received) AS quantity_received,
        AVG(DATEDIFF(minute, dock_arrival_at, stocked_at)) / 60.0
            AS average_dock_to_stock_hours
    FROM fact_receipts
    GROUP BY po_number, sku
)
SELECT
    po.po_number,
    po.vendor,
    po.sku,
    po.quantity_ordered,
    COALESCE(rcv.quantity_received, 0) AS quantity_received,
    COALESCE(rcv.quantity_received, 0) - po.quantity_ordered AS variance,
    CASE
        WHEN COALESCE(rcv.quantity_received, 0) = po.quantity_ordered THEN 'matched'
        WHEN COALESCE(rcv.quantity_received, 0) = 0 THEN 'not_received'
        WHEN COALESCE(rcv.quantity_received, 0) < po.quantity_ordered THEN 'short'
        ELSE 'over'
    END AS receiving_status,
    rcv.average_dock_to_stock_hours
FROM fact_purchase_order_lines AS po
LEFT JOIN received AS rcv
    ON po.po_number = rcv.po_number
   AND po.sku = rcv.sku;
