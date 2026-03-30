
  
    
    

    create  table
      "freight"."main_marts"."mart_driver_ranking__dbt_tmp"
  
    as (
      -- models/marts/mart_driver_ranking.sql
-- Mart de ranking de motoristas: visão consolidada do score
-- e dos KPIs operacionais de cada motorista no último trimestre disponível.
-- Granularidade: 1 linha por motorista_id (snapshot do último trimestre).

with scores as (
    select * from "freight"."main_intermediate"."int_driver_score"
),

-- Pegar apenas o trimestre mais recente de cada motorista
ultimo_trimestre as (
    select
        motorista_id,
        max(trimestre) as ultimo_trimestre
    from scores
    group by motorista_id
),

snapshot as (
    select s.*
    from scores s
    inner join ultimo_trimestre u
        on s.motorista_id     = u.motorista_id
        and s.trimestre       = u.ultimo_trimestre
),

-- Histórico completo: evolução do score ao longo do tempo
historico as (
    select
        motorista_id,
        count(distinct trimestre)               as n_trimestres,
        round(avg(score_motorista), 1)          as score_medio_historico,
        round(min(score_motorista), 1)          as score_minimo,
        round(max(score_motorista), 1)          as score_maximo,
        sum(n_viagens)                          as total_viagens_historico,
        round(sum(km_total), 0)                 as total_km_historico,
        sum(n_sinistros_graves)                 as total_sinistros,
        sum(n_multas)                           as total_multas,
        sum(n_ocorrencias)                      as total_ocorrencias
    from scores
    group by motorista_id
),

final as (
    select
        -- Identificação
        s.motorista_id,
        s.nome,
        s.cnh_categoria,
        s.mopp,
        s.filial_uf,
        s.status,
        s.tempo_empresa_meses,
        s.cnh_vencida,
        s.perfil_risco,
        s.pontos_cnh,

        -- Trimestre de referência
        s.trimestre                             as trimestre_referencia,

        -- KPIs do trimestre
        s.n_viagens,
        round(s.km_total, 0)                   as km_total,
        round(s.receita_total, 2)              as receita_total,
        s.otd_pct,
        s.atraso_medio_h,
        s.desvio_consumo_medio_kml,
        s.pct_consumo_ruim,
        s.n_ocorrencias,
        s.n_sinistros_graves,
        s.n_multas,
        round(s.custo_ocorrencias, 2)          as custo_ocorrencias,
        s.taxa_sinistro_p100vgm,
        s.taxa_multa_p100vgm,

        -- Componentes do score
        round(s.score_otd, 1)                  as score_otd,
        round(s.score_combustivel, 1)          as score_combustivel,
        round(s.score_seguranca, 1)            as score_seguranca,
        round(s.score_cumprimento, 1)          as score_cumprimento,
        s.score_motorista,
        s.classificacao,
        s.ranking_trimestre,

        -- Histórico
        h.n_trimestres,
        h.score_medio_historico,
        h.score_minimo,
        h.score_maximo,
        h.total_viagens_historico,
        h.total_km_historico,
        h.total_sinistros,
        h.total_multas,
        h.total_ocorrencias,

        -- Tendência: score atual vs média histórica
        round(s.score_motorista - h.score_medio_historico, 1) as tendencia_score,
        case
            when s.score_motorista > h.score_medio_historico + 3 then 'melhorando'
            when s.score_motorista < h.score_medio_historico - 3 then 'piorando'
            else 'estavel'
        end                                    as tendencia_label,

        -- Ranking geral no trimestre
        rank() over (order by s.score_motorista desc) as ranking_geral,

        -- Ranking dentro da filial
        rank() over (
            partition by s.filial_uf
            order by s.score_motorista desc
        )                                      as ranking_filial

    from snapshot s
    inner join historico h on s.motorista_id = h.motorista_id
    where s.status = 'ativo'
)

select * from final
order by ranking_geral asc
    );
  
  