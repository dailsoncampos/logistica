
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select mes_referencia
from "freight"."main_intermediate"."int_cpk_per_vehicle"
where mes_referencia is null



  
  
      
    ) dbt_internal_test