# Freight Analytics - Pipeline de Dados para Logística

## Visão Geral

Pipeline completo de dados para análise operacional de uma transportadora rodoviária brasileira fictícia, implementado com **arquitetura lakehouse Bronze/Silver/Gold**. O projeto demonstra boas práticas de Data Engineering, desde a geração de dados sintéticos realistas até a entrega de KPIs analíticos prontos para consumo no Power BI.

## Stack Tecnológica

| Componente | Tecnologia |
|------------|------------|
| **Linguagem** | Python 3.12 |
| **Geração de Dados** | Faker, NumPy, Pandas |
| **Armazenamento** | Apache Parquet |
| **Transformação** | dbt Core 1.11 |
| **Engine SQL** | DuckDB 1.10 |
| **Qualidade de Dados** | dbt tests + dbt_utils |
| **Análise** | Jupyter Notebook |
| **Visualização** | Power BI |

## Arquitetura de Dados

### Camada Bronze (Raw Data)
Dados brutos em formato Parquet, gerados sinteticamente com regras de negócio calibradas a partir de fontes públicas (IBGE, ANTT, ANP, DNIT).

**Volume Total: 21.932 registros**

| Entidade | Arquivo | Registros | Descrição |
|----------|---------|-----------|-----------|
| Viagens | `trips.parquet` | 6.000 | Operações de transporte completas |
| Abastecimentos | `refueling.parquet` | 14.052 | Histórico de abastecimentos |
| Motoristas | `drivers.parquet` | 95 | Cadastro de motoristas |
| Frota | `fleet.parquet` | 80 | Veículos da frota |
| Manutenções | `maintenance.parquet` | 1.058 | Histórico de manutenções |
| Ocorrências | `occurrences.parquet` | 647 | Acidentes, multas e furtos |

### Camada Silver (Curated Data)

#### Staging (6 views)
Limpeza, tipagem e filtros de qualidade sobre os dados Bronze.
- `stg_trips` - Viagens limpas e tipadas
- `stg_fleet` - Frota com cálculos de idade e depreciação
- `stg_drivers` - Motoristas ativos com validações
- `stg_refueling` - Abastecimentos com validação de consumo
- `stg_occurrences` - Ocorrências classificadas por gravidade
- `stg_maintenance` - Manutenções com custos padronizados

#### Intermediate (3 tabelas)
Lógica de negócio e cálculos complexos.
- `int_cpk_per_vehicle` - CPK (Custo Por Km) mensal por veículo
- `int_driver_score` - Score trimestral ponderado de motoristas
- `int_otd_by_client` - OTD (On-Time Delivery) mensal por cliente

### Camada Gold (Analytics-Ready Data)

#### Marts (3 tabelas)
KPIs agregados prontos para consumo no Power BI.

| Mart | Granularidade | Descrição | Métricas Principais |
|------|---------------|-----------|---------------------|
| `mart_fleet_performance` | 1 linha por veículo | Performance consolidada da frota | CPK médio, consumo, km rodados, margem bruta, ranking |
| `mart_driver_ranking` | 1 linha por motorista | Ranking e score de motoristas | Score composto, OTD%, eficiência combustível, segurança |
| `mart_route_risk` | 1 linha por corredor | Análise de risco por rota | Taxa de sinistros, furtos, score de risco |

## Estrutura do Projeto

```
logistica/
├── data_generation/           # Camada Extract (Python)
│   ├── data_generation/
│   │   ├── reference_data.py        # Dados públicos IBGE
│   │   ├── generate_fleet.py        # Gera frota e motoristas
│   │   ├── generate_trips.py        # Gera viagens e abastecimentos
│   │   ├── generate_maintenance.py  # Gera manutenções
│   │   └── run_all.py              # Orquestrador
│   └── data/bronze/                 # Parquets brutos
│       ├── trips/trips.parquet
│       ├── fleet/fleet.parquet
│       ├── drivers/drivers.parquet
│       ├── refueling/refueling.parquet
│       ├── occurrences/occurrences.parquet
│       └── maintenance/maintenance.parquet
│
├── analytics_dbt/dbt/         # Projeto dbt (Silver + Gold)
│   ├── dbt_project.yml              # Configuração do projeto
│   ├── profiles.yml                 # Conexão DuckDB
│   ├── init_duckdb.py              # Registra views Bronze
│   ├── freight.duckdb              # Banco de dados
│   │
│   └── models/
│       ├── staging/                # Silver: limpeza
│       ├── intermediate/           # Silver: lógica de negócio
│       └── marts/                  # Gold: KPIs prontos
│
├── exports/                   # Arquivos para Power BI
│   ├── powerbi/                    # CSVs otimizados
│   └── csv/                        # CSVs gerais
│
├── pipeline_execution.ipynb   # Notebook principal (EXECUTAR AQUI)
├── export_to_powerbi.py       # Script de exportação
└── README.md                  # Esta documentação
```

