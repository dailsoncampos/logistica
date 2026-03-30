# %% [markdown]
# # 04 — Análise de Corredores e Rotas
# Sinistralidade, furtos e OTD por corredor (par de UFs).

# %%
import pandas as pd
from loader import load
from config import MIN_VIAGENS_CORREDOR

viagens     = load('trips')
ocorrencias = load('occurrences')

# Base de viagens por corredor — reutilizada nas três análises
viagens_corredor = (
    viagens
    .groupby('corredor')
    .agg(n_viagens=('viagem_id', 'count'))
    .reset_index()
)

# %% [markdown]
# ### P11. Quais corredores concentram mais sinistros graves?

# %%
sinistros_corredor = (
    ocorrencias[ocorrencias['impacto'].isin(['alto', 'critico'])]
    .groupby('corredor')
    .agg(
        n_sinistros=('ocorrencia_id', 'count'),
        custo_total=('custo_estimado', 'sum')
    )
    .reset_index()
    .merge(viagens_corredor, on='corredor')
    .assign(sinistros_p100=lambda df: (df['n_sinistros'] / df['n_viagens'] * 100).round(2))
)

print("Top 10 corredores com maior taxa de sinistros graves:")
print(
    sinistros_corredor.nlargest(10, 'sinistros_p100')
    [['corredor', 'n_viagens', 'n_sinistros', 'sinistros_p100', 'custo_total']]
    .to_string(index=False)
)

# %% [markdown]
# ### P12. Quais trechos têm maior incidência de furto e roubo?

# %%
roubos = (
    ocorrencias[ocorrencias['tipo_ocorrencia'] == 'Furto/roubo de carga']
    .groupby('corredor')
    .agg(
        n_roubos=('ocorrencia_id', 'count'),
        custo_total=('custo_estimado', 'sum')
    )
    .reset_index()
    .merge(viagens_corredor, on='corredor')
    .assign(roubos_p100=lambda df: (df['n_roubos'] / df['n_viagens'] * 100).round(2))
    .sort_values('roubos_p100', ascending=False)
)

print("Corredores com maior incidência de furto/roubo de carga:")
print(
    roubos.head(10)
    [['corredor', 'n_viagens', 'n_roubos', 'roubos_p100', 'custo_total']]
    .to_string(index=False)
)

# %% [markdown]
# ### P13. Quais corredores têm o pior OTD?

# %%
otd_corredor = (
    viagens
    .assign(no_prazo=lambda df: (df['status_entrega'] == 'no_prazo').astype(int))
    .groupby('corredor')
    .agg(
        n_viagens=('viagem_id', 'count'),
        otd_pct=('no_prazo', 'mean'),
        atraso_medio_h=('atraso_h', 'mean')
    )
    .assign(otd_pct=lambda df: (df['otd_pct'] * 100).round(1))
    .query(f'n_viagens >= {MIN_VIAGENS_CORREDOR}')
    .sort_values('otd_pct')
    .reset_index()
)

print(f"Top 10 corredores com pior OTD (mín. {MIN_VIAGENS_CORREDOR} viagens):")
print(otd_corredor.head(10).to_string(index=False))