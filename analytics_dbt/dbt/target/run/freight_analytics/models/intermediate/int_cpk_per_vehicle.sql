
  
    
    

    create  table
      "freight"."main_intermediate"."int_cpk_per_vehicle__dbt_tmp"
  
    as (
      -- models/intermediate/int_cpk_per_vehicle.sql
-- CPK — Custo Por Quilômetro rodado por veículo.
-- Compõe: combustível + manutenção + depreciação estimada.
-- Granularidade: veiculo_id × mes_referencia.

with trips as (
    select
        veiculo_id,
        mes_referencia,
        count(*)                        as n_viagens,
        sum(distancia_km)               as km_rodados,
        sum(litros_consumidos)          as litros_consumidos,
        avg(consumo_real_kml)           as consumo_medio_kml,
        avg(consumo_ref_kml)            as consumo_ref_kml,
        sum(frete_reais)                as receita_frete
    from "freight"."main_staging"."stg_trips"
    group by veiculo_id, mes_referencia
),

fuel as (
    select
        veiculo_id,
        mes_referencia,
        sum(custo_total)                as custo_combustivel,
        avg(preco_litro)                as preco_diesel_medio
    from "freight"."main_staging"."stg_refueling"
    group by veiculo_id, mes_referencia
),

manut as (
    select
        veiculo_id,
        mes_referencia,
        sum(custo_reais)                as custo_manutencao,
        sum(horas_imobilizado)          as horas_imobilizado,
        count(*) filter (where corretiva) as n_corretivas
    from "freight"."main_staging"."stg_maintenance"
    group by veiculo_id, mes_referencia
),

fleet as (
    select
        veiculo_id,
        tipo_veiculo,
        marca,
        modelo,
        ano_fabricacao,
        idade_anos,
        capacidade_ton,
        consumo_ref_kml,
        custo_manut_km          as custo_manut_ref_km,
        depreciacao_mensal,
        filial_uf
    from "freight"."main_staging"."stg_fleet"
),

joined as (
    select
        t.veiculo_id,
        t.mes_referencia,
        f.tipo_veiculo,
        f.marca,
        f.modelo,
        f.ano_fabricacao,
        f.idade_anos,
        f.capacidade_ton,
        f.filial_uf,

        -- volumes
        t.n_viagens,
        t.km_rodados,
        t.litros_consumidos,
        t.receita_frete,

        -- combustível
        coalesce(fu.custo_combustivel, 0)  as custo_combustivel,
        coalesce(fu.preco_diesel_medio, 0) as preco_diesel_medio,
        t.consumo_medio_kml,
        f.consumo_ref_kml,

        -- manutenção
        coalesce(m.custo_manutencao, 0)    as custo_manutencao,
        coalesce(m.horas_imobilizado, 0)   as horas_imobilizado,
        coalesce(m.n_corretivas, 0)        as n_corretivas,

        -- depreciação (fixa mensal, independe de km)
        f.depreciacao_mensal               as custo_depreciacao,

        -- custo total do mês
        coalesce(fu.custo_combustivel, 0)
          + coalesce(m.custo_manutencao, 0)
          + f.depreciacao_mensal            as custo_total_mes

    from trips t
    left join fuel    fu on t.veiculo_id = fu.veiculo_id and t.mes_referencia = fu.mes_referencia
    left join manut   m  on t.veiculo_id = m.veiculo_id  and t.mes_referencia = m.mes_referencia
    inner join fleet  f  on t.veiculo_id = f.veiculo_id
),

final as (
    select
        *,

        -- CPK = custo total / km rodado no mês
        case
            when km_rodados > 0
            then round(custo_total_mes / km_rodados, 4)
            else null
        end as cpk_reais,

        -- CPK apenas combustível
        case
            when km_rodados > 0
            then round(custo_combustivel / km_rodados, 4)
            else null
        end as cpk_combustivel,

        -- CPK apenas manutenção
        case
            when km_rodados > 0
            then round(custo_manutencao / km_rodados, 4)
            else null
        end as cpk_manutencao,

        -- Desvio de consumo real vs referência (positivo = pior que esperado)
        round(consumo_ref_kml - consumo_medio_kml, 3) as desvio_consumo_kml,

        -- % desvio
        case
            when consumo_ref_kml > 0
            then round((consumo_ref_kml - consumo_medio_kml) / consumo_ref_kml * 100, 2)
            else null
        end as desvio_consumo_pct,

        -- Receita por km (lucratividade da operação)
        case
            when km_rodados > 0
            then round(receita_frete / km_rodados, 4)
            else null
        end as receita_por_km,

        -- Margem bruta estimada (receita - custos variáveis)
        receita_frete - custo_combustivel - custo_manutencao as margem_bruta_mes

    from joined
)

select * from final
    );
  
  