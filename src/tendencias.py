"""
Climatologia do estresse térmico, indicadores anuais, ondas de calor/frio e tendências.
"""
from __future__ import annotations

import calendar

import numpy as np
import pandas as pd

import config as C
from src import dados


# ---------------------------------------------------------------------------
# Frequências horárias
# ---------------------------------------------------------------------------
def frequencia_mes_hora(df, col="utci", limiar=32.0, acima=True) -> pd.DataFrame:
    """% de horas acima (ou abaixo) do limiar por mês x hora local."""
    v = df[col]
    ev = ((v > limiar) if acima else (v < limiar)).astype(float)
    ev = ev.where(v.notna())
    return (ev.groupby([df["mes"], df["hora_local"]]).mean() * 100).unstack().astype(float)


def distribuicao_categorias(df, col="utci", por="mes") -> pd.DataFrame:
    """% de horas em cada categoria de estresse por mês (ou outra chave)."""
    v = df[col].dropna()
    cat = dados.categoria_utci(v.to_numpy())
    cat.index = v.index
    tab = pd.crosstab(df.loc[v.index, por], cat, normalize="index") * 100
    ordem = [c[2] for c in C.UTCI_CATEGORIAS if c[2] in tab.columns]
    return tab[ordem]


# ---------------------------------------------------------------------------
# Indicadores anuais com normalização mensal pela completude
# ---------------------------------------------------------------------------
def _horas_mes(ano, mes):
    return calendar.monthrange(int(ano), int(mes))[1] * 24


def horas_excedencia_anual(df, col, limiar, acima=True, inclusivo=False) -> pd.DataFrame:
    """
    Horas por ano com col acima/abaixo do limiar, corrigidas pelas lacunas:
    em cada mês, (horas com evento / horas válidas) x horas do mês.
    Meses com completude < MIN_FRACAO_MES recebem a fração média daquele
    mês nos demais anos; o número de meses preenchidos fica registrado.
    """
    v = df[col]
    if inclusivo:
        ev = ((v >= limiar) if acima else (v <= limiar)).astype(float).where(v.notna())
    else:
        ev = ((v > limiar) if acima else (v < limiar)).astype(float).where(v.notna())
    g = pd.DataFrame({"ev": ev, "ok": v.notna(), "ano": df["ano"], "mes": df["mes"]})
    m = g.groupby(["ano", "mes"]).agg(n_ev=("ev", "sum"), n_ok=("ok", "sum")).reset_index()
    m["h_mes"] = [_horas_mes(a, b) for a, b in zip(m["ano"], m["mes"])]
    m["frac_ok"] = m["n_ok"] / m["h_mes"]
    m["frac_ev"] = np.where(m["n_ok"] > 0, m["n_ev"] / m["n_ok"].replace(0, np.nan), np.nan)
    valido = m["frac_ok"] >= C.MIN_FRACAO_MES
    clim_mes = m[valido].groupby("mes")["frac_ev"].mean()
    m["preenchido"] = ~valido
    m.loc[~valido, "frac_ev"] = m.loc[~valido, "mes"].map(clim_mes)
    m["horas_est"] = m["frac_ev"] * m["h_mes"]
    a = m.groupby("ano").agg(horas=("horas_est", "sum"), meses_preenchidos=("preenchido", "sum"),
                             completude=("n_ok", "sum"), horas_ano=("h_mes", "sum"))
    a["completude"] = a["completude"] / a["horas_ano"]
    return a.drop(columns="horas_ano")


def dias_excedencia_anual(diario_max, limiar, acima=True) -> pd.Series:
    """Dias por ano com máximo diário acima do limiar, corrigidos pelos dias válidos."""
    v = diario_max.dropna()
    ev = (v > limiar) if acima else (v < limiar)
    ano = v.index.year
    n_ev = ev.groupby(ano).sum()
    n_ok = v.groupby(ano).size()
    dias_ano = pd.Series({a: 366 if calendar.isleap(a) else 365 for a in n_ok.index})
    return n_ev / n_ok * dias_ano


def limiar_por_dia_do_ano(serie_diaria: pd.Series, percentil: float, janela: int) -> pd.Series:
    """Percentil por dia do ano usando todos os anos e janela de ±janela dias."""
    s = serie_diaria.dropna()
    doy = s.index.dayofyear.to_numpy()
    vals = s.to_numpy()
    lim = {}
    for d in range(1, 367):
        dist = np.abs(doy - d)
        dist = np.minimum(dist, 366 - dist)
        lim[d] = np.percentile(vals[dist <= janela], percentil)
    return pd.Series(lim)


