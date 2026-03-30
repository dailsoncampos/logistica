
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        cnh_categoria as value_field,
        count(*) as n_records

    from "freight"."main_staging"."stg_drivers"
    group by cnh_categoria

)

select *
from all_values
where value_field not in (
    'C','D','E'
)



  
  
      
    ) dbt_internal_test