"""
Figuras do manuscrito da TAAC (padrão Springer: 174 mm de largura, letras nos
painéis, PNG 300 dpi + PDF vetorial; TIFF 600 dpi na versão em inglês).

Uso:  python figuras_taac.py [pt|en] [clima|previsao|todas]
"""
from __future__ import annotations

import sys
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import FancyBboxPatch, Patch

import config as C
from src import graficos as G

warnings.filterwarnings("ignore")

R = C.PASTA_RESULTADOS / "artigo_taac" / "tabelas"
SAIDA = C.RAIZ / "manuscritos"
IDIOMA = "pt"

# Cores dos níveis do protocolo: mesma ordem e família de cores do painel do CISC
# (verde, amarelo, laranja, vermelho, roxo), com luminosidade decrescente.
# Validadas para daltonismo entre níveis vizinhos (scripts/validate_palette.js).
COR_NIVEL = {1: "#c3cfbf", 2: "#f5c518", 3: "#ea7a2a", 4: "#c4372e", 5: "#5a1d63"}
MESES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MESES_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def L(en, pt):
    return pt if IDIOMA == "pt" else en


def meses():
    return MESES_PT if IDIOMA == "pt" else MESES_EN


def nome_nivel(k):
    return L(f"Level {k}", f"Nível {k}")


def pasta():
    return SAIDA / ("figuras_taac_pt" if IDIOMA == "pt" else "figuras_taac")


def prep(fig, **kw):
    return G.preparar_publicacao(fig, idioma=IDIOMA, **kw)


def salvar(fig, nome):
    G.salvar_publicacao(fig, pasta(), nome, tif=(IDIOMA == "en"))


def ler(nome, **kw):
    return pd.read_csv(R / f"{nome}.csv", sep=";", decimal=",", encoding="utf-8-sig", **kw)


def num(x, casas=1):
    s = f"{x:.{casas}f}".replace("-", "−")
    return s.replace(".", ",") if IDIOMA == "pt" else s


def fmt_p(p):
    if p < 0.001:
        return "p < 0,001" if IDIOMA == "pt" else "p < 0.001"
    return f"p = {num(p, 3)}"


# ---------------------------------------------------------------------------
# Fig. 1 · fluxograma
# ---------------------------------------------------------------------------
def caixa(ax, x, y, w, h, titulo, texto, cor="#e8f0fb", borda="#2a78d6"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.015",
                                facecolor=cor, edgecolor=borda, linewidth=1.0))
    ax.text(x + w / 2, y + h - 0.025, titulo, ha="center", va="top", fontsize=8, weight="bold", color=G.TINTA)
    ax.text(x + w / 2, y + h - 0.075, texto, ha="center", va="top", fontsize=6.8, color=G.TINTA_2,
            linespacing=1.25)


def seta(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=G.TINTA_2, lw=1.0, shrinkA=0, shrinkB=0))


