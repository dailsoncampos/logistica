
  
  create view "freight"."main_staging"."stg_fleet__dbt_tmp" as (
    -- models/staging/stg_fleet.sql
with source as (select * from raw.raw_fleet)
select
    veiculo_id,
    placa,
    tipo_veiculo,
    cast(capacidade_ton       as double) as capacidade_ton,
    cast(consumo_ref_kmL      as double) as consumo_ref_kml,
    cast(custo_manut_km       as double) as custo_manut_km,
    cast(depreciacao_mensal   as double) as depreciacao_mensal,
    marca,
    modelo,
    cast(ano_fabricacao       as integer) as ano_fabricacao,
    cast(ano_modelo           as integer) as ano_modelo,
    cast(km_total_odometro    as bigint)  as km_total_odometro,
    status,
    filial_uf,
    filial_municipio,
    cast(filial_ibge          as bigint)  as filial_ibge,
    cast(date(data_aquisicao) as date)    as data_aquisicao,
    date_part('year', current_date) - ano_fabricacao as idade_anos
from source
where veiculo_id is not null
  );
