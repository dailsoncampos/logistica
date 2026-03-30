
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select veiculo_id
from "freight"."main_intermediate"."int_cpk_per_vehicle"
where veiculo_id is null



  
  
      
    ) dbt_internal_test