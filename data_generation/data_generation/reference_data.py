"""
Dados de referência brasileiros para geração realista dos dados sintéticos.
Baseados em dados públicos do IBGE, ANTT e DNIT.
"""

# Principais pares de origem/destino no transporte rodoviário brasileiro
# (cidade, UF, código_ibge, latitude, longitude)
MUNICIPIOS = [
    {"nome": "São Paulo",       "uf": "SP", "ibge": 3550308, "lat": -23.5505, "lon": -46.6333},
    {"nome": "Campinas",        "uf": "SP", "ibge": 3509502, "lat": -22.9056, "lon": -47.0608},
    {"nome": "Ribeirão Preto",  "uf": "SP", "ibge": 3543402, "lat": -21.1767, "lon": -47.8208},
    {"nome": "Santos",          "uf": "SP", "ibge": 3548500, "lat": -23.9618, "lon": -46.3322},
    {"nome": "Rio de Janeiro",  "uf": "RJ", "ibge": 3304557, "lat": -22.9068, "lon": -43.1729},
    {"nome": "Belo Horizonte",  "uf": "MG", "ibge": 3106200, "lat": -19.9167, "lon": -43.9345},
    {"nome": "Uberlândia",      "uf": "MG", "ibge": 3170206, "lat": -18.9186, "lon": -48.2772},
    {"nome": "Curitiba",        "uf": "PR", "ibge": 4106902, "lat": -25.4284, "lon": -49.2733},
    {"nome": "Londrina",        "uf": "PR", "ibge": 4113700, "lat": -23.3045, "lon": -51.1696},
    {"nome": "Maringá",         "uf": "PR", "ibge": 4115200, "lat": -23.4205, "lon": -51.9333},
    {"nome": "Porto Alegre",    "uf": "RS", "ibge": 4314902, "lat": -30.0346, "lon": -51.2177},
    {"nome": "Caxias do Sul",   "uf": "RS", "ibge": 4305108, "lat": -29.1681, "lon": -51.1794},
    {"nome": "Florianópolis",   "uf": "SC", "ibge": 4205407, "lat": -27.5954, "lon": -48.5480},
    {"nome": "Joinville",       "uf": "SC", "ibge": 4209102, "lat": -26.3044, "lon": -48.8487},
    {"nome": "Goiânia",         "uf": "GO", "ibge": 5208707, "lat": -16.6869, "lon": -49.2648},
    {"nome": "Anápolis",        "uf": "GO", "ibge": 5201108, "lat": -16.3281, "lon": -48.9528},
    {"nome": "Brasília",        "uf": "DF", "ibge": 5300108, "lat": -15.7801, "lon": -47.9292},
    {"nome": "Salvador",        "uf": "BA", "ibge": 2927408, "lat": -12.9714, "lon": -38.5014},
    {"nome": "Feira de Santana","uf": "BA", "ibge": 2910057, "lat": -12.2664, "lon": -38.9663},
    {"nome": "Recife",          "uf": "PE", "ibge": 2611606, "lat": -8.0476,  "lon": -34.8770},
    {"nome": "Fortaleza",       "uf": "CE", "ibge": 2304400, "lat": -3.7172,  "lon": -38.5433},
    {"nome": "Manaus",          "uf": "AM", "ibge": 1302603, "lat": -3.1190,  "lon": -60.0217},
    {"nome": "Belém",           "uf": "PA", "ibge": 1501402, "lat": -1.4558,  "lon": -48.5044},
    {"nome": "Cuiabá",          "uf": "MT", "ibge": 5103403, "lat": -15.6014, "lon": -56.0979},
    {"nome": "Campo Grande",    "uf": "MS", "ibge": 5002704, "lat": -20.4697, "lon": -54.6201},
]

# Tipos de veículo com parâmetros técnicos realistas
TIPOS_VEICULO = [
    {
        "tipo": "Truck 4x2",
        "capacidade_ton": 14.0,
        "consumo_medio_kmL": 4.2,
        "consumo_desvio": 0.4,
        "custo_manutencao_km": 0.18,
        "depreciacao_mensal": 2800,
    },
    {
        "tipo": "Bitruck 6x2",
        "capacidade_ton": 23.0,
        "consumo_medio_kmL": 3.5,
        "consumo_desvio": 0.5,
        "custo_manutencao_km": 0.24,
        "depreciacao_mensal": 3600,
    },
    {
        "tipo": "Carreta LS 6x2",
        "capacidade_ton": 33.0,
        "consumo_medio_kmL": 2.9,
        "consumo_desvio": 0.5,
        "custo_manutencao_km": 0.31,
        "depreciacao_mensal": 4500,
    },
    {
        "tipo": "Carreta 2 eixos 6x4",
        "capacidade_ton": 41.5,
        "consumo_medio_kmL": 2.6,
        "consumo_desvio": 0.6,
        "custo_manutencao_km": 0.38,
        "depreciacao_mensal": 5200,
    },
    {
        "tipo": "Vanderleia 9 eixos",
        "capacidade_ton": 74.0,
        "consumo_medio_kmL": 2.1,
        "consumo_desvio": 0.4,
        "custo_manutencao_km": 0.52,
        "depreciacao_mensal": 7000,
    },
]

