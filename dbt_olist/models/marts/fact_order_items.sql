select
    i.order_id,
    i.order_item_id,
    o.customer_id,
    i.product_id,
    i.seller_id,
    cast(o.purchased_at as date)  as order_date,
    o.order_status,
    i.price,
    i.freight_value,
    r.review_score,
    case
        when o.delivered_at is null then null
        when o.delivered_at > o.estimated_delivery_at then true
        else false
    end as is_late
from {{ ref('stg_order_items') }} i
join {{ ref('stg_orders') }} o on o.order_id = i.order_id
left join {{ ref('stg_order_reviews') }} r on r.order_id = i.order_id