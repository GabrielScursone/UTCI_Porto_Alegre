"""
Níveis de calor do Protocolo de Calor de Porto Alegre aplicados à série observada.

A classificação usa as funções do painel do CISC sem alterações
(src/cisc/protocolo.py, cópia de calor/protocolo.py do repositório
ciscpoa/Painel_Sensacao_Termica_POA, commit 2fa6ba06):

- avaliar_dia: nível base do dia (00h–23h) pelas horas com UTCI acima de
  28, 32, 34, 38 e 46 °C, com a recuperação noturna pela temperatura mínima
  do ar da noite seguinte (21h do dia até 06h do dia seguinte);
- aplicar_regras_multidiarias: persistência do Nível 2 prolongado com noite
  amena e acúmulo (Nível 3 → 4 e Nível 4 → 5 no 4º dia seguido).

As regras de estabilidade operacional do painel (trava diária, histerese
entre rodadas de previsão) não se aplicam a dados observados e ficam de fora.

Diferenças necessárias para usar dados observados
- Hora local fixa UTC−3 (o Brasil não tem horário de verão desde 2019; assim,
  todos os anos seguem a mesma regra do protocolo atual).
- Lacunas de até 2 h na UTCI e na temperatura são preenchidas por
  interpolação linear; só são classificados os dias com as 24 horas.
- A noite seguinte precisa de pelo menos 7 das 10 horas (21h a 06h);
  caso contrário, vale a madrugada (00h–06h) do próprio dia, como no painel.
- As regras entre dias só ligam dias consecutivos; uma falha interrompe a
  sequência.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import config as C
from src.cisc import protocolo as PR

LIMIARES_HORARIOS = [28.0, 32.0, 34.0, 38.0, 46.0]
NOMES_NIVEIS = {1: "Nível 1", 2: "Nível 2", 3: "Nível 3", 4: "Nível 4", 5: "Nível 5"}
CORES_NIVEIS = {n: PR.NIVEIS[n]["cor_fg"] for n in PR.NIVEIS}
FUNDOS_NIVEIS = {n: PR.NIVEIS[n]["cor_bg"] for n in PR.NIVEIS}


def preencher_lacunas_curtas(s: pd.Series, max_h: int = 2) -> pd.Series:
    """Interpola só as lacunas com até max_h horas seguidas."""
    falta = s.isna()
    grupo = (falta != falta.shift()).cumsum()
    tamanho = falta.groupby(grupo).transform("sum")
    cheio = s.interpolate(limit_area="inside")
    return s.where(~(falta & (tamanho <= max_h)), cheio)


def serie_local(df: pd.DataFrame, col_utci="utci", col_t="t") -> pd.DataFrame:
    """Série horária em hora local fixa (UTC−3) com lacunas curtas preenchidas."""
    u = preencher_lacunas_curtas(df[col_utci])
    t = preencher_lacunas_curtas(df[col_t])
    loc = df.index + pd.Timedelta(hours=C.FUSO_HORARIO_H)
    return pd.DataFrame({"time": loc, "UTCI_MME": u.to_numpy(float), "T2M_MME": t.to_numpy(float),
                         "WBGT_MME": np.nan}, index=df.index)


def minimas_noite_seguinte(h: pd.DataFrame, min_horas: int = 7) -> dict:
    """Temperatura mínima das 21h de D às 06h de D+1 (pelo menos min_horas válidas)."""
    t = pd.Series(h["T2M_MME"].to_numpy(), index=pd.DatetimeIndex(h["time"]))
    # janela que termina às 06h de D+1: desloca 21h → 00h do "dia da noite"
    chave = (t.index - pd.Timedelta(hours=21)).normalize()
    hora = t.index.hour
    na_janela = (hora >= 21) | (hora <= 6)
    tt = t[na_janela]
    ch = chave[na_janela]
    g = tt.groupby(ch)
    mn, n = g.min(), g.count()
    mn = mn[n >= min_horas]
    return {d.strftime("%Y-%m-%d"): float(v) for d, v in mn.items()}


def nivel_gatilho(utci_dia: np.ndarray) -> int:
    """Nível só pelas horas de UTCI no dia, sem as regras de noite e de dias seguidos."""
    u = np.asarray(utci_dia, float)
    if np.sum(u >= 46) >= 2:
        return 5
    if np.sum(u >= 38) >= 3:
        return 4
    if np.sum(u >= 34) >= 3:
        return 3
    if np.sum(u >= 32) >= 4 or np.sum(u >= 28) >= 7:
        return 2
    return 1


def classificar(df: pd.DataFrame, col_utci="utci", col_t="t") -> pd.DataFrame:
    """Uma linha por dia local com 24 h válidas: nível final e diagnósticos do painel."""
    h = serie_local(df, col_utci, col_t)
    h["_data_iso"] = pd.DatetimeIndex(h["time"]).strftime("%Y-%m-%d")
    noites = minimas_noite_seguinte(h)
    diags = []
    for data_iso, sub in h.groupby("_data_iso", sort=True):
        sub = sub.dropna(subset=["UTCI_MME", "T2M_MME"])
        if len(sub) < 24:
            continue
        d = PR.avaliar_dia(sub, tmin_noite_seguinte=noites.get(data_iso))
        d["data"] = data_iso
        d["nivel_base"] = int(d["nivel"])
        d["nivel_gatilho"] = nivel_gatilho(sub["UTCI_MME"].to_numpy())
        diags.append(d)

    # regras entre dias só em blocos de dias consecutivos
    datas = pd.to_datetime([d["data"] for d in diags])
    quebra = np.r_[True, np.diff(datas.values).astype("timedelta64[D]").astype(int) != 1]
    bloco = np.cumsum(quebra)
    for b in np.unique(bloco):
        idx = np.where(bloco == b)[0]
        PR.aplicar_regras_multidiarias([diags[i] for i in idx])

    linhas = []
    for d in diags:
        linhas.append({
            "data": pd.Timestamp(d["data"]), "nivel": int(d["nivel"]), "nivel_base": d["nivel_base"],
            "nivel_pre_acumulo": int(d.get("nivel_pre_acumulo", d["nivel"])),
            "nivel_gatilho": d["nivel_gatilho"], "tipo_n2": d.get("tipo_n2"),
            "pico_utci": d["pico_utci"], "pico_temp": d["pico_temp"],
            "tmin_recuperacao": d["tmin_recuperacao"], "noite_seguinte_valida": d["noite_seguinte_valida"],
            "horas_28": d["horas_n2"], "horas_32": d["horas_32"], "horas_34": d["horas_n3"],
            "horas_38": d["horas_n4"], "horas_46": d["horas_n5"],
            "janela_ini": d.get("janela_ini"), "janela_fim": d.get("janela_fim"), "gatilho": d["gatilho"],
        })
    out = pd.DataFrame(linhas).set_index("data")
    out["ano"] = out.index.year
    out["mes"] = out.index.month
    # temporada de calor do protocolo: novembro a março (rotulada pelo ano em que termina)
    out["temporada"] = np.where(out["mes"] >= 11, out["ano"] + 1, out["ano"])
    out.loc[~out["mes"].isin([11, 12, 1, 2, 3]), "temporada"] = np.nan
    return out


def efeito_das_regras(niv: pd.DataFrame) -> pd.DataFrame:
    """Quantos dias cada regra alterou em relação ao nível dado só pela UTCI."""
    n = len(niv)
    linhas = [
        ("Nível 2 pela UTCI rebaixado a 1 pela noite fresca (< 20 °C)",
         int(((niv["nivel_gatilho"] == 2) & (niv["nivel_base"] == 1)).sum())),
        ("Nível 3 pela UTCI rebaixado a 2 pela noite fria (< 18,5 °C)",
         int(((niv["nivel_gatilho"] == 3) & (niv["nivel_base"] == 2)).sum())),
        ("Nível 2 com noite amena adiado (1º dia)",
         int(((niv["nivel_base"] == 2) & (niv["nivel_pre_acumulo"] == 1)).sum())),
        ("Nível 3 elevado a 4 por acúmulo",
         int(((niv["nivel_pre_acumulo"] == 3) & (niv["nivel"] == 4)).sum())),
        ("Nível 4 elevado a 5 por acúmulo",
         int(((niv["nivel_pre_acumulo"] == 4) & (niv["nivel"] == 5)).sum())),
    ]
    t = pd.DataFrame(linhas, columns=["regra", "dias"])
    t["%_dos_dias"] = 100 * t["dias"] / n
    return t


def tabela_frequencia(niv: pd.DataFrame, coluna="nivel") -> pd.DataFrame:
    """Dias e % por nível, no ano todo e na temporada de calor (nov–mar)."""
    tot = niv[coluna].value_counts().reindex(range(1, 6), fill_value=0)
    tem = niv.loc[niv["temporada"].notna(), coluna].value_counts().reindex(range(1, 6), fill_value=0)
    return pd.DataFrame({"dias": tot, "%": 100 * tot / tot.sum(),
                         "dias_temporada": tem, "%_temporada": 100 * tem / tem.sum()})


def _anual_normalizado(evento: pd.Series, anos, min_frac_mes: float = 0.70):
    """
    Dias por ano com o evento, corrigidos pelas falhas mês a mês:
    em cada mês, (dias com evento / dias válidos) x dias do mês. Meses com
    menos de min_frac_mes de dias válidos recebem a fração média daquele mês
    nos demais anos (mesma regra usada para as horas).
    """
    import calendar
    d = pd.DataFrame({"ev": evento.astype(float), "ano": evento.index.year, "mes": evento.index.month})
    m = d.groupby(["ano", "mes"]).agg(n_ev=("ev", "sum"), n_ok=("ev", "size")).reset_index()
    grade = pd.MultiIndex.from_product([list(anos), range(1, 13)], names=["ano", "mes"]).to_frame(index=False)
    m = grade.merge(m, on=["ano", "mes"], how="left").fillna({"n_ev": 0, "n_ok": 0})
    m["dias_mes"] = [calendar.monthrange(int(a), int(b))[1] for a, b in zip(m["ano"], m["mes"])]
    m["frac"] = np.where(m["n_ok"] > 0, m["n_ev"] / m["n_ok"].replace(0, np.nan), np.nan)
    valido = m["n_ok"] / m["dias_mes"] >= min_frac_mes
    clim = m[valido].groupby("mes")["frac"].mean()
    m.loc[~valido, "frac"] = m.loc[~valido, "mes"].map(clim)
    m["dias_est"] = m["frac"] * m["dias_mes"]
    a = m.groupby("ano").agg(dias=("dias_est", "sum"), meses_preenchidos=("frac", lambda x: 0))
    a["meses_preenchidos"] = (~valido).groupby(m["ano"]).sum()
    return a


def dias_por_ano(niv: pd.DataFrame, anos) -> pd.DataFrame:
    """Dias por ano em cada nível e acima de cada nível, corrigidos mês a mês pelas falhas."""
    import calendar
    out = pd.DataFrame(index=pd.Index(list(anos), name="ano"))
    n_ok = niv.groupby("ano").size().reindex(out.index)
    dias_ano = pd.Series({a: 366 if calendar.isleap(a) else 365 for a in out.index})
    out["dias_validos"] = n_ok
    out["completude_dias"] = n_ok / dias_ano
    out["meses_preenchidos"] = _anual_normalizado(niv["nivel"] >= 1, anos)["meses_preenchidos"]
    for k in range(1, 6):
        out[f"dias_nivel_{k}"] = _anual_normalizado(niv["nivel"] == k, anos)["dias"]
    for k in range(2, 6):
        out[f"dias_nivel_{k}_ou_mais"] = _anual_normalizado(niv["nivel"] >= k, anos)["dias"]
    for k in range(2, 5):
        out[f"dias_gatilho_{k}_ou_mais"] = _anual_normalizado(niv["nivel_gatilho"] >= k, anos)["dias"]
    return out


def maior_sequencia(niv: pd.DataFrame, minimo: int = 3) -> pd.DataFrame:
    """Sequências de dias seguidos com nível ≥ minimo (episódios)."""
    s = (niv["nivel"] >= minimo)
    datas = niv.index
    eps = []
    ini = None
    ant = None
    for d, v in zip(datas, s):
        consecutivo = ant is not None and (d - ant).days == 1
        if v and ini is not None and consecutivo:
            pass
        elif v:
            if ini is not None:
                eps.append((ini, ant))
            ini = d
        else:
            if ini is not None:
                eps.append((ini, ant))
            ini = None
        ant = d
    if ini is not None:
        eps.append((ini, ant))
    linhas = []
    for a, b in eps:
        bloco = niv.loc[a:b]
        linhas.append({"inicio": a, "fim": b, "dias": len(bloco), "nivel_max": int(bloco["nivel"].max()),
                       "pico_utci": float(bloco["pico_utci"].max())})
    return pd.DataFrame(linhas)
