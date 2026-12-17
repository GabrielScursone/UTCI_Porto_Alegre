"""
Leitura da base horária INMET A801, controle de qualidade e agregações.

Convenções
- O índice do DataFrame é a hora UTC (como vem do INMET), em grade horária
  completa (horas ausentes viram linhas com NaN).
- A coluna "hora_local" e afins usam UTC-3 fixo.
- A radiação é convertida de kJ/m² (acumulado na hora) para W/m² médio.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import config as C

# Nomes curtos na ordem das colunas do arquivo do Lucas
NOMES_COLUNAS = ["data", "hora", "prec", "p_est", "p_mar", "rad_kj", "t", "td",
                 "tmax", "tmin", "tdmax", "tdmin", "ur", "vdir", "vraj", "vvel",
                 "utci", "ibutg"]

VARS_SENSOR = ["prec", "p_est", "p_mar", "rad_kj", "t", "td", "tmax", "tmin",
               "tdmax", "tdmin", "ur", "vdir", "vraj", "vvel"]


def ler_base(caminho=None) -> pd.DataFrame:
    """Lê o CSV (separador ';' e vírgula decimal) e devolve a grade horária UTC."""
    caminho = caminho or C.ARQUIVO_DADOS
    df = pd.read_csv(caminho, sep=";", decimal=",", encoding="utf-8-sig",
                     low_memory=False)
    # A versão mais recente do arquivo (Drive do CISC) traz uma coluna vazia
    # "Unnamed: 16" antes do UTCI; ela é descartada.
    df = df.loc[:, [c for c in df.columns if not str(c).startswith("Unnamed")]]
    if df.shape[1] != len(NOMES_COLUNAS):
        raise ValueError(f"Esperava {len(NOMES_COLUNAS)} colunas e encontrei {df.shape[1]}. "
                         "Confira o arquivo.")
    df.columns = NOMES_COLUNAS
    for c in NOMES_COLUNAS[2:]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    hora = pd.to_numeric(df["hora"], errors="coerce").astype(int) // 100
    datas = df["data"].astype(str)
    formato = "%Y-%m-%d" if datas.str.match(r"^\d{4}-\d{2}-\d{2}$").all() else "%d/%m/%Y"
    df.index = pd.to_datetime(datas, format=formato) + pd.to_timedelta(hora, unit="h")
    df.index.name = "datahora_utc"
    df = df.drop(columns=["data", "hora"])
    df = df[~df.index.duplicated(keep="first")].sort_index()
    grade = pd.date_range(df.index.min(), df.index.max(), freq="h", name="datahora_utc")
    return df.reindex(grade)


def adicionar_tempo_local(df: pd.DataFrame) -> pd.DataFrame:
    """Colunas de calendário em hora local fixa (UTC-3)."""
    local = df.index + pd.Timedelta(hours=C.FUSO_HORARIO_H)
    df = df.copy()
    df["datahora_local"] = local
    df["data_local"] = local.normalize()
    df["ano"] = local.year
    df["mes"] = local.month
    df["hora_local"] = local.hour
    df["doy"] = local.dayofyear
    estacao = {12: "DJF", 1: "DJF", 2: "DJF", 3: "MAM", 4: "MAM", 5: "MAM",
               6: "JJA", 7: "JJA", 8: "JJA", 9: "SON", 10: "SON", 11: "SON"}
    df["estacao"] = df["mes"].map(estacao)
    return df


def adicionar_sol(df: pd.DataFrame) -> pd.DataFrame:
    """Posição do Sol no meio da hora (função do painel do CISC) e céu claro de Haurwitz."""
    from src import conforto_cisc
    zen = conforto_cisc.zenite_meio_intervalo(df.index)
    df = df.copy()
    df["zenite"] = zen
    df["elev_sol"] = 90.0 - zen
    df["ghi_ceu_claro"] = conforto_cisc.ghi_ceu_claro_haurwitz(zen)
    return df


def controle_qualidade(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Testes simples e documentáveis. Devolve (df_limpo, relatorio).

    1. Limites físicos por variável.
    2. Radiação: valores negativos (ruído noturno) viram 0; acima do limite
       "extremamente raro" da BSRN (Long; Shi, 2008) viram NaN.
    3. Ponto de orvalho maior que a temperatura (tolerância 0,5 °C) vira NaN.
    4. Picos isolados de temperatura (salto > 6 °C para os dois vizinhos,
       em sentidos opostos).
    5. Temperatura travada (mesmo valor por 8 h ou mais).
    UTCI e IBUTG do arquivo são anulados quando alguma entrada foi descartada.
    """
    df = df.copy()
    rel = []

    def marca(nome, mascara, colunas):
        n = int(mascara.sum())
        rel.append({"teste": nome, "variaveis": ",".join(colunas), "n_horas": n})
        for c in colunas:
            df.loc[mascara, c] = np.nan

    limites = {"t": (-10, 45), "tmax": (-10, 46), "tmin": (-10, 45), "td": (-20, 35),
               "tdmax": (-20, 35), "tdmin": (-20, 35), "ur": (1, 100), "vvel": (0, 40),
               "vraj": (0, 60), "p_est": (950, 1050), "p_mar": (950, 1060),
               "prec": (0, 120), "vdir": (0, 360)}
    for c, (lo, hi) in limites.items():
        marca(f"limite_fisico_{c}", (df[c] < lo) | (df[c] > hi), [c])

    # Radiação
    df["rad_kj"] = df["rad_kj"].where(~(df["rad_kj"] < 0), 0.0)
    df["rad_w"] = df["rad_kj"] / 3.6
    noite = df["elev_sol"] < -2
    df.loc[noite & df["rad_w"].notna(), "rad_w"] = 0.0
    doy = df.index.dayofyear.to_numpy()
    sa = 1361.0 * (1 + 0.033 * np.cos(2 * np.pi * doy / 365.25))
    mu0 = np.clip(np.cos(np.radians(df["zenite"].to_numpy())), 0, None)
    limite_bsrn = 1.2 * sa * mu0 ** 1.2 + 50
    marca("radiacao_acima_limite_BSRN", pd.Series(df["rad_w"].to_numpy() > limite_bsrn,
                                                 index=df.index), ["rad_w", "rad_kj"])

    marca("orvalho_maior_que_temperatura", df["td"] > df["t"] + 0.5, ["td"])

    t = df["t"]
    d1, d2 = t - t.shift(1), t - t.shift(-1)
    pico = (d1.abs() > 6) & (d2.abs() > 6) & (np.sign(d1) == np.sign(d2))
    marca("pico_temperatura", pico, ["t"])

    grupo = (t != t.shift()).cumsum()
    tam = t.groupby(grupo).transform("size")
    marca("temperatura_travada_8h", (tam >= 8) & t.notna(), ["t"])

    # Índices derivados ficam inválidos se a entrada sumiu
    entradas_ok = df[["t", "ur", "vvel", "rad_w"]].notna().all(axis=1)
    antes = df["utci"].notna().sum()
    df.loc[~entradas_ok, ["utci", "ibutg"]] = np.nan
    rel.append({"teste": "utci_ibutg_sem_entrada_valida", "variaveis": "utci,ibutg",
                "n_horas": int(antes - df["utci"].notna().sum())})
    return df, pd.DataFrame(rel)


