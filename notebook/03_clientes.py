# %% [markdown]
# # 03 — Análise de Clientes e Entregas
# OTD, SLA em risco e atraso por tipo de carga.

# %%
import pandas as pd
from loader import load
from config import OTD_MINIMO_SLA, ATRASO_CRITICO_H

viagens = load('trips')

# %% [markdown]
# ### P8. Qual é o OTD geral e por cliente?

# %%
print(f"OTD geral da operação: {viagens['status_entrega'].eq('no_prazo').mean() * 100:.1f}%\n")

otd_cliente = (
    viagens
    .assign(no_prazo=lambda df: (df['status_entrega'] == 'no_prazo').astype(int))
    .groupby('cliente_nome')
    .agg(
        n_entregas=('viagem_id', 'count'),
        n_no_prazo=('no_prazo', 'sum'),
        atraso_medio_h=('atraso_h', 'mean'),
        receita_frete=('frete_reais', 'sum')
    )
    .assign(otd_pct=lambda df: (df['n_no_prazo'] / df['n_entregas'] * 100).round(1))
    .sort_values('otd_pct')
    .reset_index()
)

print("OTD por cliente (do pior para o melhor):")
print(
    otd_cliente[['cliente_nome', 'n_entregas', 'otd_pct', 'atraso_medio_h']]
    .to_string(index=False)
)

# %% [markdown]
# ### P9. Quais clientes têm SLA em risco recorrente?

# %%
sla_risco = otd_cliente[
    (otd_cliente['otd_pct'] < OTD_MINIMO_SLA) |
    (otd_cliente['atraso_medio_h'] > ATRASO_CRITICO_H)
]

print("Clientes com SLA em risco:")
if len(sla_risco) > 0:
    print(
        sla_risco[['cliente_nome', 'n_entregas', 'otd_pct', 'atraso_medio_h']]
        .to_string(index=False)
    )
else:
    print("Nenhum cliente com SLA em risco crítico no período.")

# %% [markdown]
# ### P10. Quais tipos de carga geram mais atrasos?

# %%
atraso_carga = (
    viagens
    .assign(atrasado=lambda df: (df['status_entrega'] != 'no_prazo').astype(int))
    .groupby('tipo_carga')
    .agg(
        n_viagens=('viagem_id', 'count'),
        n_atrasos=('atrasado', 'sum'),
        atraso_medio_h=('atraso_h', 'mean')
    )
    .assign(taxa_atraso_pct=lambda df: (df['n_atrasos'] / df['n_viagens'] * 100).round(1))
    .sort_values('taxa_atraso_pct', ascending=False)
    .reset_index()
)

print("Taxa de atraso por tipo de carga:")
print(atraso_carga.to_string(index=False))