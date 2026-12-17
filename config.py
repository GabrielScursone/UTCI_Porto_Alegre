"""
Configurações gerais do projeto.

Edite aqui o caminho dos dados, o período de análise, os limiares e os modelos.
Os dois scripts principais (artigo1_taac.py e artigo2_esi.py) leem este arquivo.
"""
from pathlib import Path

# ---------------------------------------------------------------------------
# Caminhos
# ---------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = RAIZ / "dados"
ARQUIVO_DADOS = PASTA_DADOS / "inmet_A801_horario_UTCI_IBUTG_lucas.csv"
PASTA_RESULTADOS = RAIZ / "resultados"

# ---------------------------------------------------------------------------
# Estação INMET A801 (Porto Alegre, Jardim Botânico)
# Confira lat/lon/alt no cabeçalho do CSV bruto do INMET antes da submissão.
# Esses valores só entram no cálculo da posição do Sol (efeito muito pequeno).
# ---------------------------------------------------------------------------
LATITUDE = -30.05361111
LONGITUDE = -51.17472221
ALTITUDE_M = 41.18
FUSO_HORARIO_H = -3          # hora local fixa (UTC-3), sem horário de verão
# O INMET registra a radiação acumulada na hora que TERMINA no horário indicado
# (ex.: 16 UTC = 15h00 a 16h00 UTC). Por isso a posição do Sol é calculada
# no meio do intervalo, 30 min antes.
DESLOCAMENTO_SOLAR_MIN = -30

# ---------------------------------------------------------------------------
# Período de análise (anos completos)
# ---------------------------------------------------------------------------
ANO_INICIAL = 2001
ANO_FINAL = 2025

# Critérios de completude
MIN_HORAS_DIA = 18           # horas válidas para aceitar um dia
MIN_FRACAO_MES = 0.70        # fração de horas válidas para aceitar um mês
MIN_FRACAO_ANO = 0.80        # fração de horas válidas para aceitar um ano

# ---------------------------------------------------------------------------
# Categorias de estresse do UTCI (Błażejczyk et al., 2013)
# ---------------------------------------------------------------------------
UTCI_CATEGORIAS = [
    (-999, -40, "Frio extremo"),
    (-40, -27, "Frio muito forte"),
    (-27, -13, "Frio forte"),
    (-13, 0, "Frio moderado"),
    (0, 9, "Frio leve"),
    (9, 26, "Sem estresse"),
    (26, 32, "Calor moderado"),
    (32, 38, "Calor forte"),
    (38, 46, "Calor muito forte"),
    (46, 999, "Calor extremo"),
]

# Limiares usados nos alertas e nos indicadores anuais
LIMIARES_CALOR = {"calor_forte": 32.0, "calor_muito_forte": 38.0}
LIMIARES_FRIO = {"frio_moderado": 0.0, "frio_leve": 9.0}

# Limiares ilustrativos para o IBUTG (°C). AJUSTE conforme a NR-15 Anexo 3
# (limite depende da taxa metabólica da atividade) antes de usar no artigo.
LIMIARES_IBUTG = {"ibutg_28": 28.0, "ibutg_30": 30.0}

# Ondas de calor/frio em UTCI: percentil por dia do ano (janela ±7 dias)
PERCENTIL_ONDA_CALOR = 90
PERCENTIL_ONDA_FRIO = 10
JANELA_DIAS_PERCENTIL = 7
DURACAO_MIN_ONDA = 3

# ---------------------------------------------------------------------------
# Artigo 1: previsão
# ---------------------------------------------------------------------------
HORIZONTES_H = [1, 6, 24]

# Validação em janela crescente: treina até o ano anterior e testa no ano.
ANOS_VALIDACAO = [2018, 2019, 2020, 2021, 2022, 2023]
# Teste final, separado e usado uma única vez (hiperparâmetros fixos a priori)
ANOS_TESTE = [2024, 2025]
AVALIAR_TESTE_FINAL = True

# Modelos disponíveis: "elasticnet", "lightgbm", "xgboost", "catboost"
MODELOS = ["elasticnet", "lightgbm", "xgboost"]
# Modelo usado para SHAP, probabilidades e estudo de caso
MODELO_PRINCIPAL = "lightgbm"

# Hiperparâmetros fixos (definidos antes de olhar o teste)
PARAMS_LIGHTGBM = dict(n_estimators=600, learning_rate=0.05, num_leaves=63,
                       min_child_samples=50, subsample=0.8, subsample_freq=1,
                       colsample_bytree=0.8, reg_lambda=1.0, verbose=-1)
PARAMS_XGBOOST = dict(n_estimators=600, learning_rate=0.05, max_depth=7,
                      min_child_weight=5, subsample=0.8, colsample_bytree=0.8,
                      reg_lambda=1.0, tree_method="hist")
PARAMS_CATBOOST = dict(iterations=800, learning_rate=0.08, depth=7,
                       loss_function="RMSE", verbose=0)

# Quantis do intervalo de previsão (resíduos empíricos por hora do dia)
QUANTIS_INTERVALO = (0.05, 0.95)

# Amostra usada no SHAP (por horizonte)
N_AMOSTRA_SHAP = 4000

# ---------------------------------------------------------------------------
# Artigo 2: lacunas e imputação
# ---------------------------------------------------------------------------
VARIAVEIS_IMPUTACAO = ["t", "td", "ur", "vvel", "rad_w", "p_est"]
COMPRIMENTOS_LACUNA_H = [1, 3, 6, 12, 24, 48, 72, 168]
N_LACUNAS_POR_COMPRIMENTO = 200
ANOS_TREINO_IMPUTADOR = (2001, 2015)    # imputador LightGBM aprende aqui
ANOS_AVALIACAO_IMPUTACAO = (2016, 2025)  # lacunas artificiais inseridas aqui
METODOS_IMPUTACAO = ["linear", "pchip", "climatologia", "clim_anom_linear",
                     "clim_anom_amortecida", "lightgbm_contexto"]
TAU_AMORTECIMENTO_H = 24.0
MAX_LACUNA_REAL_PREENCHER_H = 168      # lacunas reais maiores ficam vazias
N_BOOTSTRAP = 500

# Qual UTCI usar nas análises do artigo 1:
#   "recalculado" = método documentado em src/conforto.py (padrão dos manuscritos)
#   "arquivo"     = coluna UTCI do CSV do Lucas (usar quando a fórmula estiver descrita)
FONTE_UTCI = "recalculado"

# Idioma dos textos das figuras: "pt" para revisar, "en" para a submissão
IDIOMA_FIGURAS = "pt"

SEMENTE = 42
N_JOBS = -1   # núcleos usados pelos modelos (-1 = todos)
