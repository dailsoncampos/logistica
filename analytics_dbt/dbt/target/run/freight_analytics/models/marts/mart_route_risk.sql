
  
    
    

    create  table
      "freight"."main_marts"."mart_route_risk__dbt_tmp"
  
    as (
      -- models/marts/mart_route_risk.sql
-- Mart de risco por corredor (par UF origem → UF destino).
-- Identifica trechos com maior incidência de ocorrências,
-- custo operacional elevado e baixo OTD.

with trips as (
    select
        corredor,
        origem_uf,
        destino_uf,
        count(*)                                                    as n_viagens,
        round(avg(distancia_km), 0)                                 as distancia_media_km,
        round(avg(frete_reais), 2)                                  as frete_medio,
        round(avg(consumo_real_kml), 2)                             as consumo_medio_kml,
        round(avg(atraso_h), 1)                                     as atraso_medio_h,
        round(avg(otd_pct_calc) * 100, 2)                          as otd_pct,
        round(sum(frete_reais), 2)                                  as receita_total
    from (
        select *,
            case when status_entrega = 'no_prazo' then 1.0 else 0.0 end as otd_pct_calc
        from "freight"."main_staging"."stg_trips"
    )
    group by corredor, origem_uf, destino_uf
),

ocorrencias as (
    select
        corredor,
        count(*)                                                    as n_ocorrencias,
        count(*) filter (where sinistro_grave)                      as n_sinistros_graves,
        count(*) filter (where tipo_ocorrencia = 'Furto/roubo de carga') as n_roubos,
        round(sum(custo_estimado), 2)                               as custo_total_ocorrencias,
        round(avg(custo_estimado), 2)                               as custo_medio_ocorrencia
    from "freight"."main_staging"."stg_occurrences"
    group by corredor
),

final as (
    select
        t.corredor,
        t.origem_uf,
        t.destino_uf,
        t.n_viagens,
        t.distancia_media_km,
        t.frete_medio,
        t.consumo_medio_kml,
        t.atraso_medio_h,
        t.otd_pct,
        t.receita_total,

        coalesce(o.n_ocorrencias, 0)            as n_ocorrencias,
        coalesce(o.n_sinistros_graves, 0)       as n_sinistros_graves,
        coalesce(o.n_roubos, 0)                 as n_roubos,
        coalesce(o.custo_total_ocorrencias, 0)  as custo_total_ocorrencias,
        coalesce(o.custo_medio_ocorrencia, 0)   as custo_medio_ocorrencia,

        -- Taxa de ocorrência por 100 viagens
        round(
            100.0 * coalesce(o.n_ocorrencias, 0) / nullif(t.n_viagens, 0), 2
        )                                       as taxa_ocorrencia_p100vgm,

        -- Taxa de sinistro grave por 100 viagens
        round(
            100.0 * coalesce(o.n_sinistros_graves, 0) / nullif(t.n_viagens, 0), 2
        )                                       as taxa_sinistro_p100vgm,

        -- Score de risco do corredor (0 = sem risco, 100 = alto risco)
        -- Composição: taxa sinistro (50%) + taxa roubo (30%) + OTD invertido (20%)
        round(
            least(100,
                (coalesce(o.n_sinistros_graves, 0) * 1.0 / nullif(t.n_viagens, 0) * 100 * 50)
              + (coalesce(o.n_roubos, 0)            * 1.0 / nullif(t.n_viagens, 0) * 100 * 30)
              + ((100 - t.otd_pct) * 0.20)
            ), 2
        )                                       as score_risco,

        -- Classificação de risco
        case
            when (coalesce(o.n_sinistros_graves, 0) * 1.0 / nullif(t.n_viagens, 0) * 100 * 50)
               + (coalesce(o.n_roubos, 0) * 1.0 / nullif(t.n_viagens, 0) * 100 * 30)
               + ((100 - t.otd_pct) * 0.20) > 15 then 'Alto'
            when (coalesce(o.n_sinistros_graves, 0) * 1.0 / nullif(t.n_viagens, 0) * 100 * 50)
               + (coalesce(o.n_roubos, 0) * 1.0 / nullif(t.n_viagens, 0) * 100 * 30)
               + ((100 - t.otd_pct) * 0.20) > 5  then 'Médio'
            else 'Baixo'
        end                                     as classificacao_risco,

        -- Ranking de risco (1 = mais perigoso)
        rank() over (
            order by
                coalesce(o.n_sinistros_graves, 0) * 1.0 / nullif(t.n_viagens, 0) desc
        )                                       as ranking_risco

    from trips t
    left join ocorrencias o on t.corredor = o.corredor
    where t.n_viagens >= 10   -- corredores com volume mínimo relevante
)

select * from final
order by ranking_risco asc
    );
  
  