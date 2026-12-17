"""
Modelos, validação temporal e métricas da previsão do UTCI.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

import config as C
from src import variaveis as V

BASELINES = ["persistencia", "persistencia_diaria", "climatologia"]


# ---------------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------------
def criar_modelo(nome: str):
    if nome == "elasticnet":
        from sklearn.impute import SimpleImputer
        from sklearn.linear_model import ElasticNetCV
        from sklearn.model_selection import TimeSeriesSplit
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        return make_pipeline(
            SimpleImputer(strategy="median"), StandardScaler(),
            ElasticNetCV(l1_ratio=[0.5, 0.95], alphas=np.logspace(-3, 0, 12),
                         cv=TimeSeriesSplit(3), max_iter=3000, tol=1e-3,
                         selection="random", random_state=C.SEMENTE, n_jobs=C.N_JOBS))
    if nome == "lightgbm":
        from lightgbm import LGBMRegressor
        return LGBMRegressor(**C.PARAMS_LIGHTGBM, random_state=C.SEMENTE, n_jobs=C.N_JOBS)
    if nome == "xgboost":
        from xgboost import XGBRegressor
        return XGBRegressor(**C.PARAMS_XGBOOST, random_state=C.SEMENTE, n_jobs=C.N_JOBS)
    if nome == "catboost":
        from catboost import CatBoostRegressor
        return CatBoostRegressor(**C.PARAMS_CATBOOST, random_seed=C.SEMENTE,
                                 thread_count=C.N_JOBS)
    raise ValueError(f"Modelo desconhecido: {nome}")


# ---------------------------------------------------------------------------
# Uma dobra: treina com hora-alvo até ano_limite e avalia nos anos pedidos
# ---------------------------------------------------------------------------
def rodar_dobra(df, X_base, info, h, ano_limite_treino, anos_avaliacao, modelos,
                alvo="utci", guardar_modelos=False, log=print):
    y = info["y"]
    ano_alvo = info["ano_alvo"]
    ok = y.notna() & X_base[alvo].notna()
    m_treino = (ok & (ano_alvo >= C.ANO_INICIAL) & (ano_alvo <= ano_limite_treino)).to_numpy()
    m_aval = (ok & ano_alvo.isin(anos_avaliacao)).to_numpy()

    X = V.adicionar_climatologia(X_base, info, df[alvo], m_treino, alvo)
    Xtr, ytr = X[m_treino], y[m_treino]
    Xav = X[m_aval]

    saida = info.loc[m_aval, ["y", "ano_alvo", "mes_alvo", "hora_alvo", "estacao_alvo"]].copy()
    saida["h"] = h
    saida["persistencia"] = Xav[alvo].to_numpy()
    if f"{alvo}_mesma_hora_ontem" in Xav:
        saida["persistencia_diaria"] = Xav[f"{alvo}_mesma_hora_ontem"].to_numpy()
    saida["climatologia"] = Xav["clim_alvo"].to_numpy()

    treinados = {}
    for nome in modelos:
        t0 = time.time()
        mod = criar_modelo(nome)
        mod.fit(Xtr, ytr)
        saida[nome] = mod.predict(Xav)
        log(f"    h={h:>2} treino<={ano_limite_treino} {nome:<11} "
            f"n_treino={len(ytr):,} n_aval={len(Xav):,} ({time.time() - t0:.0f}s)")
        if guardar_modelos:
            treinados[nome] = mod
    return saida, treinados, X


# ---------------------------------------------------------------------------
# Métricas
# ---------------------------------------------------------------------------
def metricas_continuas(y, p) -> dict:
    y, p = np.asarray(y, float), np.asarray(p, float)
    ok = np.isfinite(y) & np.isfinite(p)
    y, p = y[ok], p[ok]
    if len(y) == 0:
        return {"n": 0, "mae": np.nan, "rmse": np.nan, "vies": np.nan, "r2": np.nan}
    e = p - y
    sst = ((y - y.mean()) ** 2).sum()
    return {"n": len(y), "mae": np.abs(e).mean(), "rmse": np.sqrt((e ** 2).mean()),
            "vies": e.mean(), "r2": 1 - (e ** 2).sum() / sst if sst > 0 else np.nan}


def tabela_metricas(pred: pd.DataFrame, colunas, agrupar_por=("h",)) -> pd.DataFrame:
    linhas = []
    for chave, g in pred.groupby(list(agrupar_por), observed=True):
        chave = chave if isinstance(chave, tuple) else (chave,)
        mse_pers = metricas_continuas(g["y"], g["persistencia"])["rmse"] ** 2
        mse_clim = metricas_continuas(g["y"], g["climatologia"])["rmse"] ** 2
        # melhor referência simples daquele horizonte (a mais exigente)
        mse_ref = min(metricas_continuas(g["y"], g[b])["rmse"] ** 2 for b in BASELINES if b in g)
        for c in colunas:
            if c not in g:
                continue
            m = metricas_continuas(g["y"], g[c])
            m["skill_vs_persistencia"] = 1 - m["rmse"] ** 2 / mse_pers
            m["skill_vs_climatologia"] = 1 - m["rmse"] ** 2 / mse_clim
            m["skill_vs_melhor_referencia"] = 1 - m["rmse"] ** 2 / mse_ref
            linhas.append({**dict(zip(agrupar_por, chave)), "modelo": c, **m})
    return pd.DataFrame(linhas)


def contingencia(obs: np.ndarray, prev: np.ndarray) -> dict:
    obs, prev = np.asarray(obs, bool), np.asarray(prev, bool)
    a = int((obs & prev).sum())
    b = int((~obs & prev).sum())
    c = int((obs & ~prev).sum())
    d = int((~obs & ~prev).sum())
    pod = a / (a + c) if a + c else np.nan
    far = b / (a + b) if a + b else np.nan
    csi = a / (a + b + c) if a + b + c else np.nan
    den = (a + c) * (c + d) + (a + b) * (b + d)
    hss = 2 * (a * d - b * c) / den if den else np.nan
    vies_freq = (a + b) / (a + c) if a + c else np.nan
    return {"acertos": a, "falsos_alarmes": b, "perdas": c, "neg_corretos": d,
            "n_eventos": a + c, "POD": pod, "FAR": far, "SR": 1 - far if far == far else np.nan,
            "CSI": csi, "HSS": hss, "vies_freq": vies_freq}


def tabela_eventos(pred: pd.DataFrame, colunas, limiares_calor: dict, limiares_frio: dict):
    linhas = []
    for h, g in pred.groupby("h"):
        for nome_lim, lim in limiares_calor.items():
            for c in colunas:
                if c in g:
                    ok = g[c].notna()
                    linhas.append({"h": h, "evento": nome_lim, "limiar": lim, "modelo": c,
                                   **contingencia(g.loc[ok, "y"] > lim, g.loc[ok, c] > lim)})
        for nome_lim, lim in limiares_frio.items():
            for c in colunas:
                if c in g:
                    ok = g[c].notna()
                    linhas.append({"h": h, "evento": nome_lim, "limiar": lim, "modelo": c,
                                   **contingencia(g.loc[ok, "y"] < lim, g.loc[ok, c] < lim)})
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------------------
# Incerteza: resíduos empíricos por hora-alvo (calibrados em um ano separado)
# ---------------------------------------------------------------------------
def residuos_por_hora(pred_calib: pd.DataFrame, modelo: str) -> dict:
    r = pred_calib["y"] - pred_calib[modelo]
    return {int(hh): np.sort(r[pred_calib["hora_alvo"] == hh].dropna().to_numpy())
            for hh in range(24)}


def intervalo(pred: pd.DataFrame, modelo: str, residuos: dict, quantis):
    lo = np.full(len(pred), np.nan)
    hi = np.full(len(pred), np.nan)
    horas = pred["hora_alvo"].to_numpy()
    p = pred[modelo].to_numpy()
    for hh, r in residuos.items():
        m = horas == hh
        if m.any() and len(r):
            lo[m] = p[m] + np.quantile(r, quantis[0])
            hi[m] = p[m] + np.quantile(r, quantis[1])
    return lo, hi


def prob_excedencia(pred: pd.DataFrame, modelo: str, residuos: dict, limiar: float,
                    acima=True) -> np.ndarray:
    """P(Y > limiar) = fração dos resíduos r com previsão + r > limiar."""
    prob = np.full(len(pred), np.nan)
    horas = pred["hora_alvo"].to_numpy()
    p = pred[modelo].to_numpy()
    for hh, r in residuos.items():
        m = horas == hh
        if m.any() and len(r):
            k = np.searchsorted(r, limiar - p[m], side="right")
            frac_acima = 1 - k / len(r)
            prob[m] = frac_acima if acima else 1 - frac_acima
    return prob


def prob_climatologica(info_treino: pd.DataFrame, limiar, acima=True) -> pd.Series:
    ev = info_treino["y"] > limiar if acima else info_treino["y"] < limiar
    return ev.groupby([info_treino["mes_alvo"], info_treino["hora_alvo"]]).mean()


def brier(obs, prob):
    obs, prob = np.asarray(obs, float), np.asarray(prob, float)
    ok = np.isfinite(obs) & np.isfinite(prob)
    return float(np.mean((prob[ok] - obs[ok]) ** 2))


def curva_confiabilidade(obs, prob, n_bins=10) -> pd.DataFrame:
    obs, prob = np.asarray(obs, float), np.asarray(prob, float)
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(prob, bins) - 1, 0, n_bins - 1)
    return (pd.DataFrame({"bin": idx, "p": prob, "o": obs}).groupby("bin")
            .agg(prob_media=("p", "mean"), freq_obs=("o", "mean"), n=("o", "size")).reset_index())


# ---------------------------------------------------------------------------
# Teste de Diebold-Mariano (erro quadrático, variância HAC de Newey-West)
# ---------------------------------------------------------------------------
def diebold_mariano(y, p1, p2, h: int) -> dict:
    from scipy import stats
    y, p1, p2 = (np.asarray(x, float) for x in (y, p1, p2))
    ok = np.isfinite(y) & np.isfinite(p1) & np.isfinite(p2)
    d = (p1[ok] - y[ok]) ** 2 - (p2[ok] - y[ok]) ** 2
    n = len(d)
    dm = d - d.mean()
    # Erros horários têm memória longa (ciclo diário); usa pelo menos 48 defasagens
    lags = max(h - 1, 48)
    var = (dm @ dm) / n
    for k in range(1, lags + 1):
        w = 1 - k / (lags + 1)
        var += 2 * w * (dm[k:] @ dm[:-k]) / n
    stat = d.mean() / np.sqrt(var / n)
    # correção de Harvey, Leybourne e Newbold (1997)
    corr = np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    stat_hln = stat * corr
    p = 2 * (1 - stats.t.cdf(abs(stat_hln), df=n - 1))
    return {"n": n, "dm": stat_hln, "p_valor": p, "dif_mse": d.mean()}


def tabela_eventos_limiares(pred: pd.DataFrame, colunas, limiares) -> pd.DataFrame:
    """Contingência para UTCI >= limiar (convenção do protocolo de calor)."""
    linhas = []
    for h, g in pred.groupby("h"):
        for lim in limiares:
            for c in colunas:
                if c in g:
                    ok = g[c].notna() & g["y"].notna()
                    linhas.append({"h": h, "limiar": lim, "modelo": c,
                                   **contingencia(g.loc[ok, "y"] >= lim, g.loc[ok, c] >= lim)})
    return pd.DataFrame(linhas)


def contingencia_multiclasse(obs, prev, classes=(1, 2, 3, 4, 5)) -> pd.DataFrame:
    """Tabela de contingência k x k (linhas = observado, colunas = previsto)."""
    obs = pd.Categorical(np.asarray(obs), categories=list(classes))
    prev = pd.Categorical(np.asarray(prev), categories=list(classes))
    return pd.crosstab(obs, prev, dropna=False).reindex(index=list(classes), columns=list(classes), fill_value=0)


def escores_multiclasse(tab: pd.DataFrame) -> dict:
    """Acerto exato, acerto com até 1 nível de diferença e Heidke multiclasse."""
    m = tab.to_numpy(float)
    n = m.sum()
    acerto = np.trace(m) / n
    k = m.shape[0]
    dentro1 = sum(m[i, j] for i in range(k) for j in range(k) if abs(i - j) <= 1) / n
    esperado = (m.sum(axis=1) * m.sum(axis=0)).sum() / n ** 2
    hss = (acerto - esperado) / (1 - esperado) if esperado < 1 else np.nan
    return {"n_dias": int(n), "acerto_exato": acerto, "acerto_ate_1_nivel": dentro1, "HSS_multiclasse": hss}
