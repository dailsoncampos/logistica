
  
    
    

    create  table
      "freight"."main_intermediate"."int_driver_score__dbt_tmp"
  
    as (
      -- models/intermediate/int_driver_score.sql
-- Score de motorista: índice composto 0-100 calculado a partir de
-- 4 dimensões operacionais com pesos diferenciados.
--
-- Dimensões e pesos:
--   40%  OTD (On Time Delivery) — pontualidade nas entregas
--   25%  Eficiência de combustível — consumo real vs referência
--   25%  Taxa de ocorrências graves — sinistros, furtos, acidentes
--   10%  Multas de trânsito — infrações
--
-- Score final: 0 (pior) → 100 (melhor)
-- Granularidade: motorista_id × trimestre (janela deslizante de 3 meses)

with trips as (
    select
        motorista_id,
        date_trunc('quarter', mes_referencia) as trimestre,

        count(*)                                                     as n_viagens,
        sum(distancia_km)                                            as km_total,
        sum(frete_reais)                                             as receita_total,

        -- OTD: % de viagens no prazo
        round(
            100.0 * count(*) filter (where status_entrega = 'no_prazo')
            / nullif(count(*), 0), 2
        )                                                            as otd_pct,

        -- Atraso médio em horas (apenas viagens com atraso)
        round(avg(atraso_h) filter (where atraso_h > 2), 1)         as atraso_medio_h,

        -- Desvio médio de consumo (positivo = pior que esperado)
        round(avg(consumo_ref_kml - consumo_real_kml), 3)           as desvio_consumo_medio_kml,

        -- % de viagens com consumo acima do esperado
        round(
            100.0 * count(*) filter (where consumo_real_kml < consumo_ref_kml * 0.95)
            / nullif(count(*), 0), 2
        )                                                            as pct_consumo_ruim

    from "freight"."main_staging"."stg_trips"
    group by motorista_id, trimestre
),

ocorrencias as (
    select
        motorista_id,
        date_trunc('quarter', mes_referencia) as trimestre,

        count(*)                                                     as n_ocorrencias,
        count(*) filter (where sinistro_grave)                       as n_sinistros_graves,
        count(*) filter (where tipo_ocorrencia = 'Multa de trânsito') as n_multas,
        sum(custo_estimado)                                          as custo_ocorrencias

    from "freight"."main_staging"."stg_occurrences"
    group by motorista_id, trimestre
),

drivers as (
    select
        motorista_id,
        nome,
        cnh_categoria,
        mopp,
        perfil_risco,
        pontos_cnh,
        tempo_empresa_meses,
        filial_uf,
        status,
        cnh_vencida
    from "freight"."main_staging"."stg_drivers"
),

joined as (
    select
        t.motorista_id,
        t.trimestre,
        d.nome,
        d.cnh_categoria,
        d.mopp,
        d.perfil_risco,
        d.pontos_cnh,
        d.tempo_empresa_meses,
        d.filial_uf,
        d.status,
        d.cnh_vencida,

        t.n_viagens,
        t.km_total,
        t.receita_total,
        t.otd_pct,
        coalesce(t.atraso_medio_h, 0)          as atraso_medio_h,
        t.desvio_consumo_medio_kml,
        t.pct_consumo_ruim,

        coalesce(o.n_ocorrencias, 0)           as n_ocorrencias,
        coalesce(o.n_sinistros_graves, 0)      as n_sinistros_graves,
        coalesce(o.n_multas, 0)                as n_multas,
        coalesce(o.custo_ocorrencias, 0)       as custo_ocorrencias,

        -- Taxa de sinistro grave por 100 viagens
        round(
            100.0 * coalesce(o.n_sinistros_graves, 0) / nullif(t.n_viagens, 0), 2
        )                                      as taxa_sinistro_p100vgm,

        -- Taxa de multa por 100 viagens
        round(
            100.0 * coalesce(o.n_multas, 0) / nullif(t.n_viagens, 0), 2
        )                                      as taxa_multa_p100vgm

    from trips t
    left join ocorrencias o
        on t.motorista_id = o.motorista_id
        and t.trimestre   = o.trimestre
    inner join drivers d
        on t.motorista_id = d.motorista_id
),

scored as (
    select
        *,

        -- ── Componente 1: OTD (0–100, peso 40%) ─────────────────────
        -- OTD de 85% = nota 0; 100% = nota 100
        least(100, greatest(0,
            (coalesce(otd_pct, 85) - 85) / 15.0 * 100
        ))                                      as score_otd,

        -- ── Componente 2: Combustível (0–100, peso 25%) ─────────────
        -- Desvio 0 = nota 100; desvio ≥ 0.5 km/l = nota 0
        least(100, greatest(0,
            100 - (greatest(0, desvio_consumo_medio_kml) / 0.5) * 100
        ))                                      as score_combustivel,

        -- ── Componente 3: Sinistros graves (0–100, peso 25%) ────────
        -- 0 sinistros = nota 100; ≥ 2 sinistros = nota 0
        least(100, greatest(0,
            100 - (n_sinistros_graves / 2.0) * 100
        ))                                      as score_seguranca,

        -- ── Componente 4: Multas (0–100, peso 10%) ──────────────────
        -- 0 multas = nota 100; ≥ 5 multas = nota 0
        least(100, greatest(0,
            100 - (n_multas / 5.0) * 100
        ))                                      as score_cumprimento

    from joined
),

final as (
    select
        *,

        -- Score composto ponderado
        round(
            score_otd          * 0.40
          + score_combustivel  * 0.25
          + score_seguranca    * 0.25
          + score_cumprimento  * 0.10,
        1) as score_motorista,

        -- Classificação textual
        case
            when score_otd * 0.40 + score_combustivel * 0.25
               + score_seguranca * 0.25 + score_cumprimento * 0.10 >= 85 then 'Excelente'
            when score_otd * 0.40 + score_combustivel * 0.25
               + score_seguranca * 0.25 + score_cumprimento * 0.10 >= 70 then 'Bom'
            when score_otd * 0.40 + score_combustivel * 0.25
               + score_seguranca * 0.25 + score_cumprimento * 0.10 >= 55 then 'Regular'
            else 'Atenção'
        end as classificacao,

        -- Ranking dentro do trimestre (será calculado no mart)
        row_number() over (
            partition by trimestre
            order by
                score_otd * 0.40 + score_combustivel * 0.25
              + score_seguranca * 0.25 + score_cumprimento * 0.10 desc
        ) as ranking_trimestre

    from scored
    where n_viagens >= 3   -- mínimo de 3 viagens para ter score significativo
)

select * from final
    );
  
  