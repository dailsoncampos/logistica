"""
run_all.py
Executa toda a pipeline de geração de dados sintéticos em sequência.
Salva os arquivos Parquet na estrutura Bronze do lakehouse.

Uso:
    cd data_generation
    python run_all.py
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd

def secao(titulo: str):
    print(f"\n{'─'*55}")
    print(f"  {titulo}")
    print(f"{'─'*55}")


def main():
    t0 = time.time()

    # ── Diretórios Bronze ────────────────────────────────────────
    for pasta in [
        "../data/bronze/fleet",
        "../data/bronze/drivers",
        "../data/bronze/trips",
        "../data/bronze/refueling",
        "../data/bronze/occurrences",
        "../data/bronze/maintenance",
    ]:
        os.makedirs(pasta, exist_ok=True)

    # ── 1. Frota e motoristas ────────────────────────────────────
    secao("1/4  Frota e motoristas")
    from generate_fleet import gerar_frota, gerar_motoristas

    frota = gerar_frota()
    frota.to_parquet("../data/bronze/fleet/fleet.parquet", index=False)
    print(f"  Veículos     : {len(frota)}")
    print(f"  Tipos        : {frota['tipo_veiculo'].nunique()}")

    motoristas = gerar_motoristas()
    motoristas.to_parquet("../data/bronze/drivers/drivers.parquet", index=False)
    print(f"  Motoristas   : {len(motoristas)}")
    print(f"  Perfis risco : {motoristas['perfil_risco'].value_counts().to_dict()}")

    # ── 2. Viagens ───────────────────────────────────────────────
    secao("2/4  Viagens")
    from generate_trips import gerar_viagens, gerar_abastecimentos, gerar_ocorrencias

    viagens = gerar_viagens(frota, motoristas)
    viagens.to_parquet("../data/bronze/trips/trips.parquet", index=False)

    print(f"  Viagens      : {len(viagens):,}")
    print(f"  Período      : {viagens['data_saida'].min()[:10]}  →  {viagens['data_saida'].max()[:10]}")
    print(f"  Dist. média  : {viagens['distancia_km'].mean():.0f} km")
    print(f"  Frete médio  : R$ {viagens['frete_reais'].mean():,.2f}")
    vc = viagens["status_entrega"].value_counts()
    for k, v in vc.items():
        pct = v / len(viagens) * 100
        print(f"    {k:<15} {v:>5}  ({pct:.1f}%)")

    # ── 3. Abastecimentos e Ocorrências ──────────────────────────
    secao("3/4  Abastecimentos e ocorrências")

    abastecimentos = gerar_abastecimentos(viagens)
    abastecimentos.to_parquet("../data/bronze/refueling/refueling.parquet", index=False)
    print(f"  Abastecimentos : {len(abastecimentos):,}")
    print(f"  Custo diesel   : R$ {abastecimentos['custo_total'].sum():,.0f}")
    print(f"  Preço médio/L  : R$ {abastecimentos['preco_litro'].mean():.3f}")

    ocorrencias = gerar_ocorrencias(viagens)
    ocorrencias.to_parquet("../data/bronze/occurrences/occurrences.parquet", index=False)
    print(f"  Ocorrências    : {len(ocorrencias):,}")
    ocv = ocorrencias["tipo_ocorrencia"].value_counts()
    for k, v in ocv.items():
        print(f"    {k:<30} {v:>4}")
    print(f"  Custo total    : R$ {ocorrencias['custo_estimado'].sum():,.0f}")

    # ── 4. Manutenções ───────────────────────────────────────────
    secao("4/4  Manutenções")
    from generate_maintenance import gerar_manutencoes

    manutencoes = gerar_manutencoes(frota, viagens)
    manutencoes.to_parquet("../data/bronze/maintenance/maintenance.parquet", index=False)
    print(f"  Manutenções    : {len(manutencoes):,}")
    print(f"  Custo total    : R$ {manutencoes['custo_reais'].sum():,.0f}")

    # ── Resumo final ─────────────────────────────────────────────
    elapsed = time.time() - t0
    secao(f"Concluído em {elapsed:.1f}s")

    total_registros = len(frota) + len(motoristas) + len(viagens) + \
                      len(abastecimentos) + len(ocorrencias) + len(manutencoes)
    print(f"  Total de registros gerados : {total_registros:,}")
    print(f"  Arquivos em               : ../data/bronze/")
    print()

    # Tabela de tamanhos dos arquivos
    arquivos = {
        "fleet.parquet":       "../data/bronze/fleet/fleet.parquet",
        "drivers.parquet":     "../data/bronze/drivers/drivers.parquet",
        "trips.parquet":       "../data/bronze/trips/trips.parquet",
        "refueling.parquet":   "../data/bronze/refueling/refueling.parquet",
        "occurrences.parquet": "../data/bronze/occurrences/occurrences.parquet",
        "maintenance.parquet": "../data/bronze/maintenance/maintenance.parquet",
    }
    print(f"  {'Arquivo':<25} {'Registros':>10} {'Tamanho':>10}")
    print(f"  {'─'*47}")
    for nome, caminho in arquivos.items():
        df   = pd.read_parquet(caminho)
        size = os.path.getsize(caminho) / 1024
        print(f"  {nome:<25} {len(df):>10,} {size:>8.1f} KB")


if __name__ == "__main__":
    main()
