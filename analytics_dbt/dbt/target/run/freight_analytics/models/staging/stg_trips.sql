
  
  create view "freight"."main_staging"."stg_trips__dbt_tmp" as (
    -- models/staging/stg_trips.sql
-- Limpa e tipar os dados brutos de viagens.
-- Converte strings ISO para timestamps, garante tipos numéricos
-- e adiciona colunas derivadas simples de data.

with source as (
    select * from raw.raw_trips
),

renamed as (
    select
        viagem_id,

        -- timestamps
        cast(data_saida   as timestamp) as data_saida,
        cast(data_chegada as timestamp) as data_chegada,

        -- chaves
        veiculo_id,
        motorista_id,

        -- dimensões de veículo
        tipo_veiculo,

        -- dimensões de cliente
        cliente_nome,
        cliente_segmento,
        cast(sla_dias as integer) as sla_dias,

        -- origem
        origem_municipio,
        origem_uf,
        cast(origem_ibge as bigint) as origem_ibge,
        cast(origem_lat  as double) as origem_lat,
        cast(origem_lon  as double) as origem_lon,

        -- destino
        destino_municipio,
        destino_uf,
        cast(destino_ibge as bigint) as destino_ibge,
        cast(destino_lat  as double) as destino_lat,
        cast(destino_lon  as double) as destino_lon,

        -- logística
        cast(distancia_km        as double) as distancia_km,
        tipo_carga,
        cast(peso_ton            as double) as peso_ton,
        cast(valor_nf_reais      as double) as valor_nf_reais,
        cast(frete_reais         as double) as frete_reais,

        -- combustível
        cast(consumo_real_kmL    as double) as consumo_real_kml,
        cast(consumo_ref_kmL     as double) as consumo_ref_kml,
        cast(litros_consumidos   as double) as litros_consumidos,

        -- tempo
        cast(duracao_estimada_h  as double) as duracao_estimada_h,
        cast(duracao_real_h      as double) as duracao_real_h,
        cast(atraso_h            as double) as atraso_h,

        -- status
        status_entrega,
        perfil_motorista,
        corredor,

        -- colunas de partição derivadas
        cast(ano as integer)                           as ano,
        cast(mes as integer)                           as mes,
        date_trunc('month', cast(data_saida as timestamp)) as mes_referencia

    from source
    where viagem_id is not null
      and distancia_km > 0
      and frete_reais  > 0
      and peso_ton     > 0
)

select * from renamed
  );
