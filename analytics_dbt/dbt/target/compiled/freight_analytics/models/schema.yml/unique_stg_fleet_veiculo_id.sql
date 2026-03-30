
    
    

select
    veiculo_id as unique_field,
    count(*) as n_records

from "freight"."main_staging"."stg_fleet"
where veiculo_id is not null
group by veiculo_id
having count(*) > 1


