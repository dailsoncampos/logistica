
    
    

select
    abastecimento_id as unique_field,
    count(*) as n_records

from "freight"."main_staging"."stg_refueling"
where abastecimento_id is not null
group by abastecimento_id
having count(*) > 1


