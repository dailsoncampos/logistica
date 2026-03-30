
    
    

with all_values as (

    select
        status as value_field,
        count(*) as n_records

    from "freight"."main_staging"."stg_fleet"
    group by status

)

select *
from all_values
where value_field not in (
    'ativo','manutencao','baixado'
)


