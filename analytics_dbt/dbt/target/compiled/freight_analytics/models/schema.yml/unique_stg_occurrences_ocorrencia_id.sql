
    
    

select
    ocorrencia_id as unique_field,
    count(*) as n_records

from "freight"."main_staging"."stg_occurrences"
where ocorrencia_id is not null
group by ocorrencia_id
having count(*) > 1


