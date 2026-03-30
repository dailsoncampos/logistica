
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select viagem_id
from "freight"."main_staging"."stg_trips"
where viagem_id is null



  
  
      
    ) dbt_internal_test