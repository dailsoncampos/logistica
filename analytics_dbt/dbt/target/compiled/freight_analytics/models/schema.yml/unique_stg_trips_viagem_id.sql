
    
    

select
    viagem_id as unique_field,
    count(*) as n_records

from "freight"."main_staging"."stg_trips"
where viagem_id is not null
group by viagem_id
having count(*) > 1


