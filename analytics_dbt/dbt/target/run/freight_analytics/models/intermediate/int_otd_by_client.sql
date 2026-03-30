
  
    
    

    create  table
      "freight"."main_intermediate"."int_otd_by_client__dbt_tmp"
  
    as (
      -- models/intermediate/int_otd_by_client.sql
-- On Time Delivery por cliente × mês.
-- Base para o mart de SLA e para o dashboard de clientes.

with base as (
    select
        cliente_nome,
        cliente_segmento,
        sla_dias,
        mes_referencia,
        count(*)                                                       as n_entregas,
        count(*) filter (where status_entrega = 'no_prazo')           as n_no_prazo,
        count(*) filter (where status_entrega = 'atraso_leve')        as n_atraso_leve,
        count(*) filter (where status_entrega = 'atraso_grave')       as n_atraso_grave,
        round(avg(atraso_h), 1)                                       as atraso_medio_h,
        round(avg(atraso_h) filter (where atraso_h > 2), 1)          as atraso_medio_quando_atrasado,
        round(sum(frete_reais), 2)                                    as receita_frete,
        round(avg(distancia_km), 0)                                   as distancia_media_km,
        count(distinct veiculo_id)                                    as n_veiculos_utilizados,
        count(distinct motorista_id)                                  as n_motoristas_utilizados
    from "freight"."main_staging"."stg_trips"
    group by cliente_nome, cliente_segmento, sla_dias, mes_referencia
)

select
    *,
    round(100.0 * n_no_prazo / nullif(n_entregas, 0), 2)       as otd_pct,
    round(100.0 * n_atraso_grave / nullif(n_entregas, 0), 2)   as taxa_atraso_grave_pct,

    -- SLA breached = atraso grave + atraso leve > 20% das entregas
    (n_atraso_grave + n_atraso_leve) * 1.0 / nullif(n_entregas, 0) > 0.20
        as sla_em_risco

from base
    );
  
  