def fig1_fluxograma():
    fig, ax = plt.subplots(figsize=(6.85, 4.4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    w, h = 0.29, 0.25
    caixa(ax, 0.02, 0.70, w, h, L("Station data", "Dados da estação"),
          L("INMET A801, Porto Alegre\nhourly, 2001–2025\nT, RH, 10 m wind,\nglobal radiation",
            "INMET A801, Porto Alegre\nhorários, 2001–2025\nT, UR, vento a 10 m,\nradiação global"))
    caixa(ax, 0.355, 0.70, w, h, L("UTCI as in the CISC panel", "UTCI do painel do CISC"),
          L("Razo–Müller–Wittwer split;\nERA5-HEAT Tmrt (Idso sky,\nUnsworth–Monteith clouds);\nUTCI polynomial (Bröde)",
            "separação Razo–Müller–Wittwer;\nTmrt ERA5-HEAT (céu de Idso,\nnuvens de Unsworth–Monteith);\npolinômio do UTCI (Bröde)"))
    caixa(ax, 0.69, 0.70, w, h, L("Heat levels 1–5", "Níveis de calor 1 a 5"),
          L("hours ≥ 28, 32, 34, 38, 46 °C;\nnext-night recovery (T min);\nN2 persistence; N3→N4 and\nN4→N5 accumulation",
            "horas ≥ 28, 32, 34, 38, 46 °C;\nrecuperação na noite seguinte;\npersistência do N2; acúmulo\nN3→N4 e N4→N5"))
    seta(ax, 0.31, 0.825, 0.355, 0.825)
    seta(ax, 0.645, 0.825, 0.69, 0.825)
    cor2, borda2 = "#fdeee6", "#eb6834"
    caixa(ax, 0.02, 0.36, w, h, L("Climatology and trends", "Climatologia e tendências"),
          L("month × hour frequencies;\ndays per level and episodes;\nMann–Kendall (Hamed–Rao),\nSen slope, Pettitt",
            "frequências mês × hora;\ndias por nível e episódios;\nMann–Kendall (Hamed–Rao),\ndeclive de Sen, Pettitt"), cor2, borda2)
    caixa(ax, 0.355, 0.36, w, h, L("Drivers", "Causas"),
          L("counterfactual UTCI and levels\nwith the annual mean of wind,\nRH, T or radiation held fixed",
            "UTCI e níveis contrafactuais\ncom a média anual do vento,\nda UR, da T ou da radiação fixa"),
          cor2, borda2)
    caixa(ax, 0.69, 0.36, w, h, L("Forecasting", "Previsão"),
          L("UTCI at 1, 6 and 24 h; baselines,\nElasticNet, LightGBM, XGBoost;\nvalidation 2018–2023,\ntest 2024–2025",
            "UTCI em 1, 6 e 24 h; referências,\nElasticNet, LightGBM e XGBoost;\nvalidação 2018–2023,\nteste 2024–2025"), cor2, borda2)
    for xc in (0.165, 0.50, 0.835):
        seta(ax, 0.835, 0.70, xc, 0.61)
    caixa(ax, 0.69, 0.03, w, h, L("Use in the warning system", "Uso no sistema de alerta"),
          L("protocol thresholds (POD, FAR,\nCSI); next-day trigger level;\nprobabilities; SHAP;\ncase study",
            "limiares do protocolo (POD,\nFAR, CSI); nível do dia seguinte;\nprobabilidades; SHAP;\nestudo de caso"),
          "#e6f6ef", "#1baf7a")
    seta(ax, 0.835, 0.36, 0.835, 0.28)
    salvar(fig, "Fig1")


# ---------------------------------------------------------------------------
# Fig. 2 · frequência horária dos limiares por mês x hora
# ---------------------------------------------------------------------------
def fig2_mes_hora():
    fig, axes = plt.subplots(1, 3, figsize=(6.85, 3.0), sharey=True)
    ims = []
    for ax, lim in zip(axes, (28, 34, 38)):
        tab = ler(f"T02_freq_utci_{lim}_mes_hora", index_col=0)
        im = ax.imshow(tab.to_numpy(float), aspect="auto", cmap="Oranges", vmin=0, vmax=100)
        ims.append(im)
        ax.set_title(L(f"UTCI ≥ {lim} °C", f"UTCI ≥ {lim} °C"), loc="left")
        ax.set_xticks(range(0, 24, 6), [f"{h:02d}" for h in range(0, 24, 6)])
        ax.set_xlabel(L("Local time", "Hora local"))
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_yticks(range(12), meses())
    for ax in axes[1:]:
        ax.tick_params(axis="y", length=0)
    cb = fig.colorbar(ims[-1], ax=axes, pad=0.015, fraction=0.03)
    cb.set_label(L("% of hours", "% das horas"))
    cb.outline.set_visible(False)
    salvar(prep(fig), "Fig2")


# ---------------------------------------------------------------------------
# Fig. 3 · calendário dos níveis e distribuição mensal
# ---------------------------------------------------------------------------
def fig3_calendario():
    niv = ler("T04_niveis_diarios", parse_dates=["data"]).set_index("data")
    anos = list(range(C.ANO_INICIAL, C.ANO_FINAL + 1))
    M = np.full((len(anos), 366), np.nan)
    for d, k in niv["nivel"].items():
        doy = d.dayofyear
        # alinha 29/fev: dias após fevereiro em anos não bissextos andam uma coluna
        if not d.is_leap_year and d.month > 2:
            doy += 1
        M[d.year - anos[0], doy - 1] = k
    fig = plt.figure(figsize=(6.85, 5.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.55, 1.0], hspace=0.38)
    ax = fig.add_subplot(gs[0])
    cmap = ListedColormap([COR_NIVEL[k] for k in range(1, 6)])
    cmap.set_bad("#ffffff")
    ax.imshow(np.ma.masked_invalid(M), aspect="auto", cmap=cmap, vmin=0.5, vmax=5.5, interpolation="nearest")
    inicio_mes = [pd.Timestamp(2000, m, 1).dayofyear - 1 for m in range(1, 13)]
    ax.set_xticks(inicio_mes, meses(), ha="left")
    ax.set_yticks(range(0, len(anos), 2), anos[::2])
    ax.tick_params(axis="y", labelsize=6.5)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(L("Daily heat level, 2001–2025 (white: day not classified)",
                   "Nível de calor de cada dia, 2001–2025 (branco: dia sem classificação)"), loc="left")
    ax.legend(handles=[Patch(facecolor=COR_NIVEL[k], label=nome_nivel(k)) for k in range(1, 6)],
              ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.07), handlelength=1.2, columnspacing=1.2)

    ax2 = fig.add_subplot(gs[1])
    mes = ler("T07_niveis_por_mes", index_col=0)
    x = np.arange(12)
    base = np.zeros(12)
    for k in range(1, 6):
        v = mes[str(k)].to_numpy(float)
        ax2.bar(x, v, bottom=base, color=COR_NIVEL[k], width=0.78, edgecolor="white", linewidth=0.8,
                label=nome_nivel(k))
        base += v
    ax2.set_xticks(x, meses())
    ax2.set_ylim(0, 100)
    ax2.set_ylabel(L("% of days", "% dos dias"))
    ax2.set_title(L("Share of days in each level by month", "Parcela dos dias em cada nível, por mês"), loc="left")
    ax2.grid(axis="x", visible=False)
    salvar(prep(fig), "Fig3")


# ---------------------------------------------------------------------------
# Fig. 4 · séries anuais e tendências
# ---------------------------------------------------------------------------
def painel_tendencia(ax, s: pd.Series, tend_row, rotulo_y, cor):
    anos = s.index.to_numpy(float)
    ax.plot(anos, s.to_numpy(float), "-o", color=cor, ms=3.2, lw=1.4)
    sen = tend_row["sen_por_ano"]
    med_x, med_y = np.median(anos), np.median(s.to_numpy(float))
    ax.plot(anos, med_y + sen * (anos - med_x), "--", color=G.TINTA_2, lw=1.1)
    unidade = rotulo_y[1]
    txt = L(f"Sen: {num(tend_row['sen_por_decada'])} {unidade}/decade; {fmt_p(tend_row['p_mk'])}",
            f"Sen: {num(tend_row['sen_por_decada'])} {unidade}/década; {fmt_p(tend_row['p_mk'])}")
    if tend_row["sen_por_decada"] > 0:
        txt = txt.replace("Sen: ", "Sen: +")
    ax.text(0.02, 0.96, txt, transform=ax.transAxes, va="top", fontsize=7, color=G.TINTA)
    ax.set_ylabel(rotulo_y[0])
    ax.set_xlim(C.ANO_INICIAL - 0.7, C.ANO_FINAL + 0.7)


def fig4_tendencias():
    ind = ler("T09_indicadores_anuais", index_col=0)
    tend = ler("T10_tendencias").set_index("indicador")
    fig = plt.figure(figsize=(6.85, 5.4))
    gs = fig.add_gridspec(2, 2, hspace=0.42, wspace=0.28)
    ax = fig.add_subplot(gs[0, :])
    anos = ind.index.to_numpy()
    base = np.zeros(len(anos))
    for k in range(2, 6):
        v = ind[f"dias_nivel_{k}"].to_numpy(float)
        ax.bar(anos, v, bottom=base, color=COR_NIVEL[k], width=0.78, edgecolor="white", linewidth=0.6,
               label=nome_nivel(k))
        base += v
    ax.set_ylabel(L("days per year", "dias por ano"))
    ax.set_title(L("Days per year in Levels 2 to 5", "Dias por ano nos Níveis 2 a 5"), loc="left")
    ax.legend(ncol=4, loc="upper left", handlelength=1.2)
    ax.set_xlim(C.ANO_INICIAL - 0.7, C.ANO_FINAL + 0.7)
    ax.set_ylim(0, base.max() * 1.22)
    ax.grid(axis="x", visible=False)
    ax2 = fig.add_subplot(gs[1, 0])
    painel_tendencia(ax2, ind["dias_nivel_3_ou_mais"], tend.loc["dias_nivel_3_ou_mais"],
                     (L("days per year", "dias por ano"), L("days", "dias")), COR_NIVEL[3])
    ax2.set_title(L("Days in Level 3 or above", "Dias em Nível 3 ou acima"), loc="left")
    ax3 = fig.add_subplot(gs[1, 1])
    painel_tendencia(ax3, ind["horas_utci_34"], tend.loc["horas_utci_34"],
                     (L("hours per year", "horas por ano"), L("h", "h")), COR_NIVEL[4])
    ax3.set_title(L("Hours with UTCI ≥ 34 °C", "Horas com UTCI ≥ 34 °C"), loc="left")
    for a in (ax2, ax3):
        lo, hi = a.get_ylim()
        a.set_ylim(lo, hi + 0.18 * (hi - lo))
    salvar(prep(fig), "Fig4")


# ---------------------------------------------------------------------------
# Fig. 5 · causas: entradas e contrafactuais
# ---------------------------------------------------------------------------
def fig5_causas():
    ent = ler("T11_medias_anuais_entradas", index_col=0)
    te = ler("T11b_tendencias_e_pettitt_entradas").set_index("indicador")
    cf = ler("T12_contrafactuais_dias_nivel3", index_col=0)
    tcf = ler("T12c_contrafactuais_tendencias")
    tcf = tcf[tcf["indicador"] == "dias_nivel_3_ou_mais"].set_index("cenario")
    fig, axes = plt.subplots(2, 2, figsize=(6.85, 5.0))
    itens = [("vvel_media_dia", L("Daytime mean wind at 10 m", "Vento médio diurno a 10 m"), "m/s", G.CORES[0]),
             ("ur_media", L("Mean relative humidity", "Umidade relativa média"), "%", G.CORES[2]),
             ("t_media", L("Mean air temperature", "Temperatura média do ar"), "°C", G.CORES[1])]
    for ax, (col, tit, un, cor) in zip(axes.flat[:3], itens):
        s = ent[col]
        r = te.loc[col]
        ax.plot(s.index, s.to_numpy(float), "-o", color=cor, ms=3, lw=1.3)
        if r["p_valor"] < 0.05:
            k = int(r["ultimo_antes_mudanca"])
            ax.axvline(k + 0.5, color=G.CINZA, lw=0.9, ls=":")
            ax.hlines(r["media_antes"], s.index.min(), k + 0.5, color=G.TINTA_2, lw=1.0, ls="--")
            ax.hlines(r["media_depois"], k + 0.5, s.index.max(), color=G.TINTA_2, lw=1.0, ls="--")
        sinal = "+" if r["sen_por_decada"] > 0 else ""
        casas = 2 if abs(r["sen_por_decada"]) < 1 else 1
        txt = L(f"Sen: {sinal}{num(r['sen_por_decada'], casas)} {un}/decade; {fmt_p(r['p_mk'])}",
                f"Sen: {sinal}{num(r['sen_por_decada'], casas)} {un}/década; {fmt_p(r['p_mk'])}")
        ax.text(0.02, 0.96, txt, transform=ax.transAxes, va="top", fontsize=7,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
        ax.set_title(tit, loc="left")
        ax.set_ylabel(un)
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo, hi + 0.2 * (hi - lo))
    ax = axes.flat[3]
    estilo = {"observado": (G.TINTA, "-", L("Observed", "Observado")),
              "vento_fixo": (G.CORES[0], "--", L("Wind fixed", "Vento fixo")),
              "ur_fixa": (G.CORES[2], "--", L("RH fixed", "UR fixa")),
              "vento_e_ur_fixos": (G.CORES[6], "-", L("Wind and RH fixed", "Vento e UR fixos"))}
    for c, (cor, ls, rot) in estilo.items():
        sen = tcf.loc[c, "sen_por_decada"]
        rot2 = f"{rot} ({'+' if sen > 0 else ''}{num(sen)})"
        ax.plot(cf.index, cf[c].to_numpy(float), ls, color=cor, lw=1.4 if c == "observado" else 1.2, label=rot2)
    ax.set_title(L("Days in Level 3+: counterfactuals", "Dias em Nível 3+: contrafactuais"), loc="left")
    ax.set_ylabel(L("days per year", "dias por ano"))
    ax.legend(loc="upper left", fontsize=6.3, title=L("Sen, days/decade", "Sen, dias/década"),
              title_fontsize=6.3, ncol=2, columnspacing=0.8, handlelength=1.6)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, hi + 0.45 * (hi - lo))
    fig.tight_layout()
    salvar(prep(fig), "Fig5")