# Tipos de carga transportada
TIPOS_CARGA = [
    {"tipo": "Granel sólido",       "valor_medio_ton": 800,    "risco_avaria": 0.005},
    {"tipo": "Granel líquido",      "valor_medio_ton": 2200,   "risco_avaria": 0.008},
    {"tipo": "Carga geral",         "valor_medio_ton": 4500,   "risco_avaria": 0.015},
    {"tipo": "Frigorificada",       "valor_medio_ton": 9000,   "risco_avaria": 0.025},
    {"tipo": "Perigosa (MOPP)",     "valor_medio_ton": 3500,   "risco_avaria": 0.012},
    {"tipo": "Indivisível/especial","valor_medio_ton": 18000,  "risco_avaria": 0.003},
    {"tipo": "Contêiner",           "valor_medio_ton": 6000,   "risco_avaria": 0.010},
    {"tipo": "Veículos",            "valor_medio_ton": 35000,  "risco_avaria": 0.008},
]

# Clientes fictícios da transportadora (setores que mais usam frete rodoviário)
CLIENTES = [
    {"nome": "Agro Exporta Ltda",       "segmento": "Agronegócio",   "sla_dias": 3},
    {"nome": "FrigoBrasil S.A.",         "segmento": "Alimentos",     "sla_dias": 2},
    {"nome": "Distribuidora NordEst",    "segmento": "Distribuição",  "sla_dias": 4},
    {"nome": "Auto Peças Sul",           "segmento": "Automotivo",    "sla_dias": 2},
    {"nome": "Cimentos Centro-Oeste",    "segmento": "Construção",    "sla_dias": 5},
    {"nome": "Pharma Logistics",         "segmento": "Farmacêutico",  "sla_dias": 1},
    {"nome": "E-Commerce Express",       "segmento": "Varejo",        "sla_dias": 2},
    {"nome": "Papel & Celulose Norte",   "segmento": "Papel/celulose","sla_dias": 6},
    {"nome": "Petroquímica Leste",       "segmento": "Petroquímico",  "sla_dias": 3},
    {"nome": "Cooperativa Grãos Sul",    "segmento": "Agronegócio",   "sla_dias": 4},
]

# Tipos de ocorrência com probabilidade e impacto
TIPOS_OCORRENCIA = [
    {"tipo": "Atraso na entrega",     "prob": 0.045, "impacto": "baixo",  "custo_medio": 350},
    {"tipo": "Avaria em carga",       "prob": 0.012, "impacto": "medio",  "custo_medio": 4200},
    {"tipo": "Acidente sem vítimas",  "prob": 0.008, "impacto": "alto",   "custo_medio": 18000},
    {"tipo": "Acidente com vítimas",  "prob": 0.001, "impacto": "critico","custo_medio": 75000},
    {"tipo": "Furto/roubo de carga",  "prob": 0.006, "impacto": "alto",   "custo_medio": 32000},
    {"tipo": "Pane mecânica",         "prob": 0.018, "impacto": "baixo",  "custo_medio": 1800},
    {"tipo": "Multa de trânsito",     "prob": 0.022, "impacto": "baixo",  "custo_medio": 280},
    {"tipo": "Bloqueio de rodovia",   "prob": 0.009, "impacto": "medio",  "custo_medio": 600},
]

# Postos de combustível por corredor (simplificado)
REDES_POSTO = ["Ipiranga", "Shell", "BR Distribuidora", "Raízen", "Ale", "Independente"]

# Tipo de manutenção
TIPOS_MANUTENCAO = [
    {"tipo": "Preventiva",      "custo_medio": 1200,  "tempo_horas": 8,  "periodicidade_km": 15000},
    {"tipo": "Corretiva leve",  "custo_medio": 2800,  "tempo_horas": 16, "periodicidade_km": None},
    {"tipo": "Corretiva grave", "custo_medio": 9500,  "tempo_horas": 48, "periodicidade_km": None},
    {"tipo": "Revisão geral",   "custo_medio": 4500,  "tempo_horas": 24, "periodicidade_km": 60000},
    {"tipo": "Pneus",           "custo_medio": 3200,  "tempo_horas": 4,  "periodicidade_km": 80000},
]
