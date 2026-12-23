with fact as (select count(*) as n from {{ ref('fact_order_items') }}),
src as (
    select count(*) as n
    from {{ ref('stg_order_items') }} i
    join {{ ref('stg_orders') }} o on o.order_id = i.order_id
)
select fact.n as fact_rows, src.n as source_rows
from fact, src
where fact.n <> src.n