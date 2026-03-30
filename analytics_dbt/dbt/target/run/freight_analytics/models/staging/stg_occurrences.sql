
  
  create view "freight"."main_staging"."stg_occurrences__dbt_tmp" as (
    -- models/staging/stg_occurrences.sql
with source as (select * from raw.raw_occurrences)
select
    ocorrencia_id,
    viagem_id,
    veiculo_id,
    motorista_id,
    cast(data_ocorrencia as timestamp) as data_ocorrencia,
    tipo_ocorrencia,
    impacto,
    cast(custo_estimado as double) as custo_estimado,
    uf_ocorrencia,
    corredor,
    cast(resolvida as boolean) as resolvida,
    date_trunc('month', cast(data_ocorrencia as timestamp)) as mes_referencia,
    -- flag de sinistro grave (alto/crítico)
    impacto in ('alto', 'critico') as sinistro_grave
from source
where ocorrencia_id is not null
  );
