
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select motorista_id
from "freight"."main_intermediate"."int_driver_score"
where motorista_id is null



  
  
      
    ) dbt_internal_test