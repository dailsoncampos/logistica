"""
generate_trips.py
Gera dados sintéticos de viagens com regras de negócio realistas
para uma transportadora rodoviária brasileira de médio porte.

Regras implementadas:
  - Distância calculada via fórmula de Haversine entre municípios IBGE reais
  - Consumo real = consumo_ref ± desvio (perfil do motorista influencia)
  - Peso carregado = % aleatória da capacidade do veículo (50–100%)
  - Duração estimada considerando velocidade média por tipo de rota
  - Status de entrega com base em SLA do cliente e atrasos probabilísticos
  - Custo de frete gerado por tabela de distância + tipo de carga
"""

import math
import random
import pandas as pd
import numpy as np
from datetime import date, datetime, timedelta
from faker import Faker
from reference_data import (
    MUNICIPIOS, TIPOS_CARGA, CLIENTES,
    TIPOS_OCORRENCIA, REDES_POSTO
)

fake = Faker("pt_BR")
random.seed(42)
np.random.seed(42)

# ─── Configurações ───────────────────────────────────────────────────────────
DATA_INICIO     = date(2022, 1, 1)
DATA_FIM        = date(2024, 12, 31)
N_VIAGENS       = 6_000    # ~250 viagens/mês para frota de 80 veículos
VELOCIDADE_MEDIA = 68.0    # km/h média em rodovias BR

# Tolerância de atraso antes de gerar ocorrência de atraso (horas)
TOLERANCIA_ATRASO_H = 2.0


# ─── Funções utilitárias ─────────────────────────────────────────────────────

