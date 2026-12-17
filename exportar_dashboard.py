"""
Exporta os resultados do artigo para o dashboard (docs/), publicado pelo GitHub Pages.

Gera docs/dados/dashboard.js (window.DADOS = {...}) e copia as tabelas CSV para
docs/tabelas/, para download. Rode depois de artigo_taac.py.

Uso:  python exportar_dashboard.py
"""
from __future__ import annotations

import json
import shutil

import numpy as np
import pandas as pd

import config as C

R = C.PASTA_RESULTADOS / "artigo_taac"
T = R / "tabelas"
DOCS = C.RAIZ / "docs"


def ler(nome, **kw):
    return pd.read_csv(T / f"{nome}.csv", sep=";", decimal=",", encoding="utf-8-sig", **kw)


def limpo(x):
    """Converte para tipos JSON, com NaN → None e arredondamento."""
    if isinstance(x, dict):
        return {str(k): limpo(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [limpo(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if not np.isfinite(x) else round(float(x), 4)
    return x


def tabela_registros(df, casas=3):
    return [{k: (round(v, casas) if isinstance(v, float) and np.isfinite(v) else
                 (None if isinstance(v, float) else v)) for k, v in r.items()} for r in df.to_dict("records")]


def main():
    resumo = json.loads((R / "resumo.json").read_text(encoding="utf-8"))
    D = {"resumo": resumo}

    # calendário: um registro por dia classificado
    niv = ler("T04_niveis_diarios", parse_dates=["data"])
    D["calendario"] = {
        "colunas": ["data", "nivel", "nivel_gatilho", "pico_utci", "horas_34", "horas_38", "tmin_noite", "pico_temp"],
        "linhas": [[d.strftime("%Y-%m-%d"), int(n), int(g), round(float(p), 1), int(h34), int(h38),
                    round(float(tn), 1), round(float(pt), 1)]
                   for d, n, g, p, h34, h38, tn, pt in zip(niv["data"], niv["nivel"], niv["nivel_gatilho"],
                                                           niv["pico_utci"], niv["horas_34"], niv["horas_38"],
                                                           niv["tmin_recuperacao"], niv["pico_temp"])],
    }
    D["frequencia"] = tabela_registros(ler("T05_frequencia_niveis").rename(columns={"nivel": "nivel"}))
    D["frequencia_gatilho"] = tabela_registros(ler("T05b_frequencia_nivel_gatilho"))
    D["regras"] = tabela_registros(ler("T06_efeito_das_regras"))
    mes = ler("T07_niveis_por_mes", index_col=0)
    D["niveis_por_mes"] = [{"mes": int(m), **{str(k): round(float(mes.loc[m, str(k)]), 2) for k in range(1, 6)}}
                           for m in mes.index]
    D["mes_hora"] = {}
    for lim in (28, 32, 34, 38):
        tab = ler(f"T02_freq_utci_{lim}_mes_hora", index_col=0)
        D["mes_hora"][str(lim)] = [[round(float(v), 1) for v in tab.loc[m].to_numpy()] for m in tab.index]
    ciclo = ler("T03c_ciclo_diario_medio")
    D["ciclo"] = tabela_registros(ciclo, 2)
    faixas = ler("T03b_faixas_protocolo_total", index_col=0)
    D["faixas_horas"] = [{"faixa": i, "pct": round(float(v), 3)} for i, v in faixas["percentual_horas"].items()]

    ind = ler("T09_indicadores_anuais", index_col=0)
    ind.index.name = "ano"
    D["anual"] = tabela_registros(ind.reset_index(), 3)
    tem = ler("T09b_temporadas_calor", index_col=0)
    tem.index.name = "temporada"
    D["temporadas"] = tabela_registros(tem.reset_index(), 3)
    D["tendencias"] = tabela_registros(ler("T10_tendencias"), 4)
    D["tendencias_temporada"] = tabela_registros(ler("T10b_tendencias_temporada"), 4)
    D["tendencias_90"] = tabela_registros(ler("T10c_tendencias_anos_completude_90"), 4)
    D["episodios"] = tabela_registros(ler("T08_episodios_nivel3_ou_mais"), 2)

    ent = ler("T11_medias_anuais_entradas", index_col=0)
    ent.index.name = "ano"
    D["entradas"] = tabela_registros(ent.reset_index(), 4)
    D["entradas_tend"] = tabela_registros(ler("T11b_tendencias_e_pettitt_entradas"), 4)
    cf = ler("T12_contrafactuais_dias_nivel3", index_col=0)
    cf.index.name = "ano"
    D["contrafactuais"] = tabela_registros(cf.reset_index(), 2)
    cf34 = ler("T12b_contrafactuais_horas_34", index_col=0)
    cf34.index.name = "ano"
    D["contrafactuais_h34"] = tabela_registros(cf34.reset_index(), 1)
    D["contrafactuais_tend"] = tabela_registros(ler("T12c_contrafactuais_tendencias"), 4)

    # previsão (se já rodou)
    if (T / "T14_teste_metricas_continuas.csv").exists():
        D["prev_metricas"] = tabela_registros(ler("T14_teste_metricas_continuas"), 4)
        D["prev_validacao"] = tabela_registros(ler("T13b_validacao_media"), 4)
        D["prev_limiares"] = tabela_registros(ler("T15_teste_limiares_protocolo"), 4)
        D["prev_prob"] = tabela_registros(ler("T16_teste_probabilidades"), 4)
        D["prev_conf"] = {}
        for hh in ("1h", "6h", "24h"):
            p = T / f"T16b_confiabilidade_34_{hh}.csv"
            if p.exists():
                D["prev_conf"][hh] = tabela_registros(ler(f"T16b_confiabilidade_34_{hh}"), 4)
        D["prev_intervalos"] = tabela_registros(ler("T17_teste_intervalos"), 4)
        D["prev_dm"] = tabela_registros(ler("T18_teste_diebold_mariano"), 4)
        D["prev_dia_seguinte"] = tabela_registros(ler("T20_nivel_gatilho_dia_seguinte"), 4)
        D["prev_contingencia"] = {}
        for c in ("persistencia", "climatologia", "elasticnet", "lightgbm", "xgboost"):
            p = T / f"T20b_contingencia_dia_seguinte_{c}.csv"
            if p.exists():
                tab = ler(f"T20b_contingencia_dia_seguinte_{c}", index_col=0)
                D["prev_contingencia"][c] = [[int(v) for v in linha] for linha in tab.to_numpy()]
        if (T / "T19b_shap_familias.csv").exists():
            D["prev_shap"] = tabela_registros(ler("T19b_shap_familias"), 5)
        caso = ler("T21_estudo_de_caso_horario")
        D["caso_horario"] = tabela_registros(caso, 2)
        cn = ler("T21b_estudo_de_caso_niveis")
        D["caso_niveis"] = tabela_registros(cn[["data", "nivel", "nivel_gatilho", "pico_utci", "tmin_recuperacao"]], 2)

    (DOCS / "dados").mkdir(parents=True, exist_ok=True)
    js = "window.DADOS = " + json.dumps(limpo(D), ensure_ascii=False, separators=(",", ":")) + ";\n"
    (DOCS / "dados" / "dashboard.js").write_text(js, encoding="utf-8")
    destino = DOCS / "tabelas"
    destino.mkdir(parents=True, exist_ok=True)
    for f in T.glob("*.csv"):
        shutil.copy(f, destino / f.name)
    print("ok", (DOCS / "dados" / "dashboard.js").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
