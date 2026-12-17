"""
Estilo e funções de figura (matplotlib), prontas para publicação.

Cores: paleta categórica validada para daltonismo, usada sempre na mesma ordem;
rampas de um só tom para magnitude; azul e vermelho com meio cinza para
grandezas com sinal (frio x calor).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

CORES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
CINZA = "#8a8984"
TINTA = "#0b0b0b"
TINTA_2 = "#52514e"

# Cor fixa por série: a cor segue o modelo, não a posição no gráfico
COR_MODELO = {
    "lightgbm": CORES[0], "xgboost": CORES[1], "elasticnet": CORES[2], "catboost": CORES[6],
    "persistencia": CINZA, "persistencia_diaria": "#b5b4ae", "climatologia": "#3d3c39",
}
ROTULO_MODELO = {
    "lightgbm": "LightGBM", "xgboost": "XGBoost", "elasticnet": "ElasticNet",
    "catboost": "CatBoost", "persistencia": "Persistência",
    "persistencia_diaria": "Persistência diária", "climatologia": "Climatologia",
}
COR_METODO = {
    "linear": CORES[0], "pchip": CORES[1], "climatologia": "#3d3c39",
    "clim_anom_linear": CORES[2], "clim_anom_amortecida": CORES[6], "lightgbm_contexto": CORES[7],
}
ROTULO_METODO = {
    "linear": "Linear", "pchip": "PCHIP", "climatologia": "Climatologia",
    "clim_anom_linear": "Clim. + anomalia linear", "clim_anom_amortecida": "Clim. + anomalia amortecida",
    "lightgbm_contexto": "LightGBM (contexto)",
}
# Categorias UTCI: azul (frio) -> cinza (sem estresse) -> vermelho (calor)
COR_CATEGORIA = {
    "Frio extremo": "#0d366b", "Frio muito forte": "#104281", "Frio forte": "#184f95",
    "Frio moderado": "#256abf", "Frio leve": "#86b6ef", "Sem estresse": "#d9d8d4",
    "Calor moderado": "#f2b8a0", "Calor forte": "#e9714f", "Calor muito forte": "#c23b2c",
    "Calor extremo": "#7a1712",
}


def estilo():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 300, "font.size": 9, "axes.titlesize": 10,
        "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": TINTA_2,
        "axes.labelcolor": TINTA, "xtick.color": TINTA_2, "ytick.color": TINTA_2,
        "axes.grid": True, "grid.color": "#e6e5e1", "grid.linewidth": 0.6,
        "lines.linewidth": 1.6, "legend.frameon": False, "font.family": "DejaVu Sans",
    })


def salvar(fig, pasta: Path, nome: str):
    """Salva PNG (300 dpi) e PDF. Com IDIOMA_FIGURAS = "en" os textos saem em inglês."""
    import config as C
    if getattr(C, "IDIOMA_FIGURAS", "pt") == "en":
        traduzir_figura(fig)
    pasta.mkdir(parents=True, exist_ok=True)
    fig.savefig(pasta / f"{nome}.png", bbox_inches="tight")
    fig.savefig(pasta / f"{nome}.pdf", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Tradução das figuras para inglês (as duas revistas publicam em inglês)
# ---------------------------------------------------------------------------
EXATO = {"Fev": "Feb", "Abr": "Apr", "Mai": "May", "Ago": "Aug", "Set": "Sep", "Out": "Oct",
         "Dez": "Dec", "Observado": "Observed", "Modelo": "Model", "Horizonte": "Lead time",
         "Climatologia": "Climatology", "Persistência": "Persistence", "Temperatura": "Temperature",
         "Umidade": "Humidity", "Vento": "Wind", "Pressão": "Pressure", "Precipitação": "Precipitation",
         "Outras": "Other"}
TRECHOS = {
    "Horas com estresse por calor forte": "Hours with strong heat stress",
    "Horas com estresse por frio": "Hours with cold stress",
    "% das horas": "% of hours", "Hora local": "Local time",
    "Distribuição mensal das categorias do UTCI": "Monthly distribution of UTCI stress categories",
    "Categoria UTCI": "UTCI category",
    "Frio extremo": "Extreme cold stress", "Frio muito forte": "Very strong cold stress",
    "Frio forte": "Strong cold stress", "Frio moderado": "Moderate cold stress",
    "Frio leve": "Slight cold stress", "Sem estresse": "No thermal stress",
    "Calor moderado": "Moderate heat stress", "Calor muito forte": "Very strong heat stress",
    "Calor forte": "Strong heat stress", "Calor extremo": "Extreme heat stress",
    "Dias em onda de calor (UTCI máx. > P90, ≥ 3 dias)": "Heatwave days (daily max UTCI > P90, ≥ 3 days)",
    "Dias em onda de frio (UTCI mín. < P10, ≥ 3 dias)": "Cold-spell days (daily min UTCI < P10, ≥ 3 days)",
    "Dias com UTCI máx.": "Days with daily max UTCI", "Horas com": "Hours with",
    "/década": "/decade",
    "Temperatura do ar média (°C)": "Mean air temperature (°C)",
    "Umidade relativa média (%)": "Mean relative humidity (%)",
    "Vento médio diurno a 10 m (m/s)": "Mean daytime wind speed at 10 m (m/s)",
    "Radiação global diurna (W/m²)": "Mean daytime global radiation (W/m²)",
    ": observado e contrafactuais": ": observed and counterfactuals",
    "Horas por ano": "Hours per year", "Observado (UTCI recalculado)": "Observed (recalculated UTCI)",
    "Vento e UR fixos": "Fixed wind and RH", "Vento fixo": "Fixed wind", "T fixa": "Fixed T",
    "Horizonte de previsão": "Forecast lead time", "Persistência diária": "Daily persistence",
    "Alertas de calor forte": "Strong heat stress warnings", "teste 2024–2025": "test 2024–2025",
    "Razão de sucesso": "Success ratio", "Probabilidade de detecção": "Probability of detection",
    "Horizonte ": "Lead time ", "Média de |SHAP|": "Mean |SHAP|",
    "Histórico do UTCI": "UTCI history", "Radiação e nebulosidade": "Radiation and cloudiness",
    "Calendário e Sol (hora-alvo)": "Calendar and sun (target time)",
    "Climatologia (hora-alvo)": "Climatology (target time)",
    "Episódio mais quente do teste (pico em": "Hottest episode of the test period (peak on",
    "Intervalo 90%": "90% interval",
    "Confiabilidade de": "Reliability of", "Probabilidade prevista": "Forecast probability",
    "Frequência observada": "Observed frequency",
    "UTCI: arquivo x recálculo": "UTCI: dataset vs recalculation",
    "UTCI do arquivo": "UTCI in dataset", "UTCI recalculado (°C)": "Recalculated UTCI (°C)",
    "Número de horas (log)": "Number of hours (log)",
    "Comprimento da lacuna": "Gap length", "Número de lacunas": "Number of gaps",
    "Lacunas reais do UTCI": "Real UTCI gaps", "Horas sem UTCI por ano e mês": "Hours without UTCI by year and month",
    "% de horas sem dado": "% of hours missing", "Temperatura (°C)": "Temperature (°C)",
    "Umidade relativa (%)": "Relative humidity (%)", "Vento (m/s)": "Wind speed (m/s)",
    "Radiação global (W/m²)": "Global radiation (W/m²)", "Pressão (hPa)": "Pressure (hPa)",
    "UTCI imputado direto": "UTCI imputed directly",
    "UTCI recalculado das entradas": "UTCI recalculated from imputed inputs",
    "(direto)": "(direct)", "(recalculado)": "(recalculated)",
    "conforme o preenchimento das lacunas": "by gap-filling method",
    "Casos completos (normalizado)": "Complete cases (normalized)",
    "Clim. + anomalia linear": "Clim. + linear anomaly",
    "Clim. + anomalia amortecida": "Clim. + damped anomaly", "LightGBM (contexto)": "LightGBM (context)",
}


def traduzir_texto(t: str) -> str:
    if t in EXATO:
        return EXATO[t]
    for pt in sorted(TRECHOS, key=len, reverse=True):
        if pt in t:
            t = t.replace(pt, TRECHOS[pt])
    return t


def traduzir_figura(fig):
    import matplotlib.text as mtext
    for ax in fig.axes:
        for eixo, get, setl in [("x", ax.get_xticklabels, ax.set_xticklabels),
                                ("y", ax.get_yticklabels, ax.set_yticklabels)]:
            rot = [r.get_text() for r in get()]
            novo = [traduzir_texto(r) for r in rot]
            if rot and novo != rot:
                setl(novo)
    for txt in fig.findobj(mtext.Text):
        t = txt.get_text()
        if t:
            novo = traduzir_texto(t)
            if novo != t:
                txt.set_text(novo)


# ---------------------------------------------------------------------------
# Artigo 1
# ---------------------------------------------------------------------------
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def mapa_mes_hora(tab: pd.DataFrame, titulo: str, rotulo_cor: str, cmap="Oranges"):
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    im = ax.imshow(tab.to_numpy(), aspect="auto", cmap=cmap, origin="upper",
                   vmin=0, vmax=np.nanmax(tab.to_numpy()))
    ax.set_yticks(range(12), MESES)
    ax.set_xticks(range(0, 24, 2), [f"{h:02d}" for h in range(0, 24, 2)])
    ax.set_xlabel("Hora local (UTC−3)")
    ax.set_title(titulo, loc="left")
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, pad=0.01)
    cb.set_label(rotulo_cor)
    cb.outline.set_visible(False)
    return fig


def barras_categorias(tab: pd.DataFrame, titulo: str):
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    base = np.zeros(len(tab))
    x = np.arange(len(tab))
    for cat in tab.columns:
        v = tab[cat].to_numpy()
        ax.bar(x, v, bottom=base, color=COR_CATEGORIA.get(cat, CINZA), width=0.8,
               edgecolor="white", linewidth=1.0, label=cat)
        base += v
    ax.set_xticks(x, [MESES[int(m) - 1] for m in tab.index])
    ax.set_ylabel("% das horas")
    ax.set_ylim(0, 100)
    ax.set_title(titulo, loc="left")
    ax.grid(axis="x", visible=False)
    ax.legend(ncol=1, bbox_to_anchor=(1.01, 1), loc="upper left", title="Categoria UTCI")
    return fig


def paineis_tendencia(ind: pd.DataFrame, tend: pd.DataFrame, colunas: dict, ncols=2):
    """Pequenos múltiplos: série anual + reta de Sen para cada indicador."""
    n = len(colunas)
    nrows = int(np.ceil(n / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(7.2, 2.4 * nrows), squeeze=False)
    for ax, (col, rotulo) in zip(axes.ravel(), colunas.items()):
        s = ind[col].dropna()
        ax.plot(s.index, s.to_numpy(), color=CORES[0], marker="o", markersize=3.5, linewidth=1.4)
        t = tend.set_index("indicador").loc[col] if col in set(tend["indicador"]) else None
        if t is not None and np.isfinite(t.get("sen_por_ano", np.nan)):
            anos = s.index.to_numpy(float)
            inter = np.median(s.to_numpy() - t["sen_por_ano"] * anos)
            ax.plot(anos, inter + t["sen_por_ano"] * anos, color=CORES[7], linewidth=1.4,
                    linestyle="--")
            p = t["p_hamed_rao"] if np.isfinite(t["p_hamed_rao"]) else t["p_mk"]
            txt_p = "p < 0.001" if p < 0.001 else f"p = {p:.3f}"
            casas = 1 if abs(t["sen_por_decada"]) >= 1 else 2
            ax.text(0.02, 0.96, f"Sen: {t['sen_por_decada']:+.{casas}f}/década  ({txt_p})",
                    transform=ax.transAxes, va="top", fontsize=8, color=TINTA_2,
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1))
        ax.set_title(rotulo, loc="left")
    for ax in axes.ravel()[n:]:
        ax.set_visible(False)
    fig.tight_layout()
    return fig


def desempenho_por_horizonte(met: pd.DataFrame, metrica="rmse", ordem_modelos=None):
    fig, ax = plt.subplots(figsize=(5.0, 3.4))
    hs = sorted(met["h"].unique())
    ordem_modelos = ordem_modelos or list(dict.fromkeys(met["modelo"]))
    for mod in ordem_modelos:
        g = met[met["modelo"] == mod].set_index("h").reindex(hs)
        estilo_linha = "--" if mod in ("persistencia", "persistencia_diaria", "climatologia") else "-"
        ax.plot(range(len(hs)), g[metrica].to_numpy(), marker="o", markersize=5,
                color=COR_MODELO.get(mod, CINZA), linestyle=estilo_linha,
                label=ROTULO_MODELO.get(mod, mod))
    ax.set_xticks(range(len(hs)), [f"{h} h" for h in hs])
    ax.set_xlabel("Horizonte de previsão")
    ax.set_ylabel({"rmse": "RMSE (°C)", "mae": "MAE (°C)"}.get(metrica, metrica))
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left")
    return fig


def diagrama_desempenho(ev: pd.DataFrame, titulo: str):
    """Diagrama de desempenho (Roebber, 2009): SR x POD, com CSI e viés."""
    fig, ax = plt.subplots(figsize=(5.0, 4.6))
    sr = np.linspace(0.01, 1, 200)
    pod = np.linspace(0.01, 1, 200)
    S, P = np.meshgrid(sr, pod)
    csi = 1 / (1 / S + 1 / P - 1)
    cs = ax.contour(S, P, csi, levels=np.arange(0.1, 1.0, 0.1), colors="#c9c8c3", linewidths=0.7)
    ax.clabel(cs, fmt="%.1f", fontsize=7)
    for b in [0.5, 0.8, 1.0, 1.25, 2.0]:
        ax.plot(sr, b * sr, color="#d9d8d4", linewidth=0.7, linestyle=":")
    marcadores = {1: "o", 3: "^", 6: "s", 12: "P", 24: "D", 48: "X"}
    vazados = ("xgboost", "catboost")  # vazados para não esconder o LightGBM quando empatam
    for (mod, h), g in ev.groupby(["modelo", "h"]):
        cor = COR_MODELO.get(mod, CINZA)
        if mod in vazados:
            ax.scatter(g["SR"], g["POD"], s=70, facecolors="none", edgecolors=cor,
                       marker=marcadores.get(h, "o"), linewidth=1.6, zorder=4)
        else:
            ax.scatter(g["SR"], g["POD"], s=46, color=cor, marker=marcadores.get(h, "o"),
                       edgecolor="white", linewidth=1.0, zorder=3)
    from matplotlib.lines import Line2D
    leg_mod = [Line2D([], [], color=COR_MODELO.get(m, CINZA), marker="o", linestyle="",
                      markerfacecolor="none" if m in vazados else COR_MODELO.get(m, CINZA),
                      label=ROTULO_MODELO.get(m, m)) for m in dict.fromkeys(ev["modelo"])]
    leg_h = [Line2D([], [], color=TINTA_2, marker=marcadores.get(h, "o"), linestyle="",
                    label=f"{h} h") for h in sorted(ev["h"].unique())]
    l1 = ax.legend(handles=leg_mod, loc="lower right", title="Modelo", framealpha=0.9, frameon=True,
                   edgecolor="none")
    ax.add_artist(l1)
    ax.legend(handles=leg_h, loc="upper left", title="Horizonte", framealpha=0.9, frameon=True,
              edgecolor="none")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Razão de sucesso (1 − FAR)")
    ax.set_ylabel("Probabilidade de detecção (POD)")
    ax.set_title(titulo, loc="left")
    ax.grid(False)
    return fig


def importancia_familias(imp: pd.DataFrame):
    """imp: colunas h, familia, valor (média de |SHAP|)."""
    hs = sorted(imp["h"].unique())
    fig, axes = plt.subplots(1, len(hs), figsize=(7.2, 3.0), sharey=True, squeeze=False)
    ordem = (imp.groupby("familia")["valor"].mean().sort_values().index.tolist())
    for ax, h in zip(axes.ravel(), hs):
        g = imp[imp["h"] == h].set_index("familia").reindex(ordem)["valor"]
        ax.barh(range(len(g)), g.to_numpy(), color=CORES[0], height=0.65)
        ax.set_yticks(range(len(g)), ordem)
        ax.set_title(f"Horizonte {h} h", loc="left")
        ax.set_xlabel("Média de |SHAP| (°C)")
        ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def estudo_de_caso(obs: pd.Series, previsoes: dict, faixa=None, titulo=""):
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    if faixa is not None:
        ax.fill_between(faixa.index, faixa["lo"], faixa["hi"], color=CORES[1], alpha=0.15,
                        linewidth=0, label="Intervalo 90% (24 h)")
    ax.plot(obs.index, obs.to_numpy(), color=TINTA, linewidth=1.8, label="Observado")
    for i, (rot, s) in enumerate(previsoes.items()):
        ax.plot(s.index, s.to_numpy(), color=CORES[[0, 2, 1][i % 3]], linewidth=1.3, label=rot)
    ax.axhline(32, color=CORES[7], linewidth=0.8, linestyle=":")
    ax.axhline(38, color=CORES[7], linewidth=0.8, linestyle="--")
    ax.text(0.005, 32.2, "32 °C", transform=ax.get_yaxis_transform(), fontsize=7, color=TINTA_2,
            va="bottom", ha="left")
    ax.text(0.005, 38.2, "38 °C", transform=ax.get_yaxis_transform(), fontsize=7, color=TINTA_2,
            va="bottom", ha="left")
    ax.set_ylabel("UTCI (°C)")
    ax.set_title(titulo, loc="left")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left")
    fig.autofmt_xdate()
    return fig


def confiabilidade(curvas: dict, titulo: str):
    fig, ax = plt.subplots(figsize=(4.4, 4.0))
    ax.plot([0, 1], [0, 1], color=CINZA, linewidth=0.8, linestyle="--")
    for i, (rot, c) in enumerate(curvas.items()):
        c = c[c["n"] >= 30]
        ax.plot(c["prob_media"], c["freq_obs"], marker="o", markersize=4, color=CORES[i], label=rot)
    ax.set_xlabel("Probabilidade prevista")
    ax.set_ylabel("Frequência observada")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title(titulo, loc="left")
    ax.legend(loc="upper left")
    return fig


def dispersao_densidade(x, y, rotulo_x, rotulo_y, titulo):
    fig, ax = plt.subplots(figsize=(4.4, 4.0))
    hb = ax.hexbin(x, y, gridsize=70, bins="log", cmap="Blues", mincnt=1, linewidths=0)
    lo, hi = np.nanmin([x.min(), y.min()]), np.nanmax([x.max(), y.max()])
    ax.plot([lo, hi], [lo, hi], color=CORES[7], linewidth=0.9, linestyle="--")
    ax.set_xlabel(rotulo_x)
    ax.set_ylabel(rotulo_y)
    ax.set_title(titulo, loc="left")
    cb = fig.colorbar(hb, ax=ax, pad=0.01)
    cb.set_label("Número de horas (log)")
    cb.outline.set_visible(False)
    ax.grid(False)
    return fig


# ---------------------------------------------------------------------------
# Artigo 2
# ---------------------------------------------------------------------------
def erro_por_comprimento(res: pd.DataFrame, variaveis: dict, metrica="mae", rota=None):
    n = len(variaveis)
    ncols = 2 if n in (2, 4) else min(3, n)
    nrows = int(np.ceil(n / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(7.4, (2.5 if ncols == 3 else 2.8) * nrows),
                             squeeze=False)
    for ax, (var, rotulo) in zip(axes.ravel(), variaveis.items()):
        g = res[res["variavel"] == var]
        if rota is not None and "rota" in g:
            g = g[g["rota"] == rota]
        comps = sorted(res["L"].unique())
        posx = {L: i for i, L in enumerate(comps)}   # espaçamento igual entre comprimentos
        for met in dict.fromkeys(g["metodo"]):
            s = g[g["metodo"] == met].sort_values("L")
            x = s["L"].map(posx)
            ax.plot(x, s[metrica], marker="o", markersize=3.5,
                    color=COR_METODO.get(met, CINZA), label=ROTULO_METODO.get(met, met))
            if f"{metrica}_lo" in s:
                ax.fill_between(x, s[f"{metrica}_lo"], s[f"{metrica}_hi"],
                                color=COR_METODO.get(met, CINZA), alpha=0.12, linewidth=0)
        ax.set_xticks(range(len(comps)), [str(int(c)) for c in comps])
        ax.set_title(rotulo, loc="left")
        ax.set_xlabel("Comprimento da lacuna (h)")
    for ax in axes.ravel()[n:]:
        ax.set_visible(False)
    h, l = axes.ravel()[0].get_legend_handles_labels()
    altura = fig.get_size_inches()[1]
    base = min(0.3, 0.42 / altura + 0.01)
    fig.tight_layout(rect=[0, base, 1, 1])
    fig.legend(h, l, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.0))
    return fig


def histograma_lacunas(comprimentos: np.ndarray, titulo: str):
    fig, ax = plt.subplots(figsize=(5.0, 3.0))
    bordas = [1, 2, 3, 4, 7, 13, 25, 49, 73, 169, 400]
    rot = ["1", "2", "3", "4–6", "7–12", "13–24", "25–48", "49–72", "73–168", ">168"]
    cont = np.histogram(comprimentos, bins=bordas)[0]
    horas = np.histogram(comprimentos, bins=bordas, weights=comprimentos)[0]
    x = np.arange(len(rot))
    ax.bar(x, cont, color=CORES[0], width=0.7)
    for xi, c, hh in zip(x, cont, horas):
        ax.text(xi, c, f"{int(hh)} h", ha="center", va="bottom", fontsize=7, color=TINTA_2)
    ax.set_xticks(x, rot, rotation=35, ha="right")
    ax.set_xlabel("Comprimento da lacuna (h)")
    ax.set_ylabel("Número de lacunas")
    ax.set_title(titulo, loc="left")
    ax.grid(axis="x", visible=False)
    return fig


def mapa_ausencia(tab: pd.DataFrame, titulo: str):
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    im = ax.imshow(tab.to_numpy(), aspect="auto", cmap="Blues", vmin=0, vmax=100)
    ax.set_yticks(range(len(tab.index)), tab.index)
    ax.set_xticks(range(12), MESES)
    ax.set_title(titulo, loc="left")
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, pad=0.01)
    cb.set_label("% de horas sem dado")
    cb.outline.set_visible(False)
    return fig


def series_por_metodo(tab: pd.DataFrame, titulo: str, rotulo_y: str):
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    for col in tab.columns:
        cor = TINTA if col == "casos_completos" else COR_METODO.get(col, CINZA)
        rot = "Casos completos (normalizado)" if col == "casos_completos" else ROTULO_METODO.get(col, col)
        ax.plot(tab.index, tab[col].to_numpy(), marker="o", markersize=3, linewidth=1.3,
                color=cor, label=rot, linestyle="--" if col == "casos_completos" else "-")
    ax.set_ylabel(rotulo_y)
    ax.set_title(titulo, loc="left")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left")
    return fig


# ---------------------------------------------------------------------------
# Versão de publicação (regras Springer: sem título dentro da figura,
# letras de painel, Arial/Helvetica, largura de 174 mm, TIFF 600 dpi)
# ---------------------------------------------------------------------------
LARGURA_PAGINA_POL = 174 / 25.4


def estilo_publicacao():
    estilo()
    plt.rcParams.update({"font.family": "sans-serif",
                         "font.sans-serif": ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"],
                         "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
                         "legend.fontsize": 7.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})


class _FormatoVirgula(matplotlib.ticker.ScalarFormatter):
    """Rótulos de eixo com vírgula decimal (versão em português)."""

    def __call__(self, x, pos=None):
        return super().__call__(x, pos).replace(".", ",")


def virgula_decimal(fig):
    """Troca ponto por vírgula decimal nos eixos lineares e nos textos da figura."""
    import re

    import matplotlib.text as mtext
    from matplotlib.ticker import ScalarFormatter
    for ax in fig.axes:
        for eixo in (ax.xaxis, ax.yaxis):
            fmt = eixo.get_major_formatter()
            if type(fmt) is ScalarFormatter:
                novo = _FormatoVirgula(useOffset=fmt.get_useOffset(), useMathText=fmt.get_useMathText())
                eixo.set_major_formatter(novo)
    for txt in fig.findobj(mtext.Text):
        t = txt.get_text()
        n = re.sub(r"(\d)\.(\d)", r"\1,\2", t)
        if n != t:
            txt.set_text(n)


def preparar_publicacao(fig, largura_pol=LARGURA_PAGINA_POL, letras=True, idioma="en"):
    """Traduz (ou põe vírgula decimal), tira o título de figuras de um painel e põe (a), (b)..."""
    if idioma == "en":
        traduzir_figura(fig)
    else:
        virgula_decimal(fig)
    principais = [ax for ax in fig.axes if ax.get_visible() and not hasattr(ax, "_colorbar")
                  and ax.get_label() != "<colorbar>"]
    if len(principais) == 1:
        principais[0].set_title("")
    elif letras:
        for i, ax in enumerate(principais):
            t = ax.get_title(loc="left")
            ax.set_title(f"({chr(97 + i)}) {t}".strip(), loc="left")
    w, h = fig.get_size_inches()
    fig.set_size_inches(largura_pol, h * largura_pol / w)
    return fig


def salvar_publicacao(fig, pasta: Path, nome: str, tif=True):
    pasta.mkdir(parents=True, exist_ok=True)
    fig.savefig(pasta / f"{nome}.png", dpi=300, bbox_inches="tight")
    fig.savefig(pasta / f"{nome}.pdf", bbox_inches="tight")
    if tif:
        fig.savefig(pasta / f"{nome}.tif", dpi=600, bbox_inches="tight",
                    pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
