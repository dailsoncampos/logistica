
    
    

with all_values as (

    select
        impacto as value_field,
        count(*) as n_records

    from "freight"."main_staging"."stg_occurrences"
    group by impacto

)

select *
from all_values
where value_field not in (
    'baixo','medio','alto','critico'
)


