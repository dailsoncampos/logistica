"""
generate_fleet.py
Gera dados sintéticos de frota (veículos) e motoristas de uma transportadora.
Baseado em parâmetros realistas do setor rodoviário brasileiro.
"""

import random
import pandas as pd
import numpy as np
from datetime import date, timedelta
from faker import Faker
from reference_data import TIPOS_VEICULO, MUNICIPIOS

fake = Faker("pt_BR")
random.seed(42)
np.random.seed(42)

# ─── Configurações da transportadora ────────────────────────────────────────
N_VEICULOS  = 80
N_MOTORISTAS = 95   # ligeiramente maior que a frota (folguistas, afastados)
ANO_BASE    = 2024
DATA_INICIO = date(ANO_BASE - 2, 1, 1)  # 2 anos de histórico


# ─── Geração de veículos ────────────────────────────────────────────────────

def gerar_placa():
    """Formato Mercosul (LLLNLNN) ou antigo (LLLNNNN) aleatório."""
    if random.random() < 0.6:
        # Mercosul
        letras1 = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=3))
        num1    = random.randint(0, 9)
        letra2  = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        num2    = random.randint(10, 99)
        return f"{letras1}{num1}{letra2}{num2}"
    else:
        letras = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=3))
        nums   = random.randint(1000, 9999)
        return f"{letras}{nums}"


MARCAS_CAVALO = [
    ("Volvo", ["FH 460", "FH 500", "FM 370"]),
    ("Scania", ["R 450", "R 500", "S 500"]),
    ("Mercedes-Benz", ["Actros 2651", "Atego 2430", "Axor 2544"]),
    ("DAF", ["XF 530", "CF 430"]),
    ("Iveco", ["S-Way 490", "Trakker 440"]),
    ("Volkswagen", ["Meteor 29.520", "Constellation 26.420"]),
]


def gerar_frota() -> pd.DataFrame:
    registros = []
    for i in range(1, N_VEICULOS + 1):
        tipo_dict  = random.choice(TIPOS_VEICULO)
        marca_info = random.choice(MARCAS_CAVALO)
        marca      = marca_info[0]
        modelo     = random.choice(marca_info[1])

        ano_fab    = random.randint(ANO_BASE - 12, ANO_BASE - 1)
        ano_mod    = ano_fab + random.choice([0, 1])
        km_total   = random.randint(40_000, 900_000)

        # Status: ativo, manutenção ou baixado
        r = random.random()
        if r < 0.82:
            status = "ativo"
        elif r < 0.94:
            status = "manutencao"
        else:
            status = "baixado"

        filial_home = random.choice(MUNICIPIOS)

        registros.append({
            "veiculo_id":         f"VEI{i:04d}",
            "placa":              gerar_placa(),
            "tipo_veiculo":       tipo_dict["tipo"],
            "capacidade_ton":     tipo_dict["capacidade_ton"],
            "consumo_ref_kmL":    tipo_dict["consumo_medio_kmL"],
            "custo_manut_km":     tipo_dict["custo_manutencao_km"],
            "depreciacao_mensal": tipo_dict["depreciacao_mensal"],
            "marca":              marca,
            "modelo":             modelo,
            "ano_fabricacao":     ano_fab,
            "ano_modelo":         ano_mod,
            "km_total_odometro":  km_total,
            "status":             status,
            "filial_uf":          filial_home["uf"],
            "filial_municipio":   filial_home["nome"],
            "filial_ibge":        filial_home["ibge"],
            "data_aquisicao":     fake.date_between(
                start_date=date(ano_fab, 1, 1),
                end_date=date(ano_fab + 2, 12, 31)
            ).isoformat(),
        })

    return pd.DataFrame(registros)


# ─── Geração de motoristas ──────────────────────────────────────────────────

CATEGORIAS_CNH = ["C", "D", "E"]

def gerar_motoristas() -> pd.DataFrame:
    registros = []
    for i in range(1, N_MOTORISTAS + 1):
        sexo       = random.choices(["M", "F"], weights=[0.87, 0.13])[0]
        nome       = fake.name_male() if sexo == "M" else fake.name_female()
        nascimento = fake.date_of_birth(minimum_age=22, maximum_age=62)
        admissao   = fake.date_between(start_date=DATA_INICIO, end_date=date(ANO_BASE, 6, 1))

        cnh_cat    = random.choices(CATEGORIAS_CNH, weights=[0.30, 0.25, 0.45])[0]
        venc_cnh   = fake.date_between(
            start_date=date(ANO_BASE - 1, 1, 1),
            end_date=date(ANO_BASE + 4, 12, 31)
        )

        # Perfil de risco do motorista (influencia score depois)
        perfil_risco = random.choices(
            ["baixo", "medio", "alto"],
            weights=[0.55, 0.35, 0.10]
        )[0]

        # Pontuação CNH acumulada (correlacionada com perfil)
        if perfil_risco == "baixo":
            pontos_cnh = random.randint(0, 10)
        elif perfil_risco == "medio":
            pontos_cnh = random.randint(5, 25)
        else:
            pontos_cnh = random.randint(15, 40)

        status = "ativo"
        if random.random() < 0.08:
            status = random.choice(["afastado", "ferias", "desligado"])

        filial = random.choice(MUNICIPIOS)
        mopp   = cnh_cat == "E" or random.random() < 0.30  # habilitação p/ perigosas

        registros.append({
            "motorista_id":    f"MOT{i:04d}",
            "nome":            nome,
            "sexo":            sexo,
            "data_nascimento": nascimento.isoformat(),
            "cpf":             fake.cpf(),
            "cnh_numero":      fake.numerify("###########"),
            "cnh_categoria":   cnh_cat,
            "cnh_validade":    venc_cnh.isoformat(),
            "mopp":            mopp,
            "data_admissao":   admissao.isoformat(),
            "filial_uf":       filial["uf"],
            "filial_municipio":filial["nome"],
            "perfil_risco":    perfil_risco,
            "pontos_cnh":      pontos_cnh,
            "status":          status,
            "telefone":        fake.phone_number(),
        })

    return pd.DataFrame(registros)


# ─── Main ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import os
    os.makedirs("../data/bronze/fleet", exist_ok=True)
    os.makedirs("../data/bronze/drivers", exist_ok=True)

    frota = gerar_frota()
    frota.to_parquet("../data/bronze/fleet/fleet.parquet", index=False)
    print(f"[OK] Frota gerada: {len(frota)} veículos")
    print(frota["tipo_veiculo"].value_counts().to_string())

    motoristas = gerar_motoristas()
    motoristas.to_parquet("../data/bronze/drivers/drivers.parquet", index=False)
    print(f"\n[OK] Motoristas gerados: {len(motoristas)}")
    print(motoristas["perfil_risco"].value_counts().to_string())