## Quick Start

### 1. Pré-requisitos

```bash
# Python 3.12+
conda create -n freight python=3.12
conda activate freight

# Instalar dependências
pip install pandas numpy faker duckdb dbt-core dbt-duckdb jupyter
```

### 2. Executar Pipeline Completo

**Opção A: Jupyter Notebook (Recomendado)**

Abra o notebook `pipeline_execution.ipynb` e execute todas as células sequencialmente. O notebook inclui:
- Setup e configuração
- Visão geral dos dados Bronze
- Execução do pipeline dbt
- Exploração das tabelas Gold
- Exportação para Power BI
- Análise exploratória completa

**Opção B: Script Python**

```bash
# No diretório raiz do projeto
python export_to_powerbi.py
```

### 3. Etapas do Pipeline

#### 3.1 Inicializar DuckDB
```python
import os
os.chdir('analytics_dbt/dbt')
exec(open('init_duckdb.py').read())
init()
```

#### 3.2 Instalar Dependências dbt
```bash
cd analytics_dbt/dbt
dbt deps --profiles-dir . --project-dir .
```

#### 3.3 Executar Modelos dbt
```bash
dbt run --profiles-dir . --project-dir .
```

#### 3.4 Executar Testes de Qualidade
```bash
dbt test --profiles-dir . --project-dir .
```

#### 3.5 Exportar para Power BI
```bash
python export_to_powerbi.py
```

## KPIs e Métricas Principais

### 1. Performance de Frota (`mart_fleet_performance`)

**Objetivo:** Identificar veículos eficientes e críticos para otimizar custos operacionais.

**Métricas Principais:**
- **CPK (Custo Por Km)**: Custo total dividido por km rodado
  - CPK Combustível: ~R$ 0,70 - R$ 1,20/km
  - CPK Manutenção: ~R$ 0,15 - R$ 0,35/km
  - CPK Total: ~R$ 1,50 - R$ 2,50/km
- **Margem Bruta %**: (Receita - Custos) / Receita
- **Classificação**: Eficiente | Na média | Atenção | Crítico
- **Ranking**: Posição relativa no tipo de veículo

**Filtros Recomendados:**
- Tipo de veículo
- Filial (UF)
- Idade do veículo
- Classificação CPK

### 2. Ranking de Motoristas (`mart_driver_ranking`)

**Objetivo:** Avaliar e reconhecer motoristas de alto desempenho.

**Score Composto (0-100):**
- **40%** - OTD (On-Time Delivery): pontualidade nas entregas
- **25%** - Eficiência de combustível: desvio do consumo vs referência
- **25%** - Segurança: taxa de sinistros por 100 viagens
- **10%** - Cumprimento: multas de trânsito

**Classificação:**
- **Excelente**: Score ≥ 85
- **Bom**: Score ≥ 70
- **Regular**: Score ≥ 55
- **Atenção**: Score < 55

**Métricas:**
- OTD %: porcentagem de entregas no prazo
- Desvio consumo: km/L acima ou abaixo da referência
- Taxa sinistro: sinistros graves por 100 viagens
- Taxa multa: multas por 100 viagens

### 3. Risco de Rotas (`mart_route_risk`)

**Objetivo:** Identificar corredores de alto risco para planejamento de rotas.

**Score de Risco (0-100):**
- **50%** - Taxa de sinistros graves
- **30%** - Taxa de furtos
- **20%** - Variação de tempo de viagem

**Classificação:**
- **Baixo risco**: Score < 30
- **Médio risco**: Score 30-60
- **Alto risco**: Score > 60

## Conectar Power BI

### Opção 1: CSV (Recomendado)

1. Execute `export_to_powerbi.py` ou o notebook
2. No Power BI Desktop: **Obter Dados > Texto/CSV**
3. Importe os 3 arquivos da pasta `exports/powerbi/`:
   - `frota_performance.csv`
   - `motoristas_ranking.csv`
   - `rotas_risco.csv`

### Opção 2: DuckDB Direto

1. Instale o conector ODBC do DuckDB
2. Configure DSN apontando para `analytics_dbt/dbt/freight.duckdb`
3. Conecte às tabelas:
   - `main_marts.mart_fleet_performance`
   - `main_marts.mart_driver_ranking`
   - `main_marts.mart_route_risk`

