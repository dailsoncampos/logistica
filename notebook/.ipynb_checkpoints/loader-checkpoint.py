"""
loader.py
Funções de carregamento dos Parquets Bronze.
Todos os notebooks importam daqui — nenhum lê o caminho diretamente.
"""

import pandas as pd
from config import PATHS


def load(entidade: str) -> pd.DataFrame:
    """
    Carrega um único Parquet pelo nome da entidade.

    Uso:
        from loader import load
        viagens = load('trips')
    """
    if entidade not in PATHS:
        raise ValueError(f"Entidade '{entidade}' não encontrada. "
                         f"Opções: {list(PATHS.keys())}")
    return pd.read_parquet(PATHS[entidade])


def load_all() -> dict:
    """
    Carrega todos os Parquets de uma vez e retorna um dicionário.

    Uso:
        from loader import load_all
        dados = load_all()
        viagens = dados['trips']
    """
    dados = {nome: pd.read_parquet(caminho) for nome, caminho in PATHS.items()}

    print("Dados carregados:")
    for nome, df in dados.items():
        print(f"  {nome:<15} {len(df):>7,} linhas  |  {df.shape[1]} colunas")

    return dados