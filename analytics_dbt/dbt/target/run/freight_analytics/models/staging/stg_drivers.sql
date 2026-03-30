
  
  create view "freight"."main_staging"."stg_drivers__dbt_tmp" as (
    -- models/staging/stg_drivers.sql
with source as (select * from raw.raw_drivers)
select
    motorista_id,
    nome,
    sexo,
    cast(date(data_nascimento) as date) as data_nascimento,
    cnh_categoria,
    cast(date(cnh_validade)    as date) as cnh_validade,
    cast(mopp as boolean)               as mopp,
    cast(date(data_admissao)   as date) as data_admissao,
    filial_uf,
    filial_municipio,
    perfil_risco,
    cast(pontos_cnh as integer)         as pontos_cnh,
    status,
    -- tempo de empresa em meses
    datediff('month',
        cast(date(data_admissao) as date),
        current_date
    ) as tempo_empresa_meses,
    -- CNH vencida?
    cast(date(cnh_validade) as date) < current_date as cnh_vencida
from source
where motorista_id is not null
  );
