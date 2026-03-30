
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select frete_reais
from "freight"."main_staging"."stg_trips"
where frete_reais is null



  
  
      
    ) dbt_internal_test