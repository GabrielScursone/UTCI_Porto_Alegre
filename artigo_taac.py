"""
ARTIGO · Theoretical and Applied Climatology
Coleção "Climate Extremes and Urban Resilience" (prazo 31/12/2026)

Níveis de calor do Protocolo de Calor de Porto Alegre aplicados a 25 anos de
UTCI horário da estação INMET A801 (2001–2025), com a UTCI e as regras do
painel de calor do CISC.

Etapas
 1. Leitura, controle de qualidade e completude
 2. UTCI e Tmrt pelo método do painel do CISC (src/conforto_cisc.py)
 3. Climatologia horária pelas faixas do protocolo (28, 32, 34, 38 e 46 °C)
 4. Níveis de calor diários (src/niveis.py, regras do painel) e efeito de cada regra
 5. Indicadores anuais e tendências (Mann-Kendall, Hamed-Rao, Sen, Pettitt)
 6. Causas da tendência: entradas da UTCI e contrafactuais com os níveis do protocolo
 7. Previsão da UTCI em 1, 6 e 24 h (baselines, ElasticNet, LightGBM, XGBoost),
    detecção dos limiares do protocolo, nível-gatilho do dia seguinte, SHAP
    e estudo de caso

Uso
    python artigo_taac.py                    # tudo
    python artigo_taac.py --etapa clima      # 1 a 6 (poucos minutos)
    python artigo_taac.py --etapa previsao   # 7 (demorado)
"""
from __future__ import annotations

import argparse
import calendar
import json
import time
import warnings

import numpy as np
import pandas as pd

import config as C
from src import conforto_cisc as CC
from src import dados, niveis as N, previsao as P, tendencias as T, variaveis as V

warnings.filterwarnings("ignore")

LIMIARES_PROTOCOLO = [28.0, 32.0, 34.0, 38.0]
FAIXAS = [(-99, 28, "< 28"), (28, 34, "28–34"), (34, 38, "34–38"), (38, 46, "38–46"), (46, 99, "≥ 46")]


def preparar_saida():
    base = C.PASTA_RESULTADOS / "artigo_taac"
    (base / "tabelas").mkdir(parents=True, exist_ok=True)
    return base, base / "tabelas"


class Registro:
    def __init__(self, caminho, novo=True):
        self.caminho = caminho
        if novo:
            self.caminho.write_text("", encoding="utf-8")

    def __call__(self, msg=""):
        print(msg, flush=True)
        with open(self.caminho, "a", encoding="utf-8") as f:
            f.write(str(msg) + "\n")


def salvar_tab(df, pasta, nome, index=False):
    df.to_csv(pasta / f"{nome}.csv", index=index, sep=";", decimal=",", encoding="utf-8-sig",
              float_format="%.4f")


def ler_tab(pasta, nome, **kw):
    return pd.read_csv(pasta / f"{nome}.csv", sep=";", decimal=",", encoding="utf-8-sig", **kw)


def carregar_com_utci(log):
    df, rel_qc = dados.carregar()
    u = CC.utci_painel(df)
    df["utci_arquivo"] = df["utci"]
    df["utci"] = u["utci_painel"]
    df["tmrt"] = u["tmrt"]
    df["nebulosidade"] = u["nebulosidade"]
    df["difusa"] = u["difusa"]
    df["direta_normal"] = u["direta_normal"]
    log(f"   {len(df):,} horas de {df.index.min()} a {df.index.max()} (UTC); "
        f"UTCI válida em {df['utci'].notna().mean():.1%} das horas")
    return df, rel_qc


