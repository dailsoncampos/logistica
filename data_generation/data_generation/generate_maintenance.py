"""
generate_maintenance.py
Gera registros de manutenção preventiva e corretiva por veículo.
Periodicidade baseada em km rodado e probabilidade de falha por idade.
"""

import random
import pandas as pd
import numpy as np
from datetime import date, datetime, timedelta
from faker import Faker
from reference_data import TIPOS_MANUTENCAO

fake = Faker("pt_BR")
random.seed(42)
np.random.seed(42)

OFICINAS = [
    "Oficina Central SP", "Auto Truck MG", "Diesel Sul PR",
    "Mecânica RSul", "Centro Técnico GO", "Truck Service BA",
]

def gerar_manutencoes(frota: pd.DataFrame, viagens: pd.DataFrame) -> pd.DataFrame:
    """
    Gera histórico de manutenções por veículo.
    Veículos mais velhos e com mais km têm maior probabilidade de corretiva.
    """
    registros = []
    manut_id  = 1

    ANO_BASE  = 2024
    DATA_INI  = date(2022, 1, 1)
    DATA_FIM  = date(2024, 12, 31)

    for _, v in frota.iterrows():
        idade_anos  = ANO_BASE - v["ano_fabricacao"]
        km_total    = v["km_total_odometro"]

        # Preventivas: 1 a cada 15.000 km
        n_prev = max(1, km_total // 15_000)
        for _ in range(min(n_prev, 12)):   # máx 12 no período
            dt_manut = fake.date_between(DATA_INI, DATA_FIM)
            tipo     = TIPOS_MANUTENCAO[0]   # preventiva
            custo    = round(tipo["custo_medio"] * random.uniform(0.8, 1.3), 2)
            registros.append({
                "manutencao_id":  f"MNT{manut_id:06d}",
                "veiculo_id":     v["veiculo_id"],
                "tipo":           tipo["tipo"],
                "data_entrada":   dt_manut.isoformat(),
                "data_saida":     (dt_manut + timedelta(hours=tipo["tempo_horas"])).isoformat(),
                "custo_reais":    custo,
                "oficina":        random.choice(OFICINAS),
                "km_veiculo":     km_total - random.randint(0, 50_000),
                "descricao":      "Revisão preventiva periódica",
            })
            manut_id += 1

        # Corretivas: probabilidade aumenta com idade e km
        prob_corretiva = min(0.02 * idade_anos + 0.00001 * km_total, 0.40)
        n_corretivas   = np.random.poisson(prob_corretiva * 5)
        for _ in range(min(n_corretivas, 8)):
            dt_manut    = fake.date_between(DATA_INI, DATA_FIM)
            tipo        = random.choices(
                TIPOS_MANUTENCAO[1:],
                weights=[0.5, 0.2, 0.2, 0.1]
            )[0]
            custo       = round(tipo["custo_medio"] * random.uniform(0.7, 1.6), 2)
            registros.append({
                "manutencao_id":  f"MNT{manut_id:06d}",
                "veiculo_id":     v["veiculo_id"],
                "tipo":           tipo["tipo"],
                "data_entrada":   dt_manut.isoformat(),
                "data_saida":     (dt_manut + timedelta(hours=tipo["tempo_horas"])).isoformat(),
                "custo_reais":    custo,
                "oficina":        random.choice(OFICINAS),
                "km_veiculo":     km_total - random.randint(0, 80_000),
                "descricao":      fake.sentence(nb_words=8),
            })
            manut_id += 1

    return pd.DataFrame(registros).sort_values("data_entrada").reset_index(drop=True)


if __name__ == "__main__":
    import os, sys
    sys.path.insert(0, ".")
    from generate_fleet import gerar_frota, gerar_motoristas

    frota = pd.read_parquet("../data/bronze/fleet/fleet.parquet")
    viagens = pd.read_parquet("../data/bronze/trips/trips.parquet")

    os.makedirs("../data/bronze/maintenance", exist_ok=True)

    manutencoes = gerar_manutencoes(frota, viagens)
    manutencoes.to_parquet("../data/bronze/maintenance/maintenance.parquet", index=False)
    print(f"[OK] Manutenções geradas: {len(manutencoes)}")
    print(manutencoes["tipo"].value_counts().to_string())
    print(f"Custo total manutenções: R$ {manutencoes['custo_reais'].sum():,.0f}")
