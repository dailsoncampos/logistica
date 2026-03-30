
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select trimestre
from "freight"."main_intermediate"."int_driver_score"
where trimestre is null



  
  
      
    ) dbt_internal_test