# ---------------------------------------------------------------------------
# Etapas 1 a 6
# ---------------------------------------------------------------------------
def etapa_clima(base, PT, log, resumo):
    log("1) Leitura e controle de qualidade")
    df, rel_qc = carregar_com_utci(log)
    salvar_tab(rel_qc, PT, "T00_controle_qualidade")
    salvar_tab(dados.resumo_completude(df, ("t", "ur", "vvel", "rad_w", "utci")), PT,
               "T01_completude_anual", index=True)
    resumo["horas_total"] = int(len(df))
    resumo["fracao_utci_valida"] = float(df["utci"].notna().mean())
    resumo["qc"] = rel_qc.set_index("teste")["n_horas"].to_dict()

    log("2) UTCI pelo método do painel do CISC")
    m = df[["utci", "utci_arquivo"]].dropna()
    dif = m["utci"] - m["utci_arquivo"]
    conf = {"n": len(m), "r": float(np.corrcoef(m["utci"], m["utci_arquivo"])[0, 1]),
            "vies": float(dif.mean()), "mae": float(dif.abs().mean())}
    salvar_tab(pd.DataFrame([conf]), PT, "T00b_conferencia_interna_utci_arquivo")
    log("   conferência interna com a coluna UTCI do arquivo: " + ", ".join(f"{k}={v:.3f}" for k, v in conf.items()))
    resumo["conferencia_interna_utci_arquivo"] = conf
    serie = df[["datahora_local", "t", "ur", "vvel", "rad_w", "nebulosidade", "tmrt", "utci"]].copy()
    serie.index.name = "datahora_utc"
    serie.round(3).to_csv(base / "serie_horaria_utci_A801.csv.gz", sep=";", decimal=",")

    log("3) Climatologia horária pelas faixas do protocolo")
    for lim in LIMIARES_PROTOCOLO:
        ev = (df["utci"] >= lim).astype(float).where(df["utci"].notna())
        tab = (ev.groupby([df["mes"], df["hora_local"]]).mean() * 100).unstack()
        salvar_tab(tab.round(2), PT, f"T02_freq_utci_{int(lim)}_mes_hora", index=True)
    v = df["utci"].dropna()
    faixa = pd.cut(v, [f[0] for f in FAIXAS] + [FAIXAS[-1][1]], labels=[f[2] for f in FAIXAS], right=False)
    tab_f = pd.crosstab(df.loc[v.index, "mes"], faixa, normalize="index") * 100
    salvar_tab(tab_f.round(3), PT, "T03_faixas_protocolo_por_mes", index=True)
    tot_f = faixa.value_counts(normalize=True).reindex([f[2] for f in FAIXAS]) * 100
    salvar_tab(tot_f.rename("percentual_horas").to_frame().round(3), PT, "T03b_faixas_protocolo_total", index=True)
    resumo["faixas_horas_%"] = tot_f.round(2).to_dict()
    for lim in LIMIARES_PROTOCOLO:
        resumo[f"horas_utci_ge_{int(lim)}_%"] = float((v >= lim).mean() * 100)
    ciclo = df.groupby(["mes", "hora_local"])[["utci", "t", "tmrt"]].mean().round(2)
    salvar_tab(ciclo.reset_index(), PT, "T03c_ciclo_diario_medio")
    f34 = ler_tab(PT, "T02_freq_utci_34_mes_hora", index_col=0)
    resumo["pico_freq_34_jan_%"] = float(f34.loc[1].max())
    resumo["hora_pico_freq_34_jan"] = int(f34.loc[1].astype(float).idxmax())
    f28 = ler_tab(PT, "T02_freq_utci_28_mes_hora", index_col=0)
    resumo["pico_freq_28_jan_%"] = float(f28.loc[1].max())

    log("4) Níveis de calor diários (regras do painel do CISC)")
    niv = N.classificar(df, "utci", "t")
    niv_out = niv.copy()
    niv_out.index.name = "data"
    salvar_tab(niv_out.reset_index(), PT, "T04_niveis_diarios")
    freq = N.tabela_frequencia(niv)
    freq_g = N.tabela_frequencia(niv, "nivel_gatilho")
    salvar_tab(freq.round(3), PT, "T05_frequencia_niveis", index=True)
    salvar_tab(freq_g.round(3), PT, "T05b_frequencia_nivel_gatilho", index=True)
    regras = N.efeito_das_regras(niv)
    salvar_tab(regras.round(3), PT, "T06_efeito_das_regras")
    log(freq.round(2).to_string())
    log(regras.round(2).to_string())
    mes = pd.crosstab(niv["mes"], niv["nivel"], normalize="index").reindex(columns=range(1, 6), fill_value=0) * 100
    salvar_tab(mes.round(3), PT, "T07_niveis_por_mes", index=True)
    eps = N.maior_sequencia(niv, 3)
    salvar_tab(eps, PT, "T08_episodios_nivel3_ou_mais")
    resumo["dias_classificados"] = int(len(niv))
    resumo["dias_possiveis"] = int(sum(366 if calendar.isleap(a) else 365 for a in range(C.ANO_INICIAL, C.ANO_FINAL + 1)))
    resumo["frequencia_niveis"] = freq.round(3).to_dict(orient="index")
    resumo["frequencia_nivel_gatilho"] = freq_g.round(3).to_dict(orient="index")
    resumo["efeito_regras"] = regras.round(3).to_dict(orient="records")
    resumo["noite_seguinte_valida_%"] = float(niv["noite_seguinte_valida"].mean() * 100)
    resumo["episodios_n3"] = {"n": int(len(eps)), "n_3dias_ou_mais": int((eps["dias"] >= 3).sum()),
                              "maior": eps.sort_values("dias").iloc[-1][["inicio", "fim", "dias", "nivel_max"]]
                              .astype(str).to_dict()}

    log("5) Indicadores anuais e tendências")
    anos = range(C.ANO_INICIAL, C.ANO_FINAL + 1)
    ind = N.dias_por_ano(niv, anos)
    for lim in LIMIARES_PROTOCOLO:
        ind[f"horas_utci_{int(lim)}"] = T.horas_excedencia_anual(df, "utci", lim, True, inclusivo=True)["horas"]
    ind["horas_utci_frio_9"] = T.horas_excedencia_anual(df, "utci", 9.0, False)["horas"]
    d_utci = dados.diario(df, "utci")
    ind["utci_max_diaria_media"] = d_utci["max"].groupby(d_utci.index.year).mean()
    ind["utci_p95_horaria"] = df.groupby("ano")["utci"].quantile(0.95)
    d_t = dados.diario(df, "t")
    ind["t_max_diaria_media"] = d_t["max"].groupby(d_t.index.year).mean()
    ind["t_min_diaria_media"] = d_t["min"].groupby(d_t.index.year).mean()
    # episódios com 3 ou mais dias seguidos em Nível 3 ou acima (pelo ano de início)
    e3 = eps[eps["dias"] >= 3]
    ind["episodios_n3_3dias"] = e3.groupby(pd.to_datetime(e3["inicio"]).dt.year).size().reindex(ind.index).fillna(0)
    ind["dias_em_episodios_n3_3dias"] = e3.groupby(pd.to_datetime(e3["inicio"]).dt.year)["dias"].sum() \
        .reindex(ind.index).fillna(0)
    salvar_tab(ind.round(3), PT, "T09_indicadores_anuais", index=True)

    # temporada de calor (nov–mar): dias por nível e noites
    tem = niv[niv["temporada"].notna()].copy()
    tem["temporada"] = tem["temporada"].astype(int)
    tt = pd.DataFrame(index=pd.Index(range(C.ANO_INICIAL + 1, C.ANO_FINAL + 1), name="temporada"))
    g = tem.groupby("temporada")
    n_ok = g.size()
    n_pos = pd.Series({s: (pd.Timestamp(s, 4, 1) - pd.Timestamp(s - 1, 11, 1)).days for s in tt.index})
    tt["dias_validos"] = n_ok
    for k in (2, 3, 4):
        tt[f"dias_nivel_{k}_ou_mais"] = (tem["nivel"] >= k).groupby(tem["temporada"]).sum() / n_ok * n_pos
    tt["noites_quentes_22"] = (tem["tmin_recuperacao"] >= 22).groupby(tem["temporada"]).sum() / n_ok * n_pos
    tt["noites_frescas_20"] = (tem["tmin_recuperacao"] < 20).groupby(tem["temporada"]).sum() / n_ok * n_pos
    tt["tmin_noite_media"] = g["tmin_recuperacao"].mean()
    tt = tt[tt["dias_validos"] >= 0.8 * n_pos]
    salvar_tab(tt.round(3), PT, "T09b_temporadas_calor", index=True)

    cols_tend = ["dias_nivel_2_ou_mais", "dias_nivel_3_ou_mais", "dias_nivel_4_ou_mais", "dias_nivel_5_ou_mais",
                 "dias_gatilho_2_ou_mais", "dias_gatilho_3_ou_mais", "dias_gatilho_4_ou_mais",
                 "horas_utci_28", "horas_utci_32", "horas_utci_34", "horas_utci_38", "horas_utci_frio_9",
                 "utci_max_diaria_media", "utci_p95_horaria", "t_max_diaria_media", "t_min_diaria_media",
                 "episodios_n3_3dias", "dias_em_episodios_n3_3dias"]
    tend = T.tabela_tendencias(ind, cols_tend)
    salvar_tab(tend, PT, "T10_tendencias")
    tend_tem = T.tabela_tendencias(tt.drop(columns=["dias_validos"]))
    salvar_tab(tend_tem, PT, "T10b_tendencias_temporada")
    ind_ok = ind[ind["completude_dias"] >= 0.9]
    salvar_tab(T.tabela_tendencias(ind_ok, cols_tend), PT, "T10c_tendencias_anos_completude_90")
    for _, r in pd.concat([tend, tend_tem]).iterrows():
        log(f"   {r['indicador']:<28} Sen={r.get('sen_por_decada', np.nan):+.2f}/década "
            f"p_MK={r.get('p_mk', np.nan):.3f} p_HR={r.get('p_hamed_rao', np.nan):.3f}")
    resumo["tendencias"] = tend.set_index("indicador")[["media", "sen_por_decada", "p_mk", "p_hamed_rao"]] \
        .round(4).to_dict(orient="index")
    resumo["tendencias_temporada"] = tend_tem.set_index("indicador")[["media", "sen_por_decada", "p_mk",
                                                                       "p_hamed_rao"]].round(4).to_dict(orient="index")
    resumo["anos_completude_90"] = [int(a) for a in ind_ok.index]

    log("6) Causas da tendência: entradas e contrafactuais")
    ent = T.medias_anuais_entradas(df.assign(tmrt_rec=df["tmrt"]))
    ent["nebulosidade_dia"] = df[df["elev_sol"] > 20].groupby("ano")["nebulosidade"].mean()
    salvar_tab(ent.round(4), PT, "T11_medias_anuais_entradas", index=True)
    tend_ent = T.tabela_tendencias(ent)
    pett = pd.DataFrame([{"variavel": c, **T.pettitt(ent[c])} for c in ent])
    salvar_tab(tend_ent.merge(pett, left_on="indicador", right_on="variavel", how="left"), PT,
               "T11b_tendencias_e_pettitt_entradas")
    resumo["tendencias_entradas"] = tend_ent.set_index("indicador")[["media", "sen_por_decada", "p_mk"]] \
        .round(4).to_dict(orient="index")
    resumo["pettitt_entradas"] = pett.set_index("variavel")[["p_valor", "ultimo_antes_mudanca", "media_antes",
                                                              "media_depois"]].round(4).to_dict(orient="index")

    cenarios = {"observado": {}, "vento_fixo": {"vvel": "mult"}, "ur_fixa": {"ur": "soma"},
                "vento_e_ur_fixos": {"vvel": "mult", "ur": "soma"}, "t_fixa": {"t": "soma"},
                "radiacao_fixa": {"rad_w": "mult"}}
    anual_n3, anual_h34 = {}, {}
    for nome, ajustes in cenarios.items():
        d = df[["t", "ur", "vvel", "rad_w", "ano", "mes"]].copy()
        for var, modo in ajustes.items():
            media_ano = d.groupby("ano")[var].transform("mean")
            media_tot = d[var].mean()
            d[var] = d[var] * (media_tot / media_ano) if modo == "mult" else d[var] + (media_tot - media_ano)
            if var == "ur":
                d["ur"] = d["ur"].clip(1, 100)
        u = CC.utci_painel(d)["utci_painel"]
        d["utci"] = u
        nv = N.classificar(d, "utci", "t")
        anual_n3[nome] = N.dias_por_ano(nv, anos)["dias_nivel_3_ou_mais"]
        anual_h34[nome] = T.horas_excedencia_anual(d, "utci", 34.0, True, inclusivo=True)["horas"]
        log(f"   cenário {nome}: média de dias em Nível 3+ = {anual_n3[nome].mean():.1f}")
    cf_n3, cf_h34 = pd.DataFrame(anual_n3), pd.DataFrame(anual_h34)
    salvar_tab(cf_n3.round(2), PT, "T12_contrafactuais_dias_nivel3", index=True)
    salvar_tab(cf_h34.round(2), PT, "T12b_contrafactuais_horas_34", index=True)
    linhas = []
    for alvo_nome, tab in [("dias_nivel_3_ou_mais", cf_n3), ("horas_utci_34", cf_h34)]:
        sen_obs = T.tendencia(tab["observado"])["sen_por_decada"]
        for c in tab:
            t_ = T.tendencia(tab[c])
            linhas.append({"indicador": alvo_nome, "cenario": c, "sen_por_decada": t_.get("sen_por_decada"),
                           "p_mk": t_.get("p_mk"), "p_hamed_rao": t_.get("p_hamed_rao"),
                           "parcela_atribuida_%": (100 * (sen_obs - t_["sen_por_decada"]) / sen_obs
                                                   if c != "observado" else np.nan)})
    tab_cf = pd.DataFrame(linhas)
    salvar_tab(tab_cf, PT, "T12c_contrafactuais_tendencias")
    log(tab_cf.round(3).to_string())
    resumo["contrafactuais"] = tab_cf.round(3).to_dict(orient="records")
    return df, niv


