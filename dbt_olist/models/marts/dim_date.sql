select
    cast(d as date)                    as date_day,
    cast(extract(year from d) as integer)  as year,
    cast(extract(month from d) as integer) as month,
    to_char(d, 'YYYY-MM')              as year_month
from generate_series('2016-09-01'::date, '2018-10-31'::date, interval '1 day') as d