# ---------------------------------------------------------------------------
# Fig. 6 · desempenho por horizonte e diagrama de desempenho (UTCI ≥ 34 °C)
# ---------------------------------------------------------------------------
def fig6_desempenho():
    met = ler("T14_teste_metricas_continuas")
    ev = ler("T15_teste_limiares_protocolo")
    ordem = ["persistencia", "persistencia_diaria", "climatologia", "elasticnet", "lightgbm", "xgboost"]
    fig, axes = plt.subplots(1, 2, figsize=(6.85, 3.1))
    ax = axes[0]
    for m in ordem:
        d = met[met["modelo"] == m].sort_values("h")
        if d.empty:
            continue
        estilo_b = m in ("persistencia", "persistencia_diaria", "climatologia")
        ax.plot(d["h"], d["rmse"], "o--" if estilo_b else "o-", color=G.COR_MODELO[m],
                lw=1.0 if estilo_b else 1.6, ms=4, label=G.ROTULO_MODELO[m] if IDIOMA == "pt" else
                {"persistencia": "Persistence", "persistencia_diaria": "Daily persistence",
                 "climatologia": "Climatology"}.get(m, G.ROTULO_MODELO[m]))
    ax.set_xscale("log")
    ax.set_xticks([1, 6, 24], ["1", "6", "24"])
    ax.minorticks_off()
    ax.set_xlabel(L("Lead time (h)", "Horizonte (h)"))
    ax.set_ylabel(L("RMSE (°C)", "REQM (°C)"))
    ax.set_title(L("Error by lead time (test 2024–2025)", "Erro por horizonte (teste 2024–2025)"), loc="left")
    ax.set_ylim(0, None)
    ax.legend(fontsize=6.3, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, columnspacing=1.0)
    ax = axes[1]
    sr = np.linspace(0.01, 1, 200)
    for csi in (0.2, 0.4, 0.6, 0.8):
        pod = 1 / (1 / csi - 1 / sr + 1)
        pod[pod < 0] = np.nan
        pod[pod > 1] = np.nan
        ax.plot(sr, pod, color="#d0cfca", lw=0.7)
        j = np.nanargmin(np.abs(sr - 0.93))
        if np.isfinite(pod[j]):
            ax.text(0.94, pod[j], f"CSI {num(csi)}", fontsize=6, color=G.CINZA, va="center")
    for b in (0.5, 1.0, 1.5):
        ax.plot(sr, b * sr, color="#ecebe7", lw=0.7, ls=":")
    marcas = {28: "o", 34: "s", 38: "^"}
    for lim, mk in marcas.items():
        for m in ["persistencia", "elasticnet", "lightgbm", "xgboost"]:
            d = ev[(ev["limiar"] == lim) & (ev["modelo"] == m)].sort_values("h")
            if d.empty:
                continue
            ax.plot(d["SR"], d["POD"], "-", color=G.COR_MODELO[m], lw=0.7, alpha=0.6)
            for _, r in d.iterrows():
                ax.plot(r["SR"], r["POD"], mk, color=G.COR_MODELO[m], ms=4.5 if r["h"] == 1 else 3.5,
                        mfc=G.COR_MODELO[m] if r["h"] != 24 else "white", mew=1.0)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.set_xlabel(L("Success ratio (1 − FAR)", "Razão de sucesso (1 − FAR)"))
    ax.set_ylabel(L("Probability of detection (POD)", "Probabilidade de detecção (POD)"))
    ax.set_title(L("Protocol thresholds", "Limiares do protocolo"), loc="left")
    from matplotlib.lines import Line2D
    h1 = [Line2D([], [], marker=marcas[l], ls="", color=G.TINTA_2, label=f"UTCI ≥ {l} °C") for l in marcas]
    h2 = [Line2D([], [], marker="o", ls="", color=G.TINTA_2, mfc="white", label=L("24 h (open)", "24 h (vazio)"))]
    ax.legend(handles=h1 + h2, fontsize=6, loc="upper left")
    fig.tight_layout()
    salvar(prep(fig), "Fig6")