# ---------------------------------------------------------------------------
# Etapa 7: previsão
# ---------------------------------------------------------------------------
def nivel_gatilho_diario(serie_valores: pd.Series) -> pd.Series:
    """Nível-gatilho por dia local a partir de uma série horária indexada pela hora local."""
    s = serie_valores.dropna()
    dia = s.index.normalize()
    cont = s.groupby(dia).size()
    niv = s.groupby(dia).apply(lambda x: N.nivel_gatilho(x.to_numpy()))
    return niv[cont >= 24]


def etapa_previsao(base, PT, log, resumo, df=None, niv=None):
    anos_val = C.ANOS_VALIDACAO
    modelos = C.MODELOS
    n_shap = C.N_AMOSTRA_SHAP
    if df is None:
        df, _ = carregar_com_utci(log)
    log(f"7) Previsão da UTCI (modelos: {modelos}; validação: {anos_val}; teste: {C.ANOS_TESTE})")
    X_origem = V.variaveis_origem(df, "utci")
    preds_cv, preds_teste, shap_fam, shap_var, prob_tab, curvas_conf, dm_linhas = [], [], [], [], [], {}, []
    colunas_pred = P.BASELINES + modelos
    principal = C.MODELO_PRINCIPAL

    for h in C.HORIZONTES_H:
        X_base, info = V.montar_conjunto(df, h, "utci", X_origem)
        for ano in anos_val:
            p, _, _ = P.rodar_dobra(df, X_base, info, h, ano - 1, [ano], modelos, log=log)
            p["ano_validacao"] = ano
            preds_cv.append(p)
        p, mods, X_comp = P.rodar_dobra(df, X_base, info, h, min(C.ANOS_TESTE) - 1, C.ANOS_TESTE,
                                        modelos, guardar_modelos=True, log=log)
        calib = [x for x in preds_cv if (x["h"].iloc[0] == h) and (x["ano_validacao"].iloc[0] == anos_val[-1])][0]
        res = P.residuos_por_hora(calib, principal)
        p["lo"], p["hi"] = P.intervalo(p, principal, res, C.QUANTIS_INTERVALO)
        info_treino = info[(info["ano_alvo"] <= min(C.ANOS_TESTE) - 1) & info["y"].notna()]
        for lim in LIMIARES_PROTOCOLO:
            prob = P.prob_excedencia(p, principal, res, lim, True)
            obs = (p["y"] >= lim).astype(float).to_numpy()
            clim = P.prob_climatologica(info_treino, lim, True)
            pclim = pd.MultiIndex.from_arrays([p["mes_alvo"], p["hora_alvo"]]).map(clim.to_dict().get)
            pclim = np.asarray([np.nan if v_ is None else v_ for v_ in pclim], float)
            bs, bsc = P.brier(obs, prob), P.brier(obs, pclim)
            from sklearn.metrics import roc_auc_score
            okp = np.isfinite(prob)
            auc = roc_auc_score(obs[okp], prob[okp]) if obs[okp].min() != obs[okp].max() else np.nan
            prob_tab.append({"h": h, "limiar": lim, "freq_obs": obs.mean(), "brier": bs, "brier_clim": bsc,
                             "BSS": 1 - bs / bsc, "ROC_AUC": auc})
            p[f"prob_{int(lim)}"] = prob
            if lim == 34.0:
                curvas_conf[f"{h} h"] = P.curva_confiabilidade(obs, prob)
        for outro in colunas_pred:
            if outro != principal and outro in p:
                r = P.diebold_mariano(p["y"], p[principal], p[outro], h)
                dm_linhas.append({"h": h, "modelo": principal, "comparado_com": outro, **r})
        try:
            import shap
            idx = p.index.to_numpy()
            rng = np.random.default_rng(C.SEMENTE)
            amostra = rng.choice(idx, size=min(n_shap, len(idx)), replace=False)
            Xs = X_comp.loc[amostra]
            sv = shap.TreeExplainer(mods[principal]).shap_values(Xs)
            media_abs = pd.Series(np.abs(sv).mean(axis=0), index=Xs.columns)
            for var, val in media_abs.items():
                shap_var.append({"h": h, "variavel": var, "familia": V.familia_da_variavel(var),
                                 "media_abs_shap": val})
            fam = media_abs.groupby(media_abs.index.map(V.familia_da_variavel)).sum()
            for f_, val in fam.items():
                shap_fam.append({"h": h, "familia": f_, "valor": val})
        except Exception as e:
            log(f"   SHAP não executado para h={h}: {e}")
        preds_teste.append(p)

    cv = pd.concat(preds_cv)
    met_cv_ano = P.tabela_metricas(cv, colunas_pred, ("h", "ano_validacao"))
    met_cv = (met_cv_ano.groupby(["h", "modelo"])
              [["mae", "rmse", "vies", "r2", "skill_vs_persistencia", "skill_vs_climatologia",
                "skill_vs_melhor_referencia"]].agg(["mean", "std"]).round(4))
    met_cv.columns = ["_".join(c) for c in met_cv.columns]
    salvar_tab(met_cv_ano, PT, "T13a_validacao_por_ano")
    salvar_tab(met_cv.reset_index(), PT, "T13b_validacao_media")
    log(met_cv["rmse_mean"].unstack(0).round(3).to_string())

    teste = pd.concat(preds_teste)
    met = P.tabela_metricas(teste, colunas_pred, ("h",))
    salvar_tab(met, PT, "T14_teste_metricas_continuas")
    salvar_tab(P.tabela_metricas(teste, colunas_pred, ("h", "estacao_alvo")), PT, "T14b_teste_por_estacao")
    quente = teste[teste["y"] >= 34.0]
    salvar_tab(P.tabela_metricas(quente, colunas_pred, ("h",)), PT, "T14c_teste_horas_utci_34")
    ev = P.tabela_eventos_limiares(teste, colunas_pred, LIMIARES_PROTOCOLO)
    salvar_tab(ev, PT, "T15_teste_limiares_protocolo")
    salvar_tab(pd.DataFrame(prob_tab), PT, "T16_teste_probabilidades")
    for nome, cc in curvas_conf.items():
        salvar_tab(cc.assign(h=nome), PT, f"T16b_confiabilidade_34_{nome.replace(' ', '')}")
    cob = teste.groupby("h").apply(lambda g: pd.Series({
        "cobertura_90": ((g["y"] >= g["lo"]) & (g["y"] <= g["hi"])).mean(),
        "largura_media": (g["hi"] - g["lo"]).mean()}))
    salvar_tab(cob.reset_index(), PT, "T17_teste_intervalos")
    salvar_tab(pd.DataFrame(dm_linhas), PT, "T18_teste_diebold_mariano")
    if shap_var:
        salvar_tab(pd.DataFrame(shap_var).sort_values(["h", "media_abs_shap"], ascending=[True, False]),
                   PT, "T19a_shap_variaveis")
        salvar_tab(pd.DataFrame(shap_fam), PT, "T19b_shap_familias")
    teste.to_csv(PT / "previsoes_teste.csv.gz", sep=";", decimal=",", float_format="%.3f")

    # nível-gatilho do dia seguinte a partir das previsões de 24 h (emitidas até as 23h do dia anterior)
    g24 = teste[teste["h"] == 24].copy()
    g24.index = g24.index + pd.Timedelta(hours=24) + pd.Timedelta(hours=C.FUSO_HORARIO_H)
    obs_lv = nivel_gatilho_diario(g24["y"])
    linhas_d, tabelas_d = [], {}
    for c in colunas_pred:
        if c not in g24:
            continue
        prev_lv = nivel_gatilho_diario(g24[c])
        comum = obs_lv.index.intersection(prev_lv.index)
        tab = P.contingencia_multiclasse(obs_lv.loc[comum], prev_lv.loc[comum])
        tabelas_d[c] = tab
        sc = P.escores_multiclasse(tab)
        for k in (2, 3, 4):
            cc_ = P.contingencia(obs_lv.loc[comum] >= k, prev_lv.loc[comum] >= k)
            sc.update({f"POD_{k}+": cc_["POD"], f"FAR_{k}+": cc_["FAR"], f"CSI_{k}+": cc_["CSI"],
                       f"HSS_{k}+": cc_["HSS"], f"n_obs_{k}+": cc_["n_eventos"]})
        linhas_d.append({"modelo": c, **sc})
    dia_seg = pd.DataFrame(linhas_d)
    salvar_tab(dia_seg, PT, "T20_nivel_gatilho_dia_seguinte")
    for c, tab in tabelas_d.items():
        salvar_tab(tab, PT, f"T20b_contingencia_dia_seguinte_{c}", index=True)
    log(dia_seg.round(3).to_string())

    log(met.pivot(index="modelo", columns="h", values="rmse").round(3).to_string())
    log(met.pivot(index="modelo", columns="h", values="skill_vs_melhor_referencia").round(3).to_string())
    resumo["teste_rmse"] = met.pivot(index="modelo", columns="h", values="rmse").round(3).to_dict()
    resumo["teste_mae"] = met.pivot(index="modelo", columns="h", values="mae").round(3).to_dict()
    resumo["teste_skill_melhor_ref"] = met.pivot(index="modelo", columns="h",
                                                 values="skill_vs_melhor_referencia").round(3).to_dict()
    resumo["teste_csi"] = {f"{int(l)}": ev[ev["limiar"] == l].pivot(index="modelo", columns="h", values="CSI")
                           .round(3).to_dict() for l in LIMIARES_PROTOCOLO}
    resumo["probabilidades"] = pd.DataFrame(prob_tab).round(3).to_dict(orient="records")
    resumo["intervalos"] = cob.round(3).to_dict(orient="index")
    resumo["dia_seguinte"] = dia_seg.round(3).to_dict(orient="records")

    # estudo de caso: episódio de Nível 3+ mais longo no período de teste
    if niv is None:
        niv = N.classificar(df, "utci", "t")
    eps = N.maior_sequencia(niv, 3)
    eps_t = eps[pd.to_datetime(eps["inicio"]).dt.year.isin(C.ANOS_TESTE)].sort_values(["nivel_max", "dias"])
    ep = eps_t.iloc[-1]
    ini = pd.Timestamp(ep["inicio"]) - pd.Timedelta(days=2)
    fim = pd.Timestamp(ep["fim"]) + pd.Timedelta(days=2)
    caso = {}
    for h, g in teste.groupby("h"):
        g = g.copy()
        g.index = g.index + pd.Timedelta(hours=h) + pd.Timedelta(hours=C.FUSO_HORARIO_H)
        caso[h] = g.loc[ini:fim + pd.Timedelta(hours=23), ["y", principal, "persistencia", "lo", "hi"]]
    tab_caso = caso[1][["y"]].rename(columns={"y": "observado"})
    for h, g in caso.items():
        tab_caso[f"{principal}_{h}h"] = g[principal]
        tab_caso[f"lo_{h}h"] = g["lo"]
        tab_caso[f"hi_{h}h"] = g["hi"]
    tab_caso.index.name = "datahora_local"
    salvar_tab(tab_caso.reset_index(), PT, "T21_estudo_de_caso_horario")
    salvar_tab(niv.loc[ini:fim].reset_index(), PT, "T21b_estudo_de_caso_niveis")
    resumo["estudo_caso"] = {"inicio": str(ep["inicio"].date() if hasattr(ep["inicio"], "date") else ep["inicio"]),
                             "fim": str(ep["fim"].date() if hasattr(ep["fim"], "date") else ep["fim"]),
                             "dias": int(ep["dias"]), "nivel_max": int(ep["nivel_max"]),
                             "pico_utci": float(ep["pico_utci"])}


def main(etapa="tudo"):
    t0 = time.time()
    base, PT = preparar_saida()
    arq_resumo = base / "resumo.json"
    # cada etapa atualiza só as suas chaves do resumo (a outra etapa é preservada)
    resumo = json.loads(arq_resumo.read_text(encoding="utf-8")) if arq_resumo.exists() else {}
    log = Registro(base / f"log_{etapa}.txt")
    df = niv = None
    if etapa in ("tudo", "clima"):
        df, niv = etapa_clima(base, PT, log, resumo)
        arq_resumo.write_text(json.dumps(resumo, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    if etapa in ("tudo", "previsao"):
        etapa_previsao(base, PT, log, resumo, df, niv)
        arq_resumo.write_text(json.dumps(resumo, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    log(f"Fim em {(time.time() - t0) / 60:.1f} min. Resultados em {base}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapa", choices=["tudo", "clima", "previsao"], default="tudo")
    main(ap.parse_args().etapa)
