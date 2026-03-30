
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        classificacao as value_field,
        count(*) as n_records

    from "freight"."main_intermediate"."int_driver_score"
    group by classificacao

)

select *
from all_values
where value_field not in (
    'Excelente','Bom','Regular','Atenção'
)



  
  
      
    ) dbt_internal_test