
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select abastecimento_id
from "freight"."main_staging"."stg_refueling"
where abastecimento_id is null



  
  
      
    ) dbt_internal_test