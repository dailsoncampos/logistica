# %% [markdown]
# # 01 — Análise de Frota
# CPK, classificação de eficiência e desvio de consumo por veículo.

# %%
import pandas as pd
import numpy as np
from loader import load
from config import (
    ANO_BASE, MESES_HISTORICO, DEPRECIACAO_MESES,
    CPK_EFICIENTE, CPK_NA_MEDIA, CPK_ATENCAO
)

viagens        = load('trips')
frota          = load('fleet')
abastecimentos = load('refueling')
manutencoes    = load('maintenance')

# %% [markdown]
# ### P1. Quais veículos têm o maior custo por km rodado (CPK)?

# %%
custo_combustivel = (
    abastecimentos
    .groupby('veiculo_id')['custo_total']
    .sum()
    .reset_index()
    .rename(columns={'custo_total': 'custo_combustivel'})
)

custo_manutencao = (
    manutencoes
    .groupby('veiculo_id')['custo_reais']
    .sum()
    .reset_index()
    .rename(columns={'custo_reais': 'custo_manutencao'})
)

km_por_veiculo = (
    viagens
    .groupby('veiculo_id')['distancia_km']
    .sum()
    .reset_index()
    .rename(columns={'distancia_km': 'km_total'})
)

cpk = (
    frota[['veiculo_id', 'tipo_veiculo', 'marca', 'modelo', 'depreciacao_mensal']]
    .merge(km_por_veiculo,    on='veiculo_id', how='left')
    .merge(custo_combustivel, on='veiculo_id', how='left')
    .merge(custo_manutencao,  on='veiculo_id', how='left')
    .fillna(0)
)

cpk['custo_depreciacao'] = cpk['depreciacao_mensal'] * DEPRECIACAO_MESES
cpk['custo_total']       = cpk['custo_combustivel'] + cpk['custo_manutencao'] + cpk['custo_depreciacao']
cpk['cpk']               = (cpk['custo_total'] / cpk['km_total'].replace(0, np.nan)).round(4)

print("Top 10 veículos com MAIOR CPK (mais caros por km):")
print(
    cpk.nlargest(10, 'cpk')
    [['veiculo_id', 'tipo_veiculo', 'marca', 'modelo', 'km_total', 'cpk']]
    .to_string(index=False)
)

# %% [markdown]
# ### P2. Quais veículos estão classificados como "Crítico" vs. "Eficiente"?

# %%
benchmark = (
    cpk.groupby('tipo_veiculo')['cpk']
    .median()
    .reset_index()
    .rename(columns={'cpk': 'cpk_benchmark'})
)

cpk = cpk.merge(benchmark, on='tipo_veiculo', how='left')

def classificar_cpk(row):
    if row['cpk_benchmark'] == 0 or pd.isna(row['cpk']):
        return 'Sem dados'
    ratio = row['cpk'] / row['cpk_benchmark']
    if ratio <= CPK_EFICIENTE: return 'Eficiente'
    if ratio <= CPK_NA_MEDIA:  return 'Na média'
    if ratio <= CPK_ATENCAO:   return 'Atenção'
    return 'Crítico'

cpk['classificacao'] = cpk.apply(classificar_cpk, axis=1)

print("Distribuição por classificação CPK:")
print(cpk['classificacao'].value_counts().to_string())

print("\nVeículos Críticos:")
print(
    cpk[cpk['classificacao'] == 'Crítico']
    [['veiculo_id', 'tipo_veiculo', 'marca', 'cpk', 'cpk_benchmark']]
    .sort_values('cpk', ascending=False)
    .to_string(index=False)
)

# %% [markdown]
# ### P3. Quais veículos apresentam maior desvio de consumo real vs. referência?

# %%
consumo_real = (
    viagens
    .groupby('veiculo_id')
    .agg(
        consumo_medio_real=('consumo_real_kmL', 'mean'),
        n_viagens=('viagem_id', 'count')
    )
    .reset_index()
)

consumo = (
    frota[['veiculo_id', 'tipo_veiculo', 'consumo_ref_kmL']]
    .merge(consumo_real, on='veiculo_id', how='left')
)
consumo['desvio_kml'] = (consumo['consumo_ref_kmL'] - consumo['consumo_medio_real']).round(3)
consumo['desvio_pct'] = (consumo['desvio_kml'] / consumo['consumo_ref_kmL'] * 100).round(2)

print("Top 10 veículos com pior consumo (maior desvio vs. referência):")
print(
    consumo.nlargest(10, 'desvio_pct')
    [['veiculo_id', 'tipo_veiculo', 'consumo_ref_kmL', 'consumo_medio_real', 'desvio_pct']]
    .to_string(index=False)
)

# %% [markdown]
# ### P4. Qual é a relação entre idade do veículo e custo de manutenção?

# %%
idade_manut = (
    frota[['veiculo_id', 'ano_fabricacao']]
    .merge(custo_manutencao, on='veiculo_id', how='left')
    .fillna(0)
)
idade_manut['idade'] = ANO_BASE - idade_manut['ano_fabricacao']
idade_manut['faixa_idade'] = pd.cut(
    idade_manut['idade'],
    bins=[0, 3, 6, 10, 20],
    labels=['0–3 anos', '4–6 anos', '7–10 anos', '10+ anos']
)

resultado = (
    idade_manut
    .groupby('faixa_idade', observed=True)['custo_manutencao']
    .agg(['mean', 'count'])
    .rename(columns={'mean': 'custo_medio', 'count': 'n_veiculos'})
    .round(2)
)

print("Custo médio de manutenção por faixa de idade:")
print(resultado.to_string())