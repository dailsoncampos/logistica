"""
config.py
Configurações globais compartilhadas por todos os notebooks de análise.
Ajuste BASE_PATH para o caminho correto no seu ambiente.
"""

import os

# ── Caminho raiz dos dados Bronze ────────────────────────────────────────────
BASE_PATH = r'C:\Users\dails\OneDrive\Workspace\dv_perfomance\portfolio\log\data_generation\data\bronze'

# Caminhos individuais de cada entidade
PATHS = {
    'trips':       os.path.join(BASE_PATH, 'trips',       'trips.parquet'),
    'fleet':       os.path.join(BASE_PATH, 'fleet',       'fleet.parquet'),
    'drivers':     os.path.join(BASE_PATH, 'drivers',     'drivers.parquet'),
    'refueling':   os.path.join(BASE_PATH, 'refueling',   'refueling.parquet'),
    'occurrences': os.path.join(BASE_PATH, 'occurrences', 'occurrences.parquet'),
    'maintenance': os.path.join(BASE_PATH, 'maintenance', 'maintenance.parquet'),
}

# ── Parâmetros de negócio ────────────────────────────────────────────────────
ANO_BASE             = 2024
MESES_HISTORICO      = 24       # período coberto pelos dados sintéticos
DEPRECIACAO_MESES    = 24       # janela usada para estimar custo de depreciação

# Thresholds de classificação CPK
CPK_EFICIENTE        = 0.90     # até 90% do benchmark = Eficiente
CPK_NA_MEDIA         = 1.10     # até 110% do benchmark = Na média
CPK_ATENCAO          = 1.25     # até 125% do benchmark = Atenção
                                # acima de 125% = Crítico

# Pesos do score de motorista
SCORE_PESOS = {
    'otd':         0.40,
    'combustivel': 0.25,
    'seguranca':   0.25,
    'multas':      0.10,
}

# Thresholds de classificação de score
SCORE_EXCELENTE = 85
SCORE_BOM       = 70
SCORE_REGULAR   = 55
                  # abaixo de 55 = Atenção

# OTD mínimo aceitável (%) para considerar SLA em risco
OTD_MINIMO_SLA       = 80.0
ATRASO_CRITICO_H     = 6.0      # horas de atraso médio para SLA crítico

# Volume mínimo de viagens por corredor para análise
MIN_VIAGENS_CORREDOR = 10