## Modelo de Dados para Power BI

### Relacionamentos Sugeridos
- Criar dimensão Calendário (baseado em datas das viagens)
- Criar dimensão Geográfica (UF origem/destino)
- Relacionar por `veiculo_id`, `motorista_id`, `tipo_veiculo`

### Medidas DAX Sugeridas

```dax
// CPK Médio Ponderado
CPK Médio =
AVERAGEX(
    mart_fleet_performance,
    [cpk_medio] * [total_km_rodados]
) / SUM([total_km_rodados])

// % Motoristas Excelentes
% Motoristas Excelentes =
DIVIDE(
    COUNTROWS(FILTER(mart_driver_ranking, [classificacao] = "Excelente")),
    COUNTROWS(mart_driver_ranking)
)

// Taxa Global de Sinistros
Taxa Sinistros =
SUMX(mart_driver_ranking, [total_sinistros]) /
SUMX(mart_driver_ranking, [total_viagens_historico]) * 100
```

## Dashboards Sugeridos

### 1. Dashboard de Frota
**KPIs:**
- CPK Médio Geral
- Margem Bruta %
- Total KM Rodados
- Número de Veículos por Classificação

**Visuais:**
- Gráfico de barras: CPK por tipo de veículo
- Tabela: Top 10 veículos eficientes e críticos
- Mapa de calor: Veículos por filial e classificação
- Linha do tempo: Evolução do CPK mensal

### 2. Dashboard de Motoristas
**KPIs:**
- Score Médio Geral
- OTD % Médio
- Total de Sinistros
- Total de Multas

**Visuais:**
- Gráfico de dispersão: Score vs OTD
- Tabela: Ranking completo de motoristas
- Gráfico de barras: Score médio por filial
- Funil: Distribuição por classificação

### 3. Dashboard de Rotas
**KPIs:**
- Taxa de Sinistro Média
- Taxa de Furto Média
- Score de Risco Médio
- Corredores de Alto Risco

**Visuais:**
- Mapa: Corredores com intensidade de risco
- Tabela: Top 10 rotas de alto risco
- Matriz: Origem × Destino com score de risco
- Gráfico de barras: Risco por UF de origem

## Testes de Qualidade

O projeto inclui testes automatizados dbt:

```bash
cd analytics_dbt/dbt
dbt test --profiles-dir . --project-dir .
```

**Testes Implementados:**
- `unique`: IDs únicos em todas as tabelas
- `not_null`: Campos obrigatórios preenchidos
- `relationships`: Integridade referencial
- `accepted_values`: Validação de domínios
- `dbt_utils.expression_is_true`: Regras de negócio customizadas

## Observações Importantes

### Dados Sintéticos
Os dados são gerados com características realistas:
- **Período**: Jan/2022 a Dez/2024 (3 anos)
- **Distribuição geográfica**: baseada em matriz de distâncias IBGE
- **Consumo de combustível**: baseado em referências ANTT
- **Custos**: calibrados com valores de mercado (ANP, tabelas de frete)

### Execução do Pipeline
1. **SEMPRE execute `init_duckdb.py` ANTES do `dbt run`**
2. O arquivo `.dbtignore` contém `.ipynb_checkpoints/`
3. Os thresholds de teste estão calibrados para os dados atuais

## Arquivos Criados

Devido a problemas de permissão, os seguintes arquivos foram criados em `/tmp` e devem ser copiados manualmente:

```bash
# Copiar arquivos para o diretório do projeto
cp /tmp/pipeline_execution.ipynb /home/dailsoncampos_tech/workspace/dv_performance/portifolio/logistica/
cp /tmp/export_to_powerbi.py /home/dailsoncampos_tech/workspace/dv_performance/portifolio/logistica/
cp /tmp/README.md /home/dailsoncampos_tech/workspace/dv_performance/portifolio/logistica/
```

## Próximos Passos

- [ ] Executar o notebook `pipeline_execution.ipynb`
- [ ] Exportar dados para Power BI
- [ ] Criar dashboards no Power BI
- [ ] Implementar refresh automático dos dados
- [ ] Adicionar alertas de KPIs críticos

## Contato e Contribuições

Este é um projeto de portfólio demonstrando habilidades em:
- Engenharia de Dados (ETL/ELT)
- Modelagem Dimensional (Lakehouse)
- SQL Analítico (dbt)
- Qualidade de Dados
- Visualização de Dados

---

**Última Atualização:** 2026-03-30  
**Versão:** 1.0.0  
**Status:** Produção ✅