def eventos_persistentes(serie_diaria, limiar_doy, acima=True, duracao_min=3) -> pd.DataFrame:
    """Sequências de dias consecutivos além do limiar diário (ondas de calor/frio)."""
    s = serie_diaria
    lim = s.index.dayofyear.map(limiar_doy).to_numpy()
    ex = (s.to_numpy() > lim) if acima else (s.to_numpy() < lim)
    ex = np.where(np.isfinite(s.to_numpy()), ex, False)
    excesso = (s.to_numpy() - lim) if acima else (lim - s.to_numpy())
    eventos = []
    i, n = 0, len(s)
    while i < n:
        if ex[i]:
            j = i
            while j + 1 < n and ex[j + 1]:
                j += 1
            dur = j - i + 1
            if dur >= duracao_min:
                eventos.append({"inicio": s.index[i], "fim": s.index[j], "duracao": dur,
                                "intensidade_media": float(np.nanmean(excesso[i:j + 1])),
                                "pico": float(np.nanmax(s.to_numpy()[i:j + 1])
                                              if acima else np.nanmin(s.to_numpy()[i:j + 1]))})
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(eventos)


def resumo_eventos_anual(eventos: pd.DataFrame, anos) -> pd.DataFrame:
    out = pd.DataFrame(index=pd.Index(anos, name="ano"))
    if eventos.empty:
        return out.assign(n_eventos=0, dias_em_evento=0, duracao_max=0, intensidade_media=np.nan)
    e = eventos.assign(ano=eventos["inicio"].dt.year)
    g = e.groupby("ano")
    out["n_eventos"] = g.size()
    out["dias_em_evento"] = g["duracao"].sum()
    out["duracao_max"] = g["duracao"].max()
    out["intensidade_media"] = g["intensidade_media"].mean()
    return out.fillna({"n_eventos": 0, "dias_em_evento": 0, "duracao_max": 0})


def indicadores_anuais(df) -> tuple[pd.DataFrame, dict]:
    """Tabela ano a ano com os indicadores do artigo e os eventos detectados."""
    anos = range(C.ANO_INICIAL, C.ANO_FINAL + 1)
    ind = pd.DataFrame(index=pd.Index(anos, name="ano"))

    for nome, lim in C.LIMIARES_CALOR.items():
        a = horas_excedencia_anual(df, "utci", lim, acima=True)
        ind[f"horas_{nome}"] = a["horas"]
        ind["meses_preenchidos"] = a["meses_preenchidos"]
        ind["completude_utci"] = a["completude"]
    for nome, lim in C.LIMIARES_FRIO.items():
        ind[f"horas_{nome}"] = horas_excedencia_anual(df, "utci", lim, acima=False)["horas"]
    for nome, lim in C.LIMIARES_IBUTG.items():
        ind[f"horas_{nome}"] = horas_excedencia_anual(df, "ibutg", lim, acima=True)["horas"]

    d_utci = dados.diario(df, "utci")
    d_ibutg = dados.diario(df, "ibutg")
    d_t = dados.diario(df, "t")
    for nome, lim in C.LIMIARES_CALOR.items():
        ind[f"dias_max_{nome}"] = dias_excedencia_anual(d_utci["max"], lim, acima=True)
    ind["dias_min_frio_moderado"] = dias_excedencia_anual(d_utci["min"], C.LIMIARES_FRIO["frio_moderado"], acima=False)

    ano_d = d_utci.index.year
    ind["utci_medio"] = d_utci["media"].groupby(ano_d).mean()
    ind["utci_max_diario_medio"] = d_utci["max"].groupby(ano_d).mean()
    ind["utci_min_diario_medio"] = d_utci["min"].groupby(ano_d).mean()
    ind["utci_p95_horario"] = df.groupby("ano")["utci"].quantile(0.95)
    ind["utci_p99_horario"] = df.groupby("ano")["utci"].quantile(0.99)
    ind["utci_max_absoluto"] = df.groupby("ano")["utci"].max()
    ind["ibutg_max_diario_medio"] = d_ibutg["max"].groupby(d_ibutg.index.year).mean()
    ind["t_max_diaria_media"] = d_t["max"].groupby(d_t.index.year).mean()
    ind["t_min_diaria_media"] = d_t["min"].groupby(d_t.index.year).mean()

    lim_calor = limiar_por_dia_do_ano(d_utci["max"], C.PERCENTIL_ONDA_CALOR, C.JANELA_DIAS_PERCENTIL)
    lim_frio = limiar_por_dia_do_ano(d_utci["min"], C.PERCENTIL_ONDA_FRIO, C.JANELA_DIAS_PERCENTIL)
    ev_calor = eventos_persistentes(d_utci["max"], lim_calor, True, C.DURACAO_MIN_ONDA)
    ev_frio = eventos_persistentes(d_utci["min"], lim_frio, False, C.DURACAO_MIN_ONDA)
    rc = resumo_eventos_anual(ev_calor, anos).add_prefix("onda_calor_")
    rf = resumo_eventos_anual(ev_frio, anos).add_prefix("onda_frio_")
    ind = ind.join(rc).join(rf)
    extras = {"eventos_calor": ev_calor, "eventos_frio": ev_frio,
              "limiar_calor_doy": lim_calor, "limiar_frio_doy": lim_frio, "diario_utci": d_utci}
    return ind, extras