def carregar(caminho=None, recortar=True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Atalho: lê, adiciona Sol e calendário, faz QC e recorta o período."""
    df = ler_base(caminho)
    df = adicionar_sol(df)
    df, rel = controle_qualidade(df)
    df = adicionar_tempo_local(df)
    if recortar:
        df = df[(df["ano"] >= C.ANO_INICIAL) & (df["ano"] <= C.ANO_FINAL)]
    return df, rel


def resumo_completude(df: pd.DataFrame, colunas=("t", "ur", "vvel", "rad_w", "utci", "ibutg")):
    """Fração de horas válidas por ano para cada coluna."""
    return df.groupby("ano")[list(colunas)].apply(lambda g: g.notna().mean()).round(3)


def diario(df: pd.DataFrame, coluna: str = "utci", min_horas: int | None = None) -> pd.DataFrame:
    """Máximo, mínimo e média diários (dia local) com critério de completude."""
    min_horas = min_horas or C.MIN_HORAS_DIA
    g = df.groupby("data_local")[coluna]
    out = pd.DataFrame({"max": g.max(), "min": g.min(), "media": g.mean(), "n": g.count()})
    out.loc[out["n"] < min_horas, ["max", "min", "media"]] = np.nan
    out.index = pd.DatetimeIndex(out.index)
    return out


def categoria_utci(valores) -> pd.Series:
    """Classe de estresse térmico do UTCI."""
    bordas = [c[0] for c in C.UTCI_CATEGORIAS] + [C.UTCI_CATEGORIAS[-1][1]]
    nomes = [c[2] for c in C.UTCI_CATEGORIAS]
    return pd.cut(pd.Series(valores), bins=bordas, labels=nomes, right=False)
