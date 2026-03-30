
  
    
    

    create  table
      "freight"."main_marts"."mart_fleet_performance__dbt_tmp"
  
    as (
      -- models/marts/mart_fleet_performance.sql
-- Mart de performance de frota: visão consolidada por veículo.
-- Agrega todo o histórico disponível para um painel de gestão de frota.
-- Granularidade: 1 linha por veiculo_id.

with cpk as (
    select
        veiculo_id,
        tipo_veiculo,
        marca,
        modelo,
        ano_fabricacao,
        idade_anos,
        capacidade_ton,
        filial_uf,

        -- Médias do período histórico
        round(avg(cpk_reais), 4)                 as cpk_medio,
        round(avg(cpk_combustivel), 4)           as cpk_combustivel_medio,
        round(avg(cpk_manutencao), 4)            as cpk_manutencao_medio,
        round(avg(receita_por_km), 4)            as receita_por_km_media,
        round(avg(consumo_medio_kml), 2)         as consumo_medio_kml,
        round(avg(desvio_consumo_pct), 2)        as desvio_consumo_pct_medio,

        -- Totais do período
        sum(n_viagens)                           as total_viagens,
        round(sum(km_rodados), 0)                as total_km_rodados,
        round(sum(receita_frete), 2)             as total_receita_frete,
        round(sum(custo_total_mes), 2)           as total_custo_operacional,
        round(sum(custo_combustivel), 2)         as total_custo_combustivel,
        round(sum(custo_manutencao), 2)          as total_custo_manutencao,
        round(sum(n_corretivas), 0)              as total_corretivas,
        round(sum(horas_imobilizado), 0)         as total_horas_imobilizado,
        round(sum(margem_bruta_mes), 2)          as margem_bruta_total,

        -- Margem bruta %
        round(
            100.0 * sum(margem_bruta_mes) / nullif(sum(receita_frete), 0), 2
        )                                        as margem_bruta_pct

    from "freight"."main_intermediate"."int_cpk_per_vehicle"
    group by
        veiculo_id, tipo_veiculo, marca, modelo,
        ano_fabricacao, idade_anos, capacidade_ton, filial_uf
),

-- Benchmark de CPK por tipo de veículo (mediana do grupo)
benchmark as (
    select
        tipo_veiculo,
        percentile_cont(0.5) within group (order by cpk_medio) as cpk_benchmark
    from cpk
    group by tipo_veiculo
),

final as (
    select
        c.*,
        b.cpk_benchmark,

        -- Desvio do CPK em relação ao benchmark do tipo de veículo
        round(c.cpk_medio - b.cpk_benchmark, 4)       as cpk_desvio_vs_benchmark,
        round(
            100.0 * (c.cpk_medio - b.cpk_benchmark) / nullif(b.cpk_benchmark, 0), 2
        )                                              as cpk_desvio_pct,

        -- Classificação de eficiência
        case
            when c.cpk_medio <= b.cpk_benchmark * 0.90 then 'Eficiente'
            when c.cpk_medio <= b.cpk_benchmark * 1.10 then 'Na média'
            when c.cpk_medio <= b.cpk_benchmark * 1.25 then 'Atenção'
            else 'Crítico'
        end                                            as classificacao_cpk,

        -- Ranking geral de CPK (menor = melhor)
        rank() over (order by c.cpk_medio asc)        as ranking_cpk_geral,

        -- Ranking dentro do tipo de veículo
        rank() over (
            partition by c.tipo_veiculo
            order by c.cpk_medio asc
        )                                              as ranking_cpk_tipo

    from cpk c
    inner join benchmark b on c.tipo_veiculo = b.tipo_veiculo
)

select * from final
order by cpk_medio asc
    );
  
  