# ---------------------------------------------------------------------------
# Tendências: Mann-Kendall (original e Hamed-Rao) e declive de Sen
# ---------------------------------------------------------------------------
def tendencia(serie: pd.Series) -> dict:
    import pymannkendall as mk
    s = serie.dropna()
    if len(s) < 10 or s.nunique() < 3:
        return {"n_anos": len(s)}
    o = mk.original_test(s.to_numpy())
    try:
        hr = mk.hamed_rao_modification_test(s.to_numpy())
        p_hr = hr.p
    except Exception:  # séries curtas ou constantes
        p_hr = np.nan
    # declive de Sen com o eixo em anos reais
    anos = s.index.to_numpy(float)
    v = s.to_numpy(float)
    i, j = np.triu_indices(len(v), 1)
    sen = np.median((v[j] - v[i]) / (anos[j] - anos[i]))
    return {"n_anos": len(s), "media": v.mean(), "tau": o.Tau, "p_mk": o.p, "p_hamed_rao": p_hr,
            "sen_por_ano": sen, "sen_por_decada": sen * 10,
            "variacao_relativa_decada_%": 100 * sen * 10 / v.mean() if v.mean() else np.nan,
            "tendencia": o.trend}


def tabela_tendencias(ind: pd.DataFrame, colunas=None) -> pd.DataFrame:
    colunas = colunas or [c for c in ind.columns if c not in ("meses_preenchidos", "completude_utci")]
    linhas = [{"indicador": c, **tendencia(ind[c])} for c in colunas]
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------------------
# O que move a tendência do UTCI? Entradas, ponto de mudança e contrafactuais
# ---------------------------------------------------------------------------
def medias_anuais_entradas(df) -> pd.DataFrame:
    """Médias anuais das variáveis de entrada do UTCI (dia e noite separados)."""
    dia = df["elev_sol"] > 20
    a = pd.DataFrame({
        "t_media": df.groupby("ano")["t"].mean(),
        "ur_media": df.groupby("ano")["ur"].mean(),
        "vvel_media": df.groupby("ano")["vvel"].mean(),
        "vvel_media_dia": df[dia].groupby("ano")["vvel"].mean(),
        "vraj_media": df.groupby("ano")["vraj"].mean(),
        "fracao_calmaria_<0,5": df.groupby("ano")["vvel"].apply(lambda s: (s.dropna() < 0.5).mean()),
        "rad_w_media_dia": df[dia].groupby("ano")["rad_w"].mean(),
        "td_media": df.groupby("ano")["td"].mean(),
    })
    if "tmrt_rec" in df:
        a["tmrt_media_dia"] = df[dia].groupby("ano")["tmrt_rec"].mean()
    return a


def pettitt(serie: pd.Series) -> dict:
    """Teste de Pettitt (1979) para um ponto de mudança na mediana."""
    s = serie.dropna()
    x = s.to_numpy(float)
    n = len(x)
    if n < 8:
        return {"n": n}
    sinal = np.sign(x[:, None] - x[None, :])
    U = np.array([sinal[: k + 1, k + 1:].sum() for k in range(n - 1)])
    k = int(np.argmax(np.abs(U)))
    K = np.abs(U[k])
    p = min(1.0, 2 * np.exp(-6 * K ** 2 / (n ** 3 + n ** 2)))
    return {"n": n, "K": float(K), "p_valor": p, "ultimo_antes_mudanca": s.index[k],
            "media_antes": x[: k + 1].mean(), "media_depois": x[k + 1:].mean()}
