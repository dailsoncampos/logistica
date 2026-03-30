
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        impacto as value_field,
        count(*) as n_records

    from "freight"."main_staging"."stg_occurrences"
    group by impacto

)

select *
from all_values
where value_field not in (
    'baixo','medio','alto','critico'
)



  
  
      
    ) dbt_internal_test