# ---------------------------------------------------------------------------
# Fig. 7 · nível do dia seguinte e confiabilidade
# ---------------------------------------------------------------------------
def fig7_dia_seguinte():
    tab = ler("T20b_contingencia_dia_seguinte_lightgbm", index_col=0)
    tab.index = tab.index.astype(int)
    tab.columns = [int(float(c)) for c in tab.columns]
    tab = tab.loc[[k for k in tab.index if tab.loc[k].sum() > 0 or tab[k].sum() > 0],
                  [k for k in tab.columns if tab.loc[k].sum() > 0 or tab[k].sum() > 0]] \
        if False else tab.loc[[1, 2, 3, 4], [1, 2, 3, 4]]
    fig, axes = plt.subplots(1, 2, figsize=(6.85, 3.2))
    ax = axes[0]
    m = tab.to_numpy(float)
    linhas = m / m.sum(axis=1, keepdims=True) * 100
    ax.imshow(linhas, cmap="Blues", vmin=0, vmax=100)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            cor = "white" if linhas[i, j] > 55 else G.TINTA
            ax.text(j, i, f"{int(m[i, j])}\n({num(linhas[i, j], 0)}%)", ha="center", va="center",
                    fontsize=6.5, color=cor)
    ax.set_xticks(range(4), [str(k) for k in tab.columns])
    ax.set_yticks(range(4), [str(k) for k in tab.index])
    ax.set_xlabel(L("Forecast trigger level (LightGBM, 24 h)", "Nível-gatilho previsto (LightGBM, 24 h)"))
    ax.set_ylabel(L("Observed trigger level", "Nível-gatilho observado"))
    ax.set_title(L("Next-day level (test 2024–2025)", "Nível do dia seguinte (teste 2024–2025)"), loc="left")
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax = axes[1]
    ax.plot([0, 1], [0, 1], color="#d0cfca", lw=0.8)
    for i, hh in enumerate(["1h", "6h", "24h"]):
        try:
            c = ler(f"T16b_confiabilidade_34_{hh}")
        except FileNotFoundError:
            continue
        c = c[c["n"] >= 20]
        ax.plot(c["prob_media"], c["freq_obs"], "-o", color=G.CORES[i], ms=3.5, lw=1.3,
                label=hh.replace("h", " h"))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.set_xlabel(L("Forecast probability", "Probabilidade prevista"))
    ax.set_ylabel(L("Observed frequency", "Frequência observada"))
    ax.set_title(L("Reliability of P(UTCI ≥ 34 °C)", "Confiabilidade de P(UTCI ≥ 34 °C)"), loc="left")
    ax.legend(loc="upper left", fontsize=7)
    fig.tight_layout()
    salvar(prep(fig), "Fig7")


