"""
Engenharia de variáveis para a previsão do UTCI.

Regra de ouro: na hora de origem t só entram valores observados até t.
Exceções legítimas são grandezas astronômicas da hora-alvo (posição do Sol,
radiação de céu claro, hora e dia do ano), que são conhecidas de antemão.
A climatologia da hora-alvo é calculada só com os anos de treino de cada dobra.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Famílias para agrupar a importância (SHAP) no artigo
FAMILIAS = {
    "Histórico do UTCI": ("utci", "anom_atual"),
    "Temperatura": ("t", "t_", "dep_orvalho"),
    "Umidade": ("td", "ur"),
    "Vento": ("vvel", "vraj"),
    "Radiação e nebulosidade": ("rad", "kt"),
    "Pressão": ("p_"),
    "Precipitação": ("prec",),
    "Calendário e Sol (hora-alvo)": ("hora_", "doy_", "elev_sol_alvo", "ghi_claro_alvo"),
    "Climatologia (hora-alvo)": ("clim_alvo",),
}


def familia_da_variavel(nome: str) -> str:
    ordem = ["Climatologia (hora-alvo)", "Calendário e Sol (hora-alvo)", "Histórico do UTCI",
             "Radiação e nebulosidade", "Precipitação", "Pressão", "Vento", "Umidade",
             "Temperatura"]
    for fam in ordem:
        prefixos = FAMILIAS[fam]
        prefixos = (prefixos,) if isinstance(prefixos, str) else prefixos
        if any(nome == p or nome.startswith(p) for p in prefixos):
            return fam
    return "Outras"


def variaveis_origem(df: pd.DataFrame, alvo: str = "utci") -> pd.DataFrame:
    """Variáveis conhecidas na hora de origem (independem do horizonte)."""
    X = pd.DataFrame(index=df.index)
    for c in ["t", "td", "ur", "vvel", "vraj", "p_est", "rad_w", "prec"]:
        X[c] = df[c]
    X[alvo] = df[alvo]
    X["dep_orvalho"] = df["t"] - df["td"]

    for L in [1, 2, 3, 6, 12, 24, 48]:
        X[f"{alvo}_lag{L}"] = df[alvo].shift(L)
    for L in [1, 3, 24]:
        X[f"t_lag{L}"] = df["t"].shift(L)
    X["ur_lag24"] = df["ur"].shift(24)
    X["vvel_lag24"] = df["vvel"].shift(24)

    X[f"{alvo}_tend3"] = df[alvo] - df[alvo].shift(3)
    X[f"{alvo}_tend24"] = df[alvo] - df[alvo].shift(24)
    X["t_tend3"] = df["t"] - df["t"].shift(3)
    X["p_tend3"] = df["p_est"] - df["p_est"].shift(3)
    X["p_tend24"] = df["p_est"] - df["p_est"].shift(24)

    r24 = df[alvo].rolling(24, min_periods=18)
    X[f"{alvo}_media24"] = r24.mean()
    X[f"{alvo}_max24"] = r24.max()
    X[f"{alvo}_min24"] = r24.min()
    X["t_max24"] = df["t"].rolling(24, min_periods=18).max()
    X["t_min24"] = df["t"].rolling(24, min_periods=18).min()
    X["vvel_media6"] = df["vvel"].rolling(6, min_periods=4).mean()
    X["rad_soma24"] = df["rad_w"].rolling(24, min_periods=18).sum()
    X["prec_soma24"] = df["prec"].rolling(24, min_periods=18).sum()
    X["prec_soma72"] = df["prec"].rolling(72, min_periods=54).sum()

    # Índice de claridade: só de dia; à noite repete o último valor diurno (passado)
    kt = (df["rad_w"] / df["ghi_ceu_claro"]).where(df["elev_sol"] > 10)
    X["kt_atual"] = kt.clip(0, 1.2)
    X["kt_ultimo"] = X["kt_atual"].ffill(limit=18)
    return X


def variaveis_alvo(df: pd.DataFrame, h: int, alvo: str = "utci") -> pd.DataFrame:
    """Variáveis ligadas à hora-alvo t+h (astronômicas ou já observadas)."""
    X = pd.DataFrame(index=df.index)
    hora = df["hora_local"].shift(-h)
    doy = df["doy"].shift(-h)
    X["hora_sin"] = np.sin(2 * np.pi * hora / 24)
    X["hora_cos"] = np.cos(2 * np.pi * hora / 24)
    X["doy_sin"] = np.sin(2 * np.pi * doy / 365.25)
    X["doy_cos"] = np.cos(2 * np.pi * doy / 365.25)
    X["elev_sol_alvo"] = df["elev_sol"].shift(-h)
    X["ghi_claro_alvo"] = df["ghi_ceu_claro"].shift(-h)
    if h <= 24:
        X[f"{alvo}_mesma_hora_ontem"] = df[alvo].shift(24 - h)
        X["t_mesma_hora_ontem"] = df["t"].shift(24 - h)
        X["rad_mesma_hora_ontem"] = df["rad_w"].shift(24 - h)
    return X


def climatologia_tabela(serie: pd.Series, doy, hora, janela_dias: int = 15) -> np.ndarray:
    """Média por (dia do ano, hora) suavizada com janela circular de ±janela_dias."""
    tab = (pd.DataFrame({"v": serie.to_numpy(), "doy": np.asarray(doy), "h": np.asarray(hora)})
           .dropna().groupby(["doy", "h"])["v"].mean()
           .unstack().reindex(index=range(1, 367), columns=range(24)))
    arr = tab.to_numpy()
    estendido = np.vstack([arr[-janela_dias:], arr, arr[:janela_dias]])
    suav = (pd.DataFrame(estendido).rolling(2 * janela_dias + 1, center=True, min_periods=5)
            .mean().to_numpy()[janela_dias:-janela_dias])
    return suav  # forma (366, 24), linha 0 = doy 1


def consultar_clim(tab: np.ndarray, doy, hora) -> np.ndarray:
    doy = np.asarray(doy, float)
    hora = np.asarray(hora, float)
    ok = np.isfinite(doy) & np.isfinite(hora)
    out = np.full(doy.shape, np.nan)
    out[ok] = tab[doy[ok].astype(int) - 1, hora[ok].astype(int)]
    return out


def montar_conjunto(df: pd.DataFrame, h: int, alvo: str = "utci", X_origem=None):
    """
    Devolve (X, info) para o horizonte h.
    info traz y (valor em t+h), ano/mês/hora/doy da hora-alvo.
    """
    X_origem = variaveis_origem(df, alvo) if X_origem is None else X_origem
    X = pd.concat([X_origem, variaveis_alvo(df, h, alvo)], axis=1)
    info = pd.DataFrame({
        "y": df[alvo].shift(-h),
        "ano_alvo": df["ano"].shift(-h),
        "mes_alvo": df["mes"].shift(-h),
        "hora_alvo": df["hora_local"].shift(-h),
        "doy_alvo": df["doy"].shift(-h),
        "estacao_alvo": df["estacao"].shift(-h),
        "doy_origem": df["doy"],
        "hora_origem": df["hora_local"],
    }, index=df.index)
    return X, info


def adicionar_climatologia(X: pd.DataFrame, info: pd.DataFrame, serie_alvo: pd.Series,
                           mascara_treino: np.ndarray, alvo: str = "utci") -> pd.DataFrame:
    """Climatologia da hora-alvo e anomalia atual, calculadas só com o treino."""
    s_treino = serie_alvo.where(np.asarray(mascara_treino, bool))
    tab = climatologia_tabela(s_treino, info["doy_origem"], info["hora_origem"])
    X = X.copy()
    X["clim_alvo"] = consultar_clim(tab, info["doy_alvo"], info["hora_alvo"])
    X["anom_atual"] = X[alvo] - consultar_clim(tab, info["doy_origem"], info["hora_origem"])
    return X
