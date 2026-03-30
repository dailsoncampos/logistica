
  
  create view "freight"."main_staging"."stg_maintenance__dbt_tmp" as (
    -- models/staging/stg_maintenance.sql
with source as (select * from raw.raw_maintenance)
select
    manutencao_id,
    veiculo_id,
    tipo,
    cast(date(data_entrada)  as date)   as data_entrada,
    cast(date(data_saida)    as date)   as data_saida,
    cast(custo_reais         as double) as custo_reais,
    oficina,
    cast(km_veiculo          as bigint) as km_veiculo,
    descricao,
    -- tempo de imobilização em horas
    datediff('hour',
        cast(date(data_entrada) as timestamp),
        cast(date(data_saida)   as timestamp)
    ) as horas_imobilizado,
    tipo in ('Corretiva leve', 'Corretiva grave') as corretiva,
    date_trunc('month', cast(date(data_entrada) as timestamp)) as mes_referencia
from source
where manutencao_id is not null
  and custo_reais >= 0
  );