def haversine(lat1, lon1, lat2, lon2) -> float:
    """Distância em km entre dois pontos geográficos."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi  = math.radians(lat2 - lat1)
    dlam  = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def distancia_rota(orig: dict, dest: dict) -> float:
    """
    Distância rodoviária estimada: distância aérea × fator de tortuosidade.
    O fator 1.35 é a média empírica para rodovias brasileiras.
    """
    dist_aerea = haversine(orig["lat"], orig["lon"], dest["lat"], dest["lon"])
    return round(dist_aerea * 1.35, 1)


def calcular_frete(dist_km: float, peso_ton: float, tipo_carga: dict) -> float:
    """
    Tabela simplificada de frete baseada em:
      - Custo variável por km/ton (R$/km/ton)
      - Pedágio estimado (R$/100km)
      - Margem da transportadora (18%)
    """
    custo_var_km_ton = 0.12   # R$/km/ton (média mercado)
    pedagio_100km    = 22.0   # R$ a cada 100km
    custo_base = (dist_km * peso_ton * custo_var_km_ton) + (dist_km / 100 * pedagio_100km)
    # Adicional por tipo de carga especial
    fator_carga = 1.0
    if "Frigorificada" in tipo_carga["tipo"]:
        fator_carga = 1.45
    elif "Perigosa" in tipo_carga["tipo"]:
        fator_carga = 1.35
    elif "Indivisível" in tipo_carga["tipo"]:
        fator_carga = 1.80
    frete = custo_base * fator_carga * 1.18
    return round(frete, 2)


def consumo_real(consumo_ref: float, desvio: float, perfil_motorista: str) -> float:
    """
    Consumo real com base no consumo de referência do veículo e perfil do motorista.
    Motoristas de alto risco tendem a ser mais agressivos na condução → pior consumo.
    """
    ajuste_perfil = {"baixo": 0.97, "medio": 1.00, "alto": 1.07}
    fator = ajuste_perfil.get(perfil_motorista, 1.0)
    c = np.random.normal(consumo_ref * fator, desvio * 0.5)
    return round(max(1.5, c), 2)   # mínimo físico de 1,5 km/l


def duracao_viagem(dist_km: float) -> float:
    """
    Duração total da viagem em horas, incluindo paradas obrigatórias
    conforme legislação (art. 67-A CTB): máx 4h de direção → 30min pausa.
    """
    horas_direcao   = dist_km / VELOCIDADE_MEDIA
    paradas         = math.floor(horas_direcao / 4) * 0.5
    pernoites       = math.floor(horas_direcao / 8) * 11.0  # descanso mínimo
    extras          = random.uniform(0.5, 3.0)               # carregamento/descarregamento
    return round(horas_direcao + paradas + pernoites + extras, 1)


def status_entrega(duracao_real_h: float, sla_dias: int, atraso_h: float) -> str:
    """Classifica o status da entrega com base no SLA e no atraso acumulado."""
    sla_horas = sla_dias * 24
    if atraso_h <= TOLERANCIA_ATRASO_H:
        return "no_prazo"
    elif atraso_h <= sla_horas * 0.2:
        return "atraso_leve"
    else:
        return "atraso_grave"


# ─── Geração de viagens ──────────────────────────────────────────────────────

def gerar_viagens(frota: pd.DataFrame, motoristas: pd.DataFrame) -> pd.DataFrame:
    """
    Gera N_VIAGENS registros de viagens com todas as dimensões operacionais.
    """
    # Apenas veículos e motoristas ativos
    frota_ativa  = frota[frota["status"] == "ativo"].to_dict("records")
    mot_ativos   = motoristas[motoristas["status"] == "ativo"].to_dict("records")

    registros = []
    data_atual = DATA_INICIO

    for i in range(1, N_VIAGENS + 1):
        veiculo   = random.choice(frota_ativa)
        motorista = random.choice(mot_ativos)
        cliente   = random.choice(CLIENTES)
        carga     = random.choice(TIPOS_CARGA)

        # Origem e destino distintos
        origem, destino = random.sample(MUNICIPIOS, 2)

        dist_km       = distancia_rota(origem, destino)
        peso_ton      = round(
            random.uniform(0.50, 1.0) * veiculo["capacidade_ton"], 2
        )
        frete_reais   = calcular_frete(dist_km, peso_ton, carga)

        c_real        = consumo_real(
            veiculo["consumo_ref_kmL"],
            0.5,
            motorista["perfil_risco"]
        )
        litros_total  = round(dist_km / c_real, 1)

        dur_h         = duracao_viagem(dist_km)

        # Atraso probabilístico (influenciado pelo perfil do motorista)
        prob_atraso = {
            "baixo": 0.08,
            "medio": 0.15,
            "alto":  0.28
        }.get(motorista["perfil_risco"], 0.12)

        if random.random() < prob_atraso:
            atraso_h = round(random.expovariate(1 / 6), 1)   # média ~6h de atraso
        else:
            atraso_h = round(random.uniform(0, TOLERANCIA_ATRASO_H), 1)

        dur_real_h = dur_h + atraso_h
        status_ent = status_entrega(dur_real_h, cliente["sla_dias"], atraso_h)

        # Datas
        dt_saida   = datetime.combine(data_atual, datetime.min.time()) + \
                     timedelta(hours=random.randint(5, 9))
        dt_chegada = dt_saida + timedelta(hours=dur_real_h)

        # Valor NF da carga
        valor_nf   = round(peso_ton * carga["valor_medio_ton"] * random.uniform(0.85, 1.15), 2)

        # Avanço da data base (simula ~1 viagem/dia por veículo)
        data_atual += timedelta(days=random.randint(0, 1))
        if data_atual > DATA_FIM:
            data_atual = DATA_FIM

        registros.append({
            "viagem_id":          f"VGM{i:06d}",
            "data_saida":         dt_saida.isoformat(timespec="minutes"),
            "data_chegada":       dt_chegada.isoformat(timespec="minutes"),
            "ano":                dt_saida.year,
            "mes":                dt_saida.month,
            "veiculo_id":         veiculo["veiculo_id"],
            "tipo_veiculo":       veiculo["tipo_veiculo"],
            "motorista_id":       motorista["motorista_id"],
            "perfil_motorista":   motorista["perfil_risco"],
            "cliente_nome":       cliente["nome"],
            "cliente_segmento":   cliente["segmento"],
            "sla_dias":           cliente["sla_dias"],
            "origem_municipio":   origem["nome"],
            "origem_uf":          origem["uf"],
            "origem_ibge":        origem["ibge"],
            "origem_lat":         origem["lat"],
            "origem_lon":         origem["lon"],
            "destino_municipio":  destino["nome"],
            "destino_uf":         destino["uf"],
            "destino_ibge":       destino["ibge"],
            "destino_lat":        destino["lat"],
            "destino_lon":        destino["lon"],
            "distancia_km":       dist_km,
            "tipo_carga":         carga["tipo"],
            "peso_ton":           peso_ton,
            "valor_nf_reais":     valor_nf,
            "frete_reais":        frete_reais,
            "consumo_real_kmL":   c_real,
            "consumo_ref_kmL":    veiculo["consumo_ref_kmL"],
            "litros_consumidos":  litros_total,
            "duracao_estimada_h": dur_h,
            "duracao_real_h":     round(dur_real_h, 1),
            "atraso_h":           atraso_h,
            "status_entrega":     status_ent,
            "corredor":           f"{origem['uf']}-{destino['uf']}",
        })

    return pd.DataFrame(registros)


# ─── Geração de abastecimentos ───────────────────────────────────────────────

def gerar_abastecimentos(viagens: pd.DataFrame) -> pd.DataFrame:
    """
    Gera 1 a 3 abastecimentos por viagem longa (> 400 km).
    Preço do diesel varia conforme UF de origem (média aproximada 2024).
    """
    preco_diesel_uf = {
        "SP": 6.18, "RJ": 6.35, "MG": 5.98, "PR": 5.92, "RS": 5.87,
        "SC": 5.89, "GO": 6.02, "DF": 6.44, "BA": 6.21, "PE": 6.18,
        "CE": 6.15, "AM": 6.89, "PA": 6.72, "MT": 6.08, "MS": 6.01,
    }
    registros = []
    abast_id  = 1

    for _, v in viagens.iterrows():
        if v["distancia_km"] < 200:
            n_abast = 1
        elif v["distancia_km"] < 600:
            n_abast = random.randint(1, 2)
        else:
            n_abast = random.randint(2, 3)

        litros_restantes = v["litros_consumidos"]
        for j in range(n_abast):
            litros_abast = round(litros_restantes / (n_abast - j), 1)
            litros_restantes -= litros_abast

            # UF do abastecimento: pode ser origem, destino ou intermediária
            ufs_possiveis = [v["origem_uf"], v["destino_uf"]]
            uf_abast = random.choice(ufs_possiveis)
            preco    = preco_diesel_uf.get(uf_abast, 6.20)
            preco    = round(preco * random.uniform(0.97, 1.05), 3)   # variação do posto
            custo    = round(litros_abast * preco, 2)

            dt_abast = datetime.fromisoformat(v["data_saida"]) + \
                       timedelta(hours=(j + 1) * v["duracao_real_h"] / (n_abast + 1))

            registros.append({
                "abastecimento_id": f"ABA{abast_id:07d}",
                "viagem_id":        v["viagem_id"],
                "veiculo_id":       v["veiculo_id"],
                "motorista_id":     v["motorista_id"],
                "data_abastecimento": dt_abast.isoformat(timespec="minutes"),
                "uf_posto":         uf_abast,
                "rede_posto":       random.choice(REDES_POSTO),
                "litros":           litros_abast,
                "preco_litro":      preco,
                "custo_total":      custo,
                "tipo_diesel":      random.choices(["S-10", "S-500"], weights=[0.75, 0.25])[0],
            })
            abast_id += 1

    return pd.DataFrame(registros)


# ─── Geração de ocorrências ──────────────────────────────────────────────────

def gerar_ocorrencias(viagens: pd.DataFrame) -> pd.DataFrame:
    """
    Gera ocorrências para um subconjunto de viagens.
    A probabilidade é influenciada pelo perfil do motorista e tipo de carga.
    """
    registros = []
    ocorr_id  = 1

    for _, v in viagens.iterrows():
        for tipo_oc in TIPOS_OCORRENCIA:
            # Ajuste pela probabilidade base e perfil do motorista
            fator = {"baixo": 0.6, "medio": 1.0, "alto": 1.8}.get(
                v["perfil_motorista"], 1.0
            )
            prob_ajustada = tipo_oc["prob"] * fator

            if random.random() < prob_ajustada:
                dt_oc = datetime.fromisoformat(v["data_saida"]) + \
                        timedelta(hours=random.uniform(1, v["duracao_real_h"] * 0.9))

                custo_oc = round(
                    tipo_oc["custo_medio"] * random.uniform(0.6, 1.8), 2
                )
                registros.append({
                    "ocorrencia_id":    f"OCC{ocorr_id:06d}",
                    "viagem_id":        v["viagem_id"],
                    "veiculo_id":       v["veiculo_id"],
                    "motorista_id":     v["motorista_id"],
                    "data_ocorrencia":  dt_oc.isoformat(timespec="minutes"),
                    "tipo_ocorrencia":  tipo_oc["tipo"],
                    "impacto":          tipo_oc["impacto"],
                    "custo_estimado":   custo_oc,
                    "uf_ocorrencia":    random.choice(
                        [v["origem_uf"], v["destino_uf"]]
                    ),
                    "corredor":         v["corredor"],
                    "resolvida":        random.random() < 0.88,
                })
                ocorr_id += 1

    return pd.DataFrame(registros)


# ─── Main ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import os, sys
    sys.path.insert(0, ".")

    from generate_fleet import gerar_frota, gerar_motoristas

    os.makedirs("../data/bronze/trips",        exist_ok=True)
    os.makedirs("../data/bronze/refueling",    exist_ok=True)
    os.makedirs("../data/bronze/occurrences",  exist_ok=True)
    os.makedirs("../data/bronze/fleet",        exist_ok=True)
    os.makedirs("../data/bronze/drivers",      exist_ok=True)

    print("Gerando frota e motoristas...")
    frota      = gerar_frota()
    motoristas = gerar_motoristas()
    frota.to_parquet("../data/bronze/fleet/fleet.parquet",      index=False)
    motoristas.to_parquet("../data/bronze/drivers/drivers.parquet", index=False)
    print(f"  Veículos:   {len(frota)}")
    print(f"  Motoristas: {len(motoristas)}")

    print("\nGerando viagens...")
    viagens = gerar_viagens(frota, motoristas)
    viagens.to_parquet("../data/bronze/trips/trips.parquet", index=False)
    print(f"  Viagens geradas: {len(viagens)}")
    print(f"  Período: {viagens['data_saida'].min()[:10]} → {viagens['data_saida'].max()[:10]}")
    print(f"  Distância média: {viagens['distancia_km'].mean():.0f} km")
    print(f"  Frete médio: R$ {viagens['frete_reais'].mean():,.0f}")
    print(f"  Status entrega:")
    print(viagens["status_entrega"].value_counts().to_string())

    print("\nGerando abastecimentos...")
    abastecimentos = gerar_abastecimentos(viagens)
    abastecimentos.to_parquet("../data/bronze/refueling/refueling.parquet", index=False)
    print(f"  Abastecimentos: {len(abastecimentos)}")
    print(f"  Custo total combustível: R$ {abastecimentos['custo_total'].sum():,.0f}")

    print("\nGerando ocorrências...")
    ocorrencias = gerar_ocorrencias(viagens)
    ocorrencias.to_parquet("../data/bronze/occurrences/occurrences.parquet", index=False)
    print(f"  Ocorrências: {len(ocorrencias)}")
    print(f"  Taxa de sinistralidade: {len(ocorrencias[ocorrencias['impacto']=='alto']) / len(viagens):.2%}")
    print(f"  Custo total ocorrências: R$ {ocorrencias['custo_estimado'].sum():,.0f}")

    print("\n[CONCLUÍDO] Todos os arquivos salvos em ../data/bronze/")
