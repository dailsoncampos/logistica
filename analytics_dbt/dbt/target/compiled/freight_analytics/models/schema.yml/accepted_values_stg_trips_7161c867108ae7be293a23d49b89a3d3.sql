
    
    

with all_values as (

    select
        status_entrega as value_field,
        count(*) as n_records

    from "freight"."main_staging"."stg_trips"
    group by status_entrega

)

select *
from all_values
where value_field not in (
    'no_prazo','atraso_leve','atraso_grave'
)