# ---------------------------------------------------------------------------
# Fig. 8 · SHAP por família
# ---------------------------------------------------------------------------
TRAD_FAM = {"Histórico do UTCI": "UTCI history", "Temperatura": "Temperature", "Umidade": "Humidity",
            "Vento": "Wind", "Radiação e nebulosidade": "Radiation and cloudiness", "Pressão": "Pressure",
            "Precipitação": "Precipitation", "Calendário e Sol (hora-alvo)": "Calendar and sun (target hour)",
            "Climatologia (hora-alvo)": "Climatology (target hour)", "Outras": "Other"}


def fig8_shap():
    s = ler("T19b_shap_familias")
    if IDIOMA != "pt":
        s["familia"] = s["familia"].map(lambda f: TRAD_FAM.get(f, f))
    tab = s.pivot(index="familia", columns="h", values="valor").fillna(0)
    tab = tab.div(tab.sum(axis=0), axis=1) * 100
    tab = tab.loc[tab.max(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(6.85, 3.2))
    y = np.arange(len(tab))
    hgt = 0.26
    for i, h in enumerate(sorted(tab.columns)):
        ax.barh(y + (1 - i) * hgt, tab[h], height=hgt - 0.03, color=G.CORES[i], label=f"{h} h")
    ax.set_yticks(y, tab.index)
    ax.set_xlabel(L("Share of mean |SHAP| (%)", "Parcela da média de |SHAP| (%)"))
    ax.legend(title=L("Lead time", "Horizonte"), loc="lower right", fontsize=7, title_fontsize=7)
    ax.grid(axis="y", visible=False)
    salvar(prep(fig), "Fig8")


# ---------------------------------------------------------------------------
# Fig. 9 · estudo de caso
# ---------------------------------------------------------------------------
def fig9_caso():
    c = ler("T21_estudo_de_caso_horario", parse_dates=["datahora_local"]).set_index("datahora_local")
    nv = ler("T21b_estudo_de_caso_niveis", parse_dates=["data"]).set_index("data")
    prev = pd.read_csv(R / "previsoes_teste.csv.gz", sep=";", decimal=",", index_col=0, parse_dates=True)
    g24 = prev[prev["h"] == 24].copy()
    g24.index = g24.index + pd.Timedelta(hours=24 + C.FUSO_HORARIO_H)
    from src import niveis as N
    fig = plt.figure(figsize=(6.85, 4.4))
    gs = fig.add_gridspec(2, 1, height_ratios=[3.2, 1.0], hspace=0.12)
    ax = fig.add_subplot(gs[0])
    faixas = [(-10, 28, 1), (28, 34, 2), (34, 38, 3), (38, 46, 4), (46, 60, 5)]
    for lo, hi, k in faixas:
        ax.axhspan(lo, hi, color=COR_NIVEL[k], alpha=0.16 if k > 1 else 0.10, lw=0)
    ax.fill_between(c.index, c["lo_24h"], c["hi_24h"], color=G.CORES[0], alpha=0.15, lw=0,
                    label=L("90% interval (24 h)", "Intervalo de 90% (24 h)"))
    ax.plot(c.index, c["observado"], color=G.TINTA, lw=1.3, label=L("Observed", "Observado"))
    ax.plot(c.index, c["lightgbm_6h"], color=G.CORES[1], lw=1.0, label="LightGBM 6 h")
    ax.plot(c.index, c["lightgbm_24h"], color=G.CORES[0], lw=1.0, ls="--", label="LightGBM 24 h")
    ymin = np.nanmin(c["observado"]) - 3
    ax.set_ylim(max(ymin, 10), np.nanmax(c[["observado", "hi_24h"]].to_numpy()) + 2)
    ax.set_ylabel("UTCI (°C)")
    ax.set_xlim(c.index.min(), c.index.max())
    ax.legend(ncol=4, loc="upper left", fontsize=6.5)
    ax.tick_params(labelbottom=False)
    for lim in (28, 34, 38, 46):
        if lim < ax.get_ylim()[1]:
            ax.text(c.index.max(), lim, f" {lim}", fontsize=6, va="center", color=G.TINTA_2)
    ax2 = fig.add_subplot(gs[1], sharex=ax)
    prev_lv = None
    try:
        prev_lv = g24["lightgbm"]
        prev_lv = prev_lv.groupby(prev_lv.index.normalize()).apply(
            lambda x: N.nivel_gatilho(x.to_numpy()) if x.notna().sum() >= 24 else np.nan)
    except Exception:
        prev_lv = None
    for d, r in nv.iterrows():
        ax2.add_patch(plt.Rectangle((d, 0.52), pd.Timedelta(hours=23), 0.42, color=COR_NIVEL[int(r["nivel"])], lw=0))
        ax2.text(d + pd.Timedelta(hours=11.5), 0.73, str(int(r["nivel"])), ha="center", va="center", fontsize=6,
                 color="white" if r["nivel"] >= 4 else G.TINTA)
        if prev_lv is not None and d in prev_lv.index and np.isfinite(prev_lv.loc[d]):
            k = int(prev_lv.loc[d])
            ax2.add_patch(plt.Rectangle((d, 0.05), pd.Timedelta(hours=23), 0.42, color=COR_NIVEL[k], lw=0))
            ax2.text(d + pd.Timedelta(hours=11.5), 0.26, str(k), ha="center", va="center", fontsize=6,
                     color="white" if k >= 4 else G.TINTA)
    ax2.set_ylim(0, 1)
    ax2.set_yticks([0.26, 0.73], [L("Trigger level\n(24 h forecast)", "Nível-gatilho\n(previsão 24 h)"),
                                  L("Protocol level\n(observed)", "Nível do protocolo\n(observado)")])
    ax2.tick_params(axis="y", labelsize=6.3, length=0)
    ax2.grid(False)
    for s in ax2.spines.values():
        s.set_visible(False)
    import matplotlib.dates as mdates
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax2.tick_params(axis="x", labelsize=7)
    salvar(prep(fig, letras=False), "Fig9")


def main(etapa="todas"):
    G.estilo_publicacao()
    if etapa in ("clima", "todas"):
        fig1_fluxograma()
        fig2_mes_hora()
        fig3_calendario()
        fig4_tendencias()
        fig5_causas()
    if etapa in ("previsao", "todas"):
        fig6_desempenho()
        fig7_dia_seguinte()
        fig8_shap()
        fig9_caso()


if __name__ == "__main__":
    IDIOMA = sys.argv[1] if len(sys.argv) > 1 else "pt"
    main(sys.argv[2] if len(sys.argv) > 2 else "todas")
