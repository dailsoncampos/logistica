"""
export_to_powerbi.py
Script para exportar dados do DuckDB para arquivos CSV otimizados para Power BI
"""

import os
import duckdb
import pandas as pd
from pathlib import Path

# Configuração de caminhos
PROJECT_ROOT = Path(__file__).parent
DBT_DIR = PROJECT_ROOT / 'analytics_dbt' / 'dbt'
DB_PATH = DBT_DIR / 'freight.duckdb'
EXPORT_PATH = PROJECT_ROOT / 'exports'

# Criar diretórios de exportação
os.makedirs(EXPORT_PATH / 'powerbi', exist_ok=True)
os.makedirs(EXPORT_PATH / 'csv', exist_ok=True)

def export_marts():
    """Exporta as tabelas Gold (marts) para Power BI"""
    print("=" * 80)
    print("📊 EXPORTAÇÃO DE DADOS PARA POWER BI")
    print("=" * 80)
    
    # Conectar ao DuckDB
    con = duckdb.connect(str(DB_PATH))
    
    print(f"\n🔗 Conectado a: {DB_PATH}")
    
    # 1. Mart Fleet Performance
    print("\n💾 Exportando Mart Fleet Performance...")
    frota = con.execute('SELECT * FROM main_marts.mart_fleet_performance').df()
    output_file = EXPORT_PATH / 'powerbi' / 'frota_performance.csv'
    frota.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ {output_file.name}: {len(frota)} linhas, {len(frota.columns)} colunas")
    
    # 2. Mart Driver Ranking
    print("\n💾 Exportando Mart Driver Ranking...")
    motoristas = con.execute('SELECT * FROM main_marts.mart_driver_ranking').df()
    output_file = EXPORT_PATH / 'powerbi' / 'motoristas_ranking.csv'
    motoristas.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ {output_file.name}: {len(motoristas)} linhas, {len(motoristas.columns)} colunas")
    
    # 3. Mart Route Risk
    print("\n💾 Exportando Mart Route Risk...")
    rotas = con.execute('SELECT * FROM main_marts.mart_route_risk').df()
    output_file = EXPORT_PATH / 'powerbi' / 'rotas_risco.csv'
    rotas.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ {output_file.name}: {len(rotas)} linhas, {len(rotas.columns)} colunas")
    
    # Resumo
    print("\n" + "=" * 80)
    print("✅ EXPORTAÇÃO CONCLUÍDA!")
    print("=" * 80)
    print(f"\n📁 Arquivos disponíveis em: {EXPORT_PATH / 'powerbi'}")
    print("\nArquivos exportados:")
    print("  1. frota_performance.csv")
    print("  2. motoristas_ranking.csv")
    print("  3. rotas_risco.csv")
    print("\n📊 Próximos passos:")
    print("  1. Abrir Power BI Desktop")
    print("  2. Obter Dados > Texto/CSV")
    print("  3. Importar os 3 arquivos CSV")
    print("  4. Criar relacionamentos e dashboards")
    
    con.close()
    
    return frota, motoristas, rotas


def export_intermediate():
    """Exporta as tabelas Intermediate para análise detalhada"""
    print("\n" + "=" * 80)
    print("📊 EXPORTAÇÃO DE TABELAS INTERMEDIATE (OPCIONAL)")
    print("=" * 80)
    
    con = duckdb.connect(str(DB_PATH))
    
    # CPK Mensal
    print("\n💾 Exportando CPK Mensal...")
    cpk = con.execute('SELECT * FROM main_intermediate.int_cpk_per_vehicle').df()
    output_file = EXPORT_PATH / 'csv' / 'cpk_mensal.csv'
    cpk.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ {output_file.name}: {len(cpk)} linhas")
    
    # Driver Score Trimestral
    print("\n💾 Exportando Driver Score Trimestral...")
    scores = con.execute('SELECT * FROM main_intermediate.int_driver_score').df()
    output_file = EXPORT_PATH / 'csv' / 'driver_score_trimestral.csv'
    scores.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ {output_file.name}: {len(scores)} linhas")
    
    # OTD Cliente Mensal
    print("\n💾 Exportando OTD Cliente Mensal...")
    otd = con.execute('SELECT * FROM main_intermediate.int_otd_by_client').df()
    output_file = EXPORT_PATH / 'csv' / 'otd_cliente_mensal.csv'
    otd.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ {output_file.name}: {len(otd)} linhas")
    
    print(f"\n✅ Tabelas intermediate exportadas para: {EXPORT_PATH / 'csv'}")
    
    con.close()


def generate_summary():
    """Gera resumo estatístico dos dados"""
    con = duckdb.connect(str(DB_PATH))
    
    frota = con.execute('SELECT * FROM main_marts.mart_fleet_performance').df()
    motoristas = con.execute('SELECT * FROM main_marts.mart_driver_ranking').df()
    rotas = con.execute('SELECT * FROM main_marts.mart_route_risk').df()
    
    print("\n" + "=" * 80)
    print("📈 RESUMO ESTATÍSTICO")
    print("=" * 80)
    
    print("\n🚛 FROTA:")
    print(f"  Total Veículos: {len(frota)}")
    print(f"  CPK Médio: R$ {frota['cpk_medio'].mean():.4f}/km")
    print(f"  Margem Bruta Média: {frota['margem_bruta_pct'].mean():.2f}%")
    print(f"  Total KM: {frota['total_km_rodados'].sum():,.0f}")
    
    print("\n👨‍✈️ MOTORISTAS:")
    print(f"  Total Ativos: {len(motoristas)}")
    print(f"  Score Médio: {motoristas['score_motorista'].mean():.1f}")
    print(f"  OTD Médio: {motoristas['otd_pct'].mean():.1f}%")
    print(f"  Total Viagens: {motoristas['n_viagens'].sum():,}")
    
    print("\n🛣️ ROTAS:")
    print(f"  Total Corredores: {len(rotas)}")
    print(f"  Score Risco Médio: {rotas['score_risco'].mean():.2f}")
    print(f"  Taxa Sinistro Média: {rotas['taxa_sinistro_pct'].mean():.2f}%")
    
    con.close()


if __name__ == "__main__":
    try:
        # Exportar tabelas principais (marts)
        frota, motoristas, rotas = export_marts()
        
        # Perguntar se deseja exportar intermediate
        print("\n" + "-" * 80)
        resposta = input("Deseja exportar também as tabelas Intermediate? (s/n): ")
        if resposta.lower() in ['s', 'sim', 'y', 'yes']:
            export_intermediate()
        
        # Gerar resumo
        generate_summary()
        
    except Exception as e:
        print(f"\n❌ Erro durante exportação: {e}")
        print("\nVerifique se:")
        print("  1. O arquivo freight.duckdb existe")
        print("  2. O pipeline dbt foi executado (dbt run)")
        print("  3. As tabelas marts foram criadas")
