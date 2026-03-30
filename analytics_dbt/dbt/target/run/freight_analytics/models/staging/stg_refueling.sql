
  
  create view "freight"."main_staging"."stg_refueling__dbt_tmp" as (
    -- models/staging/stg_refueling.sql
with source as (select * from raw.raw_refueling)
select
    abastecimento_id,
    viagem_id,
    veiculo_id,
    motorista_id,
    cast(data_abastecimento as timestamp) as data_abastecimento,
    uf_posto,
    rede_posto,
    cast(litros       as double) as litros,
    cast(preco_litro  as double) as preco_litro,
    cast(custo_total  as double) as custo_total,
    tipo_diesel,
    date_trunc('month', cast(data_abastecimento as timestamp)) as mes_referencia
from source
where abastecimento_id is not null
  and litros > 0
  and custo_total > 0
  );
