with ranked as (
    select
        order_id,
        cast(review_score as integer)                as review_score,
        cast(review_answer_timestamp as timestamp)   as answered_at,
        row_number() over (
            partition by order_id
            order by cast(review_answer_timestamp as timestamp) desc
        ) as rn
    from {{ source('raw', 'order_reviews') }}
)
select order_id, review_score, answered_at
from ranked
where rn = 1