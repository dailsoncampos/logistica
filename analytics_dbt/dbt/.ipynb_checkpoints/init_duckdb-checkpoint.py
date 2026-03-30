"""
init_duckdb.py
Inicializa o banco DuckDB e registra os Parquets Bronze como views,
tornando-os acessíveis para os modelos dbt sem precisar de um warehouse externo.

Execute ANTES de rodar `dbt run`:
    python init_duckdb.py
"""

import duckdb
import os

DB_PATH     = r'C:\Users\dails\OneDrive\Workspace\dv_perfomance\portfolio\log\analytics_dbt\dbt\freight.duckdb'
BRONZE_PATH = r'C:\Users\dails\OneDrive\Workspace\dv_perfomance\portfolio\log\data_generation\data\bronze'

TABELAS = {
    "raw_trips":       os.path.join(BRONZE_PATH, "trips",       "trips.parquet"),
    "raw_fleet":       os.path.join(BRONZE_PATH, "fleet",       "fleet.parquet"),
    "raw_drivers":     os.path.join(BRONZE_PATH, "drivers",     "drivers.parquet"),
    "raw_refueling":   os.path.join(BRONZE_PATH, "refueling",   "refueling.parquet"),
    "raw_occurrences": os.path.join(BRONZE_PATH, "occurrences", "occurrences.parquet"),
    "raw_maintenance": os.path.join(BRONZE_PATH, "maintenance", "maintenance.parquet"),
}

def init():
    con = duckdb.connect(DB_PATH)
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")

    for nome, caminho in TABELAS.items():
        con.execute(f"""
            CREATE OR REPLACE VIEW raw.{nome}
            AS SELECT * FROM read_parquet('{caminho}')
        """)
        n = con.execute(f"SELECT COUNT(*) FROM raw.{nome}").fetchone()[0]
        print(f"  raw.{nome:<20}  {n:>7,} linhas")

    con.close()
    print(f"\n[OK] DuckDB inicializado em: {DB_PATH}")

if __name__ == "__main__":
    init()