
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

select
    motorista_id as unique_field,
    count(*) as n_records

from "freight"."main_staging"."stg_drivers"
where motorista_id is not null
group by motorista_id
having count(*) > 1



  
  
      
    ) dbt_internal_test