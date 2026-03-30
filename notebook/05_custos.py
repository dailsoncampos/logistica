# %% [markdown]
# # 05 — Análise de Custos Operacionais
# Combustível mensal, preço do diesel por UF e custo de ocorrências.

# %%
import pandas as pd
from loader import load

abastecimentos = load('refueling')
ocorrencias    = load('occurrences')

abastecimentos['data_abastecimento'] = pd.to_datetime(abastecimentos['data_abastecimento'])
abastecimentos['mes_referencia']     = abastecimentos['data_abastecimento'].dt.to_period('M')

# %% [markdown]
# ### P14. Qual é o custo total de combustível por período?

# %%
custo_mensal = (
    abastecimentos
    .groupby('mes_referencia')['custo_total']
    .sum()
    .reset_index()
    .rename(columns={'custo_total': 'custo_combustivel'})
    .sort_values('mes_referencia')
)

print(f"Custo total de combustível no período : R$ {abastecimentos['custo_total'].sum():,.2f}")
print(f"Custo médio mensal                    : R$ {custo_mensal['custo_combustivel'].mean():,.2f}")
print()
print("Últimos 12 meses:")
print(custo_mensal.tail(12).to_string(index=False))

# %% [markdown]
# ### P15. Qual UF tem o diesel mais caro?

# %%
preco_uf = (
    abastecimentos
    .groupby('uf_posto')['preco_litro']
    .agg(['mean', 'count'])
    .rename(columns={'mean': 'preco_medio', 'count': 'n_abastecimentos'})
    .round(3)
    .sort_values('preco_medio', ascending=False)
    .reset_index()
)

print("Preço médio do diesel por UF (do mais caro ao mais barato):")
print(preco_uf.to_string(index=False))

# %% [markdown]
# ### P16. Qual é o custo médio de uma ocorrência por tipo?

# %%
custo_ocorrencia = (
    ocorrencias
    .groupby('tipo_ocorrencia')['custo_estimado']
    .agg(['mean', 'sum', 'count'])
    .rename(columns={'mean': 'custo_medio', 'sum': 'custo_total', 'count': 'n_ocorrencias'})
    .round(2)
    .sort_values('custo_medio', ascending=False)
    .reset_index()
)

print("Custo médio por tipo de ocorrência:")
print(custo_ocorrencia.to_string(index=False))
print(f"\nCusto total de todas as ocorrências: R$ {ocorrencias['custo_estimado'].sum():,.2f}")