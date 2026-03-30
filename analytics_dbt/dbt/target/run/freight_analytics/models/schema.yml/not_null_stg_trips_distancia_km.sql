
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select distancia_km
from "freight"."main_staging"."stg_trips"
where distancia_km is null



  
  
      
    ) dbt_internal_test