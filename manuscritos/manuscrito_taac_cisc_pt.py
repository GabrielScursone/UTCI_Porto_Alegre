"""
Manuscrito em português para a Theoretical and Applied Climatology (padrão Springer):
níveis de calor do protocolo de Porto Alegre aplicados a 25 anos de UTCI horário.

Todos os números do texto saem das tabelas em resultados/artigo_taac/.
Uso:  python manuscritos/manuscrito_taac_cisc_pt.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comum import AQUI, RAIZ, Spec, f, texto_total  # noqa: E402
from referencias import CITA, REF  # noqa: E402

T = RAIZ / "resultados" / "artigo_taac" / "tabelas"
FIG = AQUI / "figuras_taac_pt"
SAIDA = RAIZ / "entrega" / "Manuscrito_TAAC_Niveis_de_Calor_POA_PT.docx"

REF = dict(REF)
REF["Brode2012"] = REF["Brode2012"].replace("Havenith G (2012)", "Havenith G (2012a)")
CITA = dict(CITA)
CITA["Brode2012"] = "Bröde et al. 2012a"

CITADAS = [
    "Seneviratne2021", "Ebi2021", "Gasparrini2015", "McGregor2015", "Casanueva2019", "He2022",
    "Jendritzky2012", "Brode2012", "Blazejczyk2012", "DiNapoli2018", "Pappenberger2015", "Brode2012b",
    "Kantor2011", "DiNapoli2020", "Geirinhas2018", "Bitencourt2020", "Miranda2024", "Vautard2010",
    "McVicar2012", "Zeng2019", "AzorinMolina2014", "PortoAlegre2026", "CISC2026", "Alvares2013",
    "INMET2022", "INMET2026", "Fontana2023", "Long2008", "Zippenfenig2023", "Idso1981", "Unsworth1975",
    "Haurwitz1945", "Crawford1999", "Tartarini2020", "Mann1945", "Kendall1975", "Hamed1998", "Sen1968",
    "Pettitt1979", "Zou2005", "Ke2017", "Chen2016", "Bergmeir2012", "Jolliffe2012", "Roebber2009",
    "Diebold1995", "Harvey1997", "Lundberg2017", "Lundberg2020", "Pedregosa2011", "Hussain2019",
]


def ler(nome, **kw):
    return pd.read_csv(T / f"{nome}.csv", sep=";", decimal=",", encoding="utf-8-sig", **kw)


def fp(x, casas=1):
    """Vírgula decimal e sinal de menos tipográfico."""
    return f(x, casas).replace(".", ",")


def mil(n):
    return f"{int(round(n)):,}".replace(",", ".")


def ptxt(p):
    return "*p* < 0,001" if p < 0.001 else f"*p* = {fp(p, 3)}"


def sen(x, casas=1):
    return ("+" if x > 0 else "") + fp(x, casas)


def data_pt(s):
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
             "outubro", "novembro", "dezembro"]
    d = pd.Timestamp(s)
    dia = "1º" if d.day == 1 else str(d.day)
    return f"{dia} de {meses[d.month - 1]} de {d.year}"


def periodo_pt(a, b):
    """'de 6 de fevereiro a 1º de março de 2016' (ano só no fim quando é o mesmo)."""
    a, b = pd.Timestamp(a), pd.Timestamp(b)
    if a.year == b.year:
        return f"de {data_pt(a).rsplit(' de ', 1)[0]} a {data_pt(b)}"
    return f"de {data_pt(a)} a {data_pt(b)}"


def dia_mes(s):
    return data_pt(s).rsplit(" de ", 1)[0]


def numeros():
    N = {"R": json.loads((T.parent / "resumo.json").read_text(encoding="utf-8"))}
    N["freq"] = ler("T05_frequencia_niveis", index_col=0)
    N["freqg"] = ler("T05b_frequencia_nivel_gatilho", index_col=0)
    N["regras"] = ler("T06_efeito_das_regras")
    N["mes"] = ler("T07_niveis_por_mes", index_col=0)
    N["eps"] = ler("T08_episodios_nivel3_ou_mais")
    N["ind"] = ler("T09_indicadores_anuais", index_col=0)
    N["tend"] = ler("T10_tendencias").set_index("indicador")
    N["tendt"] = ler("T10b_tendencias_temporada").set_index("indicador")
    N["tend90"] = ler("T10c_tendencias_anos_completude_90").set_index("indicador")
    N["ent"] = ler("T11b_tendencias_e_pettitt_entradas").set_index("indicador")
    N["cf"] = ler("T12c_contrafactuais_tendencias")
    N["met"] = ler("T14_teste_metricas_continuas")
    N["est"] = ler("T14b_teste_por_estacao")
    N["quente"] = ler("T14c_teste_horas_utci_34")
    N["cv"] = ler("T13b_validacao_media")
    N["ev"] = ler("T15_teste_limiares_protocolo")
    N["prob"] = ler("T16_teste_probabilidades")
    N["int"] = ler("T17_teste_intervalos")
    N["dm"] = ler("T18_teste_diebold_mariano")
    N["ds"] = ler("T20_nivel_gatilho_dia_seguinte").set_index("modelo")
    N["shap"] = ler("T19b_shap_familias")
    N["caso"] = ler("T21b_estudo_de_caso_niveis", parse_dates=["data"])
    N["f34"] = ler("T02_freq_utci_34_mes_hora", index_col=0)
    N["f38"] = ler("T02_freq_utci_38_mes_hora", index_col=0)
    N["f28"] = ler("T02_freq_utci_28_mes_hora", index_col=0)
    return N


def m(N, modelo, h, col):
    d = N["met"]
    return float(d[(d["modelo"] == modelo) & (d["h"] == h)][col].iloc[0])


def ev(N, modelo, h, lim, col):
    d = N["ev"]
    return float(d[(d["modelo"] == modelo) & (d["h"] == h) & (d["limiar"] == lim)][col].iloc[0])


def pr(N, h, lim, col):
    d = N["prob"]
    return float(d[(d["h"] == h) & (d["limiar"] == lim)][col].iloc[0])


def cfv(N, ind, cen, col):
    d = N["cf"]
    return float(d[(d["indicador"] == ind) & (d["cenario"] == cen)][col].iloc[0])


def nivel_previsto_caso(N):
    """Nível-gatilho previsto (LightGBM, 24 h) nos dias do episódio e o efeito do acúmulo sobre ele."""
    from src import niveis as NV
    from src.cisc import protocolo as PR
    import config as C
    prev = pd.read_csv(T / "previsoes_teste.csv.gz", sep=";", decimal=",", index_col=0, parse_dates=True)
    g = prev[prev["h"] == 24]["lightgbm"].copy()
    g.index = g.index + pd.Timedelta(hours=24 + C.FUSO_HORARIO_H)
    dia = g.index.normalize()
    cont = g.groupby(dia).count()
    lv = g.groupby(dia).apply(lambda x: NV.nivel_gatilho(x.to_numpy()))[cont >= 24]
    caso = N["caso"].set_index("data")
    ep = N["R"]["estudo_caso"]
    dias = caso.loc[ep["inicio"]:ep["fim"]]
    comum = dias.index.intersection(lv.index)
    acertos = int((lv.loc[comum] == dias.loc[comum, "nivel_gatilho"]).sum())
    # acúmulo aplicado à sequência prevista (regras do painel)
    diags = [{"nivel": int(lv.loc[d]), "tipo_n2": None, "tmin_noite": 25.0} for d in comum]
    PR.aplicar_regras_multidiarias(diags)
    n5_prev = sum(1 for d in diags if d["nivel"] == 5)
    n5_obs = int((dias.loc[comum, "nivel"] == 5).sum())
    return {"n": len(comum), "acertos": acertos, "n5_prev": n5_prev, "n5_obs": n5_obs}


def montar():
    N = numeros()
    R = N["R"]
    freq, regras, tend, tendt, tend90, ent = N["freq"], N["regras"], N["tend"], N["tendt"], N["tend90"], N["ent"]
    pct = freq["%"]
    pct_t = freq["%_temporada"]
    n3t = pct_t.loc[[3, 4, 5]].sum()
    n4t = pct_t.loc[[4, 5]].sum()
    n3a = pct.loc[[3, 4, 5]].sum()
    reg = regras.set_index("regra")["dias"]
    r_noite = int(reg.iloc[0])
    r_fria = int(reg.iloc[1])
    r_pers = int(reg.iloc[2])
    r_ac4 = int(reg.iloc[3])
    r_ac5 = int(reg.iloc[4])
    n2_gat = int(N["freqg"].loc[2, "dias"])
    frac_n2_rebaixado = 100 * r_noite / n2_gat
    dias_n5 = int(freq.loc[5, "dias"])
    gat5 = int(N["freqg"].loc[5, "dias"])
    eps = N["eps"]
    eps3 = eps[eps["dias"] >= 3]
    maior = eps.sort_values("dias").iloc[-1]
    t_n3 = tend.loc["dias_nivel_3_ou_mais"]
    anos = N["ind"].index.to_numpy(float)
    v = N["ind"]["dias_nivel_3_ou_mais"].to_numpy(float)
    ini_n3 = np.median(v) + t_n3["sen_por_ano"] * (anos.min() - np.median(anos))
    fim_n3 = np.median(v) + t_n3["sen_por_ano"] * (anos.max() - np.median(anos))
    f34, f38, f28 = N["f34"], N["f38"], N["f28"]
    jan34 = f34.loc[1].astype(float)
    horas50 = [int(h) for h, x in jan34.items() if x >= 50]
    H = [1, 6, 24]
    rm = {h: m(N, "lightgbm", h, "rmse") for h in H}
    sk = {h: 100 * m(N, "lightgbm", h, "skill_vs_melhor_referencia") for h in H}
    cvl = N["cv"][N["cv"]["modelo"] == "lightgbm"].set_index("h")["rmse_mean"]
    est = N["est"][N["est"]["modelo"] == "lightgbm"].set_index(["h", "estacao_alvo"])["rmse"]
    q = N["quente"][N["quente"]["modelo"] == "lightgbm"].set_index("h")["vies"]
    dm = N["dm"]
    p_xgb = dm[dm["comparado_com"] == "xgboost"]["p_valor"].min()
    p_out = dm[dm["comparado_com"] != "xgboost"]["p_valor"].max()
    ds = N["ds"]
    sh = N["shap"].copy()
    sh["pct"] = sh.groupby("h")["valor"].transform(lambda x: 100 * x / x.sum())
    shp = sh.pivot(index="familia", columns="h", values="pct")
    cobert = N["int"].set_index("h")["cobertura_90"]
    caso = N["R"]["estudo_caso"]
    cn = N["caso"].set_index("data").loc[caso["inicio"]:caso["fim"]]
    n5_ini = cn[cn["nivel"] == 5].index.min()
    pico_dia = cn["pico_utci"].idxmax()
    tmin_lo, tmin_hi = cn["tmin_recuperacao"].min(), cn["tmin_recuperacao"].max()
    cprev = nivel_previsto_caso(N)
    tvento = ent.loc["vvel_media_dia"]
    tur = ent.loc["ur_media"]
    tt_ = ent.loc["t_media"]
    trad = ent.loc["rad_w_media_dia"]
    ttmrt = ent.loc["tmrt_media_dia"]
    tcalm = ent.loc["fracao_calmaria_<0,5"]
    cf_vento = cfv(N, "dias_nivel_3_ou_mais", "vento_fixo", "sen_por_decada")
    cf_ur = cfv(N, "dias_nivel_3_ou_mais", "ur_fixa", "sen_por_decada")
    cf_vu = cfv(N, "dias_nivel_3_ou_mais", "vento_e_ur_fixos", "sen_por_decada")
    p_vu = cfv(N, "dias_nivel_3_ou_mais", "vento_e_ur_fixos", "p_mk")
    a = {c: cfv(N, "dias_nivel_3_ou_mais", c, "parcela_atribuida_%") for c in
         ["vento_fixo", "ur_fixa", "vento_e_ur_fixos", "t_fixa", "radiacao_fixa"]}
    a34 = {c: cfv(N, "horas_utci_34", c, "parcela_atribuida_%") for c in
           ["vento_fixo", "ur_fixa", "vento_e_ur_fixos", "t_fixa", "radiacao_fixa"]}
    qc = R["qc"]

    S = Spec(line_numbers=True, size_pt=12, line_spacing=1.5,
             doc_title="Níveis de calor do protocolo de Porto Alegre em 25 anos de UTCI horário")

    # ------------------------------------------------------------------ rosto
    S.plain("Artigo de pesquisa · Coleção temática: Climate Extremes and Urban Resilience: Integrating Physical "
            "Process, Adaptation Strategies, and Socio-Economic Impacts", size=10, after=240)
    S.title("Níveis de calor do protocolo de Porto Alegre, Brasil, em 25 anos de UTCI horário: frequência, "
            "tendências, causas e previsão de curto prazo")
    S.plain("Gabriel Fuscald Scursone^1*^ · [[Nome do coautor]]^2^ · [[Nome do coautor]]^1^", align="left", after=200)
    S.plain("^1^ [[Departamento, Instituição, Cidade, Estado, Brasil]]", align="left", after=0, size=11)
    S.plain("^2^ [[Departamento, Instituição, Cidade, Estado, Brasil]]", align="left", after=200, size=11)
    S.plain("* Autor correspondente: Gabriel Fuscald Scursone, [[e-mail]]", align="left", after=0, size=11)
    S.plain("ORCID: Gabriel Fuscald Scursone [[0000-0000-0000-0000]]; [[ORCID dos coautores]]",
            align="left", after=240, size=11)
    S.h2("Agradecimentos")
    S.plain("Os autores agradecem ao Instituto Nacional de Meteorologia (INMET) por manter e disponibilizar "
            "abertamente os dados da estação A801 e à equipe do Centro de Informação em Saúde e Clima de Porto Alegre "
            "(CISC) pela base horária da estação e pelo código do painel de calor. [[Acrescentar outros agradecimentos "
            "e o nome completo das agências de fomento, se houver.]]")

    # ------------------------------------------------------------------ resumo
    S.pagebreak()
    S.h2("Resumo")
    pod34 = ev(N, "lightgbm", 1, 34, "POD")
    S.p(f"Porto Alegre elaborou em 2026 um protocolo de calor com cinco níveis, definidos pelo Índice Climático "
        f"Térmico Universal (UTCI) e pela duração do calor, mas sem histórico de quantas vezes cada nível teria sido "
        f"emitido. Aplicamos o UTCI e as regras do painel de calor do Centro de Informação em Saúde e Clima (CISC) às "
        f"observações horárias da estação A801 do INMET de 2001 a 2025. O Nível 3 (Alerta) ou acima teria sido emitido "
        f"em {fp(n3a, 0)}% dos dias e em {fp(n3t, 0)}% dos dias de novembro a março. A regra da noite fresca rebaixou "
        f"{fp(frac_n2_rebaixado, 0)}% dos dias de Nível 2, e o Nível 5 veio quase sempre do acúmulo de dias seguidos. Os "
        f"dias em Nível 3 ou acima aumentaram {fp(t_n3['sen_por_decada'])} por década ({ptxt(t_n3['p_mk'])}), sem "
        f"tendência significativa da temperatura máxima do ar; o vento mais fraco e o ar mais úmido explicaram cerca "
        f"de {fp(a['vento_e_ur_fixos'], 0)}% desse aumento. Um modelo LightGBM treinado só com a série da estação "
        f"previu o UTCI com erro típico de {fp(rm[1])}, {fp(rm[6])} e {fp(rm[24])} °C em 1, 6 e 24 h (teste de "
        f"2024–2025) e detectou {fp(100 * pod34, 0)}% das horas com UTCI ≥ 34 °C com 1 h de antecedência. Para o dia "
        f"seguinte, o nível previsto coincidiu com o observado em {fp(100 * ds.loc['lightgbm', 'acerto_exato'], 0)}% "
        f"dos dias, sem ganho sobre a persistência nos níveis altos. Os resultados dão uma linha de base para revisar "
        f"o protocolo e mostram que a ventilação importa para a resiliência ao calor.", indent=False)
    S.plain("**Palavras-chave** UTCI · Sistema de alerta de calor e saúde · Protocolo de calor · Redução do vento · "
            "Tendências · Aprendizado de máquina", after=240)

    # ------------------------------------------------------------------ 1 introdução
    S.h1("1 Introdução")
    S.p("Os extremos de calor ficaram mais frequentes e intensos na maior parte das áreas continentais "
        "(Seneviratne et al. 2021). O calor aumenta a mortalidade e a morbidade, reduz a capacidade de trabalho e "
        "atinge mais idosos, crianças, pessoas com doenças crônicas e quem trabalha ao ar livre (Ebi et al. 2021). Em "
        "13 países, incluindo o Brasil, 7,7% das mortes foram atribuídas a temperaturas fora da faixa ótima "
        "(Gasparrini et al. 2015). Por isso, muitas cidades usam sistemas de alerta de calor e saúde, que transformam "
        "previsões do tempo em níveis de alerta ligados a ações (McGregor et al. 2015). As variáveis que acionam os "
        "alertas precisam ter relação clara com o impacto, e níveis de pré-alerta ajudam a preparar a resposta "
        "(Casanueva et al. 2019). A noite também conta, porque noites quentes aumentam o risco de morte além do calor "
        "do dia (He et al. 2022).")
    S.p("O Índice Climático Térmico Universal (UTCI, do inglês Universal Thermal Climate Index) resume o efeito da "
        "temperatura do ar, da umidade, do vento e da radiação sobre o corpo, com um modelo de termorregulação humana "
        "acoplado a um modelo de vestimenta (Jendritzky et al. 2012; Bröde et al. 2012a), e responde a cada uma dessas "
        "variáveis (Błażejczyk et al. 2012). O índice foi associado à mortalidade ligada ao calor na Europa (Di Napoli "
        "et al. 2018), pode ser previsto com habilidade por modelos globais (Pappenberger et al. 2015) e representou bem "
        "a sensação térmica de pedestres em Curitiba, no Sul do Brasil (Bröde et al. 2012b). Sua entrada mais incerta é "
        "a temperatura radiante média (Tmrt), que resume a radiação solar e de onda longa recebida pelo corpo (Kántor e "
        "Unger 2011; Di Napoli et al. 2020).")
    S.p("No Brasil, as ondas de calor ficaram mais longas e frequentes nas últimas décadas (Geirinhas et al. 2018; "
        "Bitencourt et al. 2020), e o UTCI calculado com reanálise mostra aumento das horas de estresse por calor em toda "
        "a América do Sul desde 1979 (Miranda et al. 2024). Em escala local, porém, o estresse térmico pode mudar mesmo "
        "onde a temperatura do ar muda pouco. A queda da velocidade do vento perto da superfície, observada em muitas "
        "regiões, foi atribuída em parte ao aumento da rugosidade causado pela vegetação e pela urbanização (Vautard et "
        "al. 2010; McVicar et al. 2012), embora a queda global tenha se revertido em parte desde cerca de 2010 (Zeng et "
        "al. 2019). Trocas de instrumento e mudanças no entorno das estações podem produzir sinais parecidos "
        "(Azorin-Molina et al. 2014).")
    S.p("Em 2026, a Prefeitura de Porto Alegre elaborou um protocolo de calor com cinco níveis, de Normalidade a Emergência, definidos "
        "pelo UTCI e pelo número de horas de calor, com regras para a recuperação do corpo durante a noite e para dias "
        "seguidos de calor (Porto Alegre 2026). O Centro de Informação em Saúde e Clima (CISC) calcula esses níveis todos "
        "os dias, com previsões dos modelos ECMWF e GFS, em um painel público (CISC 2026). Um protocolo novo, porém, não "
        "tem histórico. Não se sabe com que frequência cada nível teria sido emitido, em que meses e horas o UTCI passa "
        "dos limiares, quanto cada regra pesa no resultado nem se a frequência dos níveis está mudando. Essas respostas "
        "ajudam a planejar equipes e recursos, a evitar alertas em excesso e a avaliar os limiares.")
    S.p("Este estudo aplica o UTCI e as regras do painel do CISC a 25 anos de observações horárias da principal estação "
        "automática de Porto Alegre para responder a quatro perguntas. (i) Com que frequência cada nível teria sido "
        "emitido entre 2001 e 2025, e quanto cada regra do protocolo pesa nessa frequência? (ii) A frequência dos níveis "
        "mudou? (iii) Quais variáveis meteorológicas explicam essa mudança? (iv) Com que precisão um modelo de "
        "aprendizado de máquina treinado só com a série da estação prevê o UTCI, os limiares do protocolo e o nível do "
        "dia seguinte?")

    # ------------------------------------------------------------------ 2 métodos
    S.h1("2 Dados e métodos")
    S.figure(FIG / "Fig1.png", "Fig. 1", "Etapas do estudo, dos dados da estação aos níveis de calor do protocolo, às "
             "tendências, às causas e à previsão", width_cm=16)
    S.h2("2.1 Área de estudo e dados")
    S.p("Porto Alegre (cerca de 1,3 milhão de habitantes) fica em baixa altitude, na margem leste do Lago Guaíba, e tem "
        "clima subtropical úmido sem estação seca (Cfa; Alvares et al. 2013). A estação automática A801 do INMET fica na "
        "sede do 8º Distrito de Meteorologia, no bairro Jardim Botânico, no mesmo terreno da estação convencional, que "
        "funciona ali desde 1974; a estação automática foi instalada em 22 de setembro de 2000 (INMET 2022). Os "
        "metadados atuais do INMET dão 30,0536° S, 51,1747° O e 41 m de altitude. Até 2018, os arquivos traziam as "
        "mesmas coordenadas arredondadas ao minuto e 47 m, e a partir de 2022 o nome da estação passou a incluir "
        "Jardim Botânico (INMET 2026). Na mudança de 1974, o INMET descreveu o local como uma área aberta e gramada, "
        "afastada de edificações (INMET 2022). Não encontramos registro publicado de mudança no uso do solo no entorno imediato da estação no "
        "período estudado. Na escala metropolitana, a área urbanizada da Região Metropolitana de Porto Alegre cresceu "
        "cerca de 237 km² entre 1990 e 2020, com maior concentração em torno de Porto Alegre e de Canoas (Fontana et "
        "al. 2023).")
    S.p(f"Usamos os dados horários da estação na versão organizada pelo CISC para o Protocolo de Calor, a partir dos "
        f"arquivos do INMET (INMET 2026). A base traz temperatura do ar, ponto de orvalho, umidade relativa, velocidade "
        f"e rajada do vento a 10 m, radiação global, pressão e precipitação de setembro de 2000 a janeiro de 2026. "
        f"Analisamos os anos completos de 2001 a 2025 ({mil(R['horas_total'])} h). Os horários em UTC foram convertidos "
        f"para a hora local padrão (UTC−3), que é a hora legal de Porto Alegre desde 2019, quando acabou o horário de "
        f"verão. A radiação global, registrada como a energia acumulada na hora que termina no horário indicado, foi "
        f"convertida em média horária (W m^−2^), e a posição do Sol foi calculada no meio de cada hora.")
    S.p(f"No controle de qualidade, retiramos valores fora de limites físicos, radiação acima do limite da rede BSRN "
        f"(Long e Shi 2008), ponto de orvalho maior que a temperatura, picos isolados de temperatura e temperatura "
        f"repetida por 8 h ou mais. Saíram {qc['radiacao_acima_limite_BSRN']} h de radiação e "
        f"{qc['temperatura_travada_8h']} h de temperatura. O UTCI pôde ser calculado em "
        f"{fp(100 * R['fracao_utci_valida'])}% das horas.")
    S.h2("2.2 Cálculo do UTCI pelo método do painel do CISC")
    S.p("O UTCI foi calculado com as mesmas funções do painel do CISC (CISC 2026), copiadas sem alteração. A Tmrt "
        "segue o esquema completo do ERA5-HEAT para uma pessoa em pé ao sol, em área aberta (Di Napoli et al. 2020). "
        "Esse esquema soma a radiação solar direta, recebida pela área do corpo projetada na direção do Sol, a radiação "
        "difusa, a radiação refletida pelo solo (albedo de 0,20) e a radiação de onda longa do céu e do solo, com "
        "absortividade de 0,70 e emissividade do corpo de 0,97. A radiação global medida foi separada em direta e "
        "difusa pelo modelo de Razo, Müller e Wittwer, o mesmo usado pelo painel e pelo Open-Meteo, que fornece as "
        "previsões do painel (Zippenfenig 2023). A onda longa do céu usa a emissividade de céu claro de Idso (1981), "
        "corrigida pela fração de nuvens (Unsworth e Monteith 1975). Como a estação não observa nuvens, a fração de céu "
        "coberto foi estimada de dia pela razão entre a radiação medida e a de céu claro (Haurwitz 1945; Crawford e "
        "Duchon 1999) e interpolada à noite. O UTCI vem do polinômio de Bröde et al. (2012a), na implementação de "
        "referência do pythermalcomfort (Tartarini e Schiavon 2020), com o vento a 10 m limitado a 0,5–17 m s^−1^.")
    S.h2("2.3 Níveis de calor do protocolo")
    S.p("Os níveis seguem as regras programadas no painel do CISC, que aplicam o protocolo municipal (Porto Alegre 2026; "
        "CISC 2026) (Tabela 1). Cada hora recebe uma faixa pelo UTCI, e o nível base do dia depende do total de horas, "
        "seguidas ou não, acima de 28, 32, 34, 38 e 46 °C. Depois entram duas regras sobre a noite, avaliada pela "
        "temperatura mínima do ar das 21h do dia às 6h do dia seguinte. Uma noite fresca (mínima abaixo de 20 °C) "
        "rebaixa o Nível 2 para o Nível 1. Uma noite fria (abaixo de 18,5 °C) rebaixa para o Nível 2 um Nível 3 curto, "
        "com no máximo 3 h de UTCI ≥ 34 °C e pico abaixo de 36,5 °C. Por fim, entram as regras entre dias. O Nível 2 "
        "dado só por calor prolongado, com noite amena (20 a 22 °C), só vale a partir do segundo dia seguido. O quarto "
        "dia seguido em Nível 3 ou acima, quando também fica no Nível 3, passa ao Nível 4, e o quarto dia seguido em "
        "Nível 4 ou acima, quando também fica no Nível 4, passa ao Nível 5, desde que o nível não esteja caindo. As "
        "regras de estabilidade da previsão do painel (trava do dia e histerese entre rodadas) não se aplicam a "
        "observações e ficaram de fora. Chamamos de nível-gatilho o nível dado só pelas horas de UTCI, antes das regras "
        "da noite e dos dias seguidos.")
    S.table("Tabela 1", "Níveis de calor do protocolo de Porto Alegre, como programados no painel do CISC e aplicados "
            "neste estudo",
            ["Nível", "Faixa horária do UTCI (°C)", "Gatilho do dia (horas no dia)", "Regras da noite e dos dias seguidos"],
            [["1 Normalidade", "abaixo de 28", "abaixo dos gatilhos do Nível 2",
              "um dia de Nível 2 seguido de noite fresca (< 20 °C) fica no Nível 1"],
             ["2 Atenção", "28 a 34", "≥ 4 h com UTCI ≥ 32 °C ou ≥ 7 h com UTCI ≥ 28 °C",
              "só por calor prolongado com noite de 20 a 22 °C, vale a partir do 2º dia seguido"],
             ["3 Alerta", "34 a 38", "≥ 3 h com UTCI ≥ 34 °C",
              "volta ao Nível 2 com noite < 18,5 °C, até 3 h ≥ 34 °C e pico < 36,5 °C"],
             ["4 Perigo", "38 a 46", "≥ 3 h com UTCI ≥ 38 °C",
              "também no 4º dia seguido em Nível 3 ou acima; não é rebaixado"],
             ["5 Emergência", "46 ou mais", "≥ 2 h com UTCI ≥ 46 °C",
              "também no 4º dia seguido em Nível 4 ou acima; não é rebaixado"]],
            widths=[1.3, 1.2, 2.2, 3.2],
            note="A noite é a temperatura mínima do ar das 21h do dia às 6h do dia seguinte. As horas acima de cada "
                 "limiar não precisam ser seguidas. Fonte: Porto Alegre (2026) e CISC (2026).")
    S.p(f"Para aplicar as regras a dados observados, preenchemos por interpolação linear as lacunas de até 2 h no UTCI e "
        f"na temperatura e classificamos só os dias com as 24 horas. A noite seguinte exigiu pelo menos 7 das 10 horas; "
        f"caso contrário, valeu a madrugada do próprio dia, como no painel. As regras entre dias só ligaram dias "
        f"consecutivos. Assim, foram classificados {mil(R['dias_classificados'])} dos {mil(R['dias_possiveis'])} dias "
        f"({fp(100 * R['dias_classificados'] / R['dias_possiveis'])}%).")
    S.h2("2.4 Indicadores anuais e tendências")
    S.p("Para cada ano, contamos os dias em cada nível e em cada nível ou acima, as horas com UTCI ≥ 28, 32, 34 e 38 °C, "
        "as horas com UTCI abaixo de 9 °C (estresse por frio) e os dias em episódios de 3 ou mais dias seguidos em Nível 3 "
        "ou acima. As falhas foram corrigidas mês a mês. Em cada mês, a fração de dias (ou de horas) com o evento foi "
        "multiplicada pelo número de dias (ou de horas) do mês, e os meses com menos de 70% de dados receberam a fração "
        "média daquele mês nos outros anos. Para a temporada de calor do protocolo (novembro a março), contamos também "
        "as noites quentes (mínima ≥ 22 °C) e as noites frescas (mínima < 20 °C).")
    S.p("As tendências foram testadas pelo teste de Mann–Kendall (Mann 1945; Kendall 1975) e por sua versão para séries "
        "com autocorrelação (Hamed e Rao 1998), e o tamanho da tendência foi dado pelo declive de Sen (Sen 1968), por "
        "década. O teste de Pettitt (1979) procurou um ponto de mudança nas médias anuais das variáveis de entrada do "
        "UTCI. Como os anos de 2001 a 2006 tiveram de 70% a 90% dos dias classificados, repetimos as tendências só com "
        "os anos com pelo menos 90% dos dias (2007–2025).")
    S.h2("2.5 Causas das tendências")
    S.p("Para saber o que explica as tendências, recalculamos o UTCI e os níveis em cenários contrafactuais, nos quais a "
        "média anual de uma variável de entrada ficou fixa no valor médio de 2001–2025, sem mudar sua variação ao longo "
        "do dia e entre os dias. O vento e a radiação foram reescalados por multiplicação, e a temperatura e a umidade "
        "relativa foram deslocadas por soma. A diferença entre a tendência observada e a de cada cenário estima a parte "
        "da tendência ligada às mudanças daquela variável de um ano para outro.")
    S.h2("2.6 Previsão")
    S.p("O alvo foi o UTCI horário com 1, 6 e 24 h de antecedência. Os preditores usaram só informação disponível no "
        "momento da previsão. Entraram os valores atuais e passados do UTCI (1 a 48 h), da temperatura, da umidade, do "
        "vento e da pressão, as tendências de 3 e de 24 h, médias, extremos e somas de 24 h, o último índice de claridade "
        "do dia, o valor na mesma hora do dia anterior, a hora, o dia do ano e a posição do Sol na hora-alvo e a "
        "climatologia suavizada da hora-alvo, calculada em cada rodada só com os anos de treino.")
    S.p("Comparamos três modelos, o ElasticNet (Zou e Hastie 2005), o LightGBM (Ke et al. 2017) e o XGBoost (Chen e "
        "Guestrin 2016), com três referências simples, a persistência (o UTCI no momento da previsão), a persistência "
        "diária (o UTCI na mesma hora do dia anterior) e a climatologia da hora-alvo. Os modelos de árvores usaram "
        "hiperparâmetros fixos, escolhidos antes de olhar o teste (600 árvores, taxa de aprendizado de 0,05 e "
        "subamostragem de 0,8). A validação usou janela crescente, em que os modelos treinados até o ano Y − 1 preveem "
        "o ano Y, para Y de 2018 a 2023 (Bergmeir e Benítez 2012). O teste foi feito uma única vez em 2024–2025, com "
        "modelos treinados em 2001–2023.")
    S.h2("2.7 Verificação e interpretação")
    S.p("Calculamos a raiz do erro quadrático médio (REQM), o erro absoluto médio (EAM), o viés e a habilidade em "
        "relação à melhor das três referências em cada horizonte. Para os limiares horários do protocolo (UTCI ≥ 28, 32, "
        "34 e 38 °C), calculamos a probabilidade de detecção (POD), a razão de falsos alarmes (FAR), o índice crítico de "
        "sucesso (CSI) e o índice de Heidke (HSS) (Jolliffe e Stephenson 2012), mostrados no diagrama de desempenho "
        "(Roebber 2009). Para o nível do dia seguinte, usamos as previsões de 24 h, que ficam prontas para todas as "
        "horas de um dia até as 23h da véspera, e comparamos o nível-gatilho previsto com o observado nos dias com as 24 "
        "horas.")
    S.p("As probabilidades de passar de cada limiar e os intervalos de 90% vieram dos erros do último ano de validação "
        "(2023), separados por hora do dia. Elas foram avaliadas pelo escore de Brier, pela habilidade de Brier (BSS) em "
        "relação à climatologia por mês e hora, pela área sob a curva ROC e por diagramas de confiabilidade. As "
        "diferenças de erro entre modelos foram testadas pelo teste de Diebold–Mariano (Diebold e Mariano 1995), com a "
        "correção de Harvey et al. (1997). As previsões do LightGBM foram interpretadas com valores SHAP (Lundberg e Lee "
        "2017; Lundberg et al. 2020), calculados em 4000 horas de teste por horizonte e agrupados por família de "
        "variáveis.")
    S.h2("2.8 Software e reprodutibilidade")
    S.p("A análise foi feita em Python com pandas, scikit-learn (Pedregosa et al. 2011), LightGBM, XGBoost, SHAP, "
        "pythermalcomfort e pyMannKendall (Hussain e Mahmud 2019). Um script reproduz todas as tabelas e figuras com "
        "semente fixa, e os resultados podem ser explorados em um painel interativo (ver Disponibilidade dos dados). Um "
        "modelo de linguagem de grande porte (Claude, Anthropic) foi usado para ajudar a escrever o código de análise e "
        "o texto; os autores conferiram o código, os resultados e o texto e assumem total responsabilidade pelo "
        "conteúdo. [[Revisar esta frase e ajustá-la ao uso real da ferramenta.]]")

    # ------------------------------------------------------------------ 3 resultados
    S.h1("3 Resultados")
    S.h2("3.1 Quando o UTCI passa dos limiares do protocolo")
    S.p(f"O UTCI ficou em 28 °C ou mais em {fp(R['horas_utci_ge_28_%'])}% das horas, em 34 °C ou mais em "
        f"{fp(R['horas_utci_ge_34_%'])}% e em 38 °C ou mais em {fp(R['horas_utci_ge_38_%'])}% (Fig. 2). A faixa do "
        f"Nível 5 (46 °C ou mais) quase não apareceu (menos de 0,01% das horas). Em janeiro, o UTCI passou de 34 °C em "
        f"{fp(jan34.max(), 0)}% das horas das {int(jan34.idxmax()):02d}h e em pelo menos metade das horas das "
        f"{min(horas50):02d}h às {max(horas50):02d}h. Em julho, essa fração não passou de "
        f"{fp(f34.loc[7].astype(float).max(), 0)}% em nenhuma hora. O limiar de 38 °C foi atingido em até "
        f"{fp(f38.loc[1].astype(float).max(), 0)}% das horas do início da tarde em janeiro e em no máximo "
        f"{fp(np.ceil(f38.loc[5:9].astype(float).max().max()), 0)}% das horas de maio a setembro.")
    S.figure(FIG / "Fig2.png", "Fig. 2", "Porcentagem das horas com UTCI de pelo menos 28 °C (a), 34 °C (b) e 38 °C (c), "
             "por mês e hora local. Estação INMET A801, 2001–2025", width_cm=16)
    S.h2("3.2 Níveis de calor diários")
    S.p(f"Dos {mil(R['dias_classificados'])} dias classificados, {fp(pct.loc[1])}% ficaram no Nível 1, {fp(pct.loc[2])}% "
        f"no Nível 2, {fp(pct.loc[3])}% no Nível 3, {fp(pct.loc[4])}% no Nível 4 e {fp(pct.loc[5])}% no Nível 5 "
        f"(Tabela 2). Na temporada de calor (novembro a março), o Nível 3 ou acima ocorreu em {fp(n3t)}% dos dias e o "
        f"Nível 4 ou acima em {fp(n4t)}%. Em janeiro e fevereiro, só cerca de um dia em cada cinco ficou no Nível 1, "
        f"enquanto de maio a julho mais de 96% dos dias ficaram nesse nível (Fig. 3).")
    S.p(f"A regra da noite fresca foi a que mais mudou os níveis. Ela rebaixou {mil(r_noite)} dias para o Nível 1 "
        f"({fp(100 * r_noite / R['dias_classificados'])}% de todos os dias), ou {fp(frac_n2_rebaixado, 0)}% dos dias que "
        f"o UTCI sozinho colocaria no Nível 2. O acúmulo elevou {r_ac4} dias do Nível 3 para o 4 e {r_ac5} dias do Nível "
        f"4 para o 5. Quase todos os dias em Nível 5 ({r_ac5} de {dias_n5}) vieram do acúmulo, porque o UTCI passou de 46 "
        f"°C por 2 h ou mais em só {gat5} dias. A regra da noite fria rebaixou {r_fria} dias do Nível 3 para o 2, e a "
        f"persistência adiou {r_pers} dias do Nível 2. Houve {len(eps3)} episódios de 3 ou mais dias seguidos em Nível 3 "
        f"ou acima. O mais longo durou {int(maior['dias'])} dias, "
        f"{periodo_pt(maior['inicio'], maior['fim'])}.")
    fg = N["freqg"]
    S.table("Tabela 2", "Frequência dos níveis de calor na estação A801, 2001–2025",
            ["Nível", "Dias", "% de todos os dias", "% de novembro a março", "% pelo nível-gatilho"],
            [[f"{k}", mil(freq.loc[k, 'dias']), fp(freq.loc[k, '%']), fp(freq.loc[k, '%_temporada']),
              fp(fg.loc[k, '%'], 2 if fg.loc[k, '%'] < 0.1 else 1)] for k in range(1, 6)],
            widths=[1.0, 1.0, 1.4, 1.6, 1.6],
            note="Nível-gatilho: nível dado só pelas horas de UTCI, sem as regras da noite e dos dias seguidos. Dias com "
                 "as 24 horas de dados.")
    S.figure(FIG / "Fig3.png", "Fig. 3", "Nível de calor de cada dia de 2001 a 2025 (a) e parcela dos dias em cada nível "
             "por mês (b). Os dias em branco não tinham as 24 horas de dados", width_cm=16)

    S.h2("3.3 Tendências")
    t = tend
    S.p(f"Os dias em Nível 3 ou acima passaram de cerca de {fp(ini_n3, 0)} por ano no início da série para cerca de "
        f"{fp(fim_n3, 0)} no fim, um aumento de {fp(t.loc['dias_nivel_3_ou_mais', 'sen_por_decada'])} dias por década "
        f"({ptxt(t.loc['dias_nivel_3_ou_mais', 'p_mk'])}; Fig. 4 e Tabela 3). O aumento foi maior nos níveis mais altos, "
        f"com {fp(t.loc['dias_nivel_4_ou_mais', 'sen_por_decada'])} dias por década no Nível 4 ou acima "
        f"({ptxt(t.loc['dias_nivel_4_ou_mais', 'p_mk'])}) e {fp(t.loc['dias_nivel_5_ou_mais', 'sen_por_decada'])} no "
        f"Nível 5 ({ptxt(t.loc['dias_nivel_5_ou_mais', 'p_mk'])}). As horas com UTCI ≥ 34 °C aumentaram "
        f"{fp(t.loc['horas_utci_34', 'sen_por_decada'], 0)} por década ({ptxt(t.loc['horas_utci_34', 'p_mk'])}), e as "
        f"horas de estresse por frio diminuíram {fp(-t.loc['horas_utci_frio_9', 'sen_por_decada'], 0)} por década "
        f"({ptxt(t.loc['horas_utci_frio_9', 'p_mk'])}). Já a temperatura máxima diária do ar quase não mudou "
        f"({fp(t.loc['t_max_diaria_media', 'sen_por_decada'], 2)} °C por década; "
        f"{ptxt(t.loc['t_max_diaria_media', 'p_mk'])}).")
    S.p(f"Na temporada de calor, os dias em Nível 3 ou acima aumentaram {fp(tendt.loc['dias_nivel_3_ou_mais', 'sen_por_decada'])} "
        f"por década ({ptxt(tendt.loc['dias_nivel_3_ou_mais', 'p_mk'])}). As noites quentes tenderam a aumentar "
        f"({fp(tendt.loc['noites_quentes_22', 'sen_por_decada'])} por década; "
        f"{ptxt(tendt.loc['noites_quentes_22', 'p_mk'])}), e a mínima média da noite subiu "
        f"{fp(tendt.loc['tmin_noite_media', 'sen_por_decada'], 2)} °C por década (Mann–Kendall "
        f"{ptxt(tendt.loc['tmin_noite_media', 'p_mk'])}; Hamed–Rao {ptxt(tendt.loc['tmin_noite_media', 'p_hamed_rao'])}). "
        f"Com só os anos mais completos (2007–2025), as tendências dos níveis ficaram maiores, por exemplo "
        f"{fp(tend90.loc['dias_nivel_3_ou_mais', 'sen_por_decada'])} dias por década no Nível 3 ou acima "
        f"({ptxt(tend90.loc['dias_nivel_3_ou_mais', 'p_mk'])}), e a temperatura máxima também passou a subir "
        f"({fp(tend90.loc['t_max_diaria_media', 'sen_por_decada'], 2)} °C por década; "
        f"{ptxt(tend90.loc['t_max_diaria_media', 'p_mk'])}). Os dias em episódios de 3 ou mais dias em Nível 3 ou acima "
        f"aumentaram {fp(tend90.loc['dias_em_episodios_n3_3dias', 'sen_por_decada'])} por década nesse período "
        f"({ptxt(tend90.loc['dias_em_episodios_n3_3dias', 'p_mk'])}).")
    linhas = []
    rot = [("dias_nivel_2_ou_mais", "Dias em Nível 2 ou acima", "dias"),
           ("dias_nivel_3_ou_mais", "Dias em Nível 3 ou acima", "dias"),
           ("dias_nivel_4_ou_mais", "Dias em Nível 4 ou acima", "dias"),
           ("dias_nivel_5_ou_mais", "Dias em Nível 5", "dias"),
           ("dias_gatilho_3_ou_mais", "Dias em Nível 3+ pelo nível-gatilho", "dias"),
           ("horas_utci_28", "Horas com UTCI ≥ 28 °C", "h"),
           ("horas_utci_34", "Horas com UTCI ≥ 34 °C", "h"),
           ("horas_utci_38", "Horas com UTCI ≥ 38 °C", "h"),
           ("horas_utci_frio_9", "Horas com UTCI < 9 °C", "h"),
           ("utci_max_diaria_media", "UTCI máximo diário médio (°C)", "°C"),
           ("t_max_diaria_media", "Temperatura máxima diária média (°C)", "°C"),
           ("dias_em_episodios_n3_3dias", "Dias em episódios de 3+ dias em Nível 3+", "dias")]
    for k, nome, un in rot:
        c = 2 if un == "°C" else (0 if un == "h" else 1)
        linhas.append([nome, fp(t.loc[k, "media"], c if un != "dias" else 1), sen(t.loc[k, "sen_por_decada"], c),
                       fp(t.loc[k, "p_mk"], 3), sen(tend90.loc[k, "sen_por_decada"], c), fp(tend90.loc[k, "p_mk"], 3)])
    for k, nome in [("dias_nivel_3_ou_mais", "Nov–mar: dias em Nível 3 ou acima"),
                    ("dias_nivel_4_ou_mais", "Nov–mar: dias em Nível 4 ou acima"),
                    ("noites_quentes_22", "Nov–mar: noites com mínima ≥ 22 °C"),
                    ("noites_frescas_20", "Nov–mar: noites com mínima < 20 °C")]:
        linhas.append([nome, fp(tendt.loc[k, "media"]), sen(tendt.loc[k, "sen_por_decada"]),
                       fp(tendt.loc[k, "p_mk"], 3), "–", "–"])
    S.table("Tabela 3", "Tendências dos indicadores de calor e de frio. Declive de Sen por década e valor *p* do teste "
            "de Mann–Kendall",
            ["Indicador", "Média por ano", "Sen 2001–2025", "*p*", "Sen 2007–2025", "*p*"], linhas,
            widths=[3.2, 1.1, 1.1, 0.8, 1.1, 0.8],
            note="2007–2025: anos com pelo menos 90% dos dias classificados. As linhas da temporada de calor "
                 "(novembro a março) são rotuladas pelo ano em que a temporada termina.")
    S.figure(FIG / "Fig4.png", "Fig. 4", "Dias por ano nos Níveis 2 a 5 (a), dias em Nível 3 ou acima (b) e horas com "
             "UTCI ≥ 34 °C (c). A linha tracejada é a reta de Sen", width_cm=16)

    S.h2("3.4 O que explica as tendências")
    S.p(f"A velocidade média do vento de dia caiu {fp(-tvento['sen_por_decada'], 2)} m s^−1^ por década "
        f"({ptxt(tvento['p_mk'])}), com mudança de patamar depois de {int(tvento['ultimo_antes_mudanca'])}, e a umidade "
        f"relativa média subiu {fp(tur['sen_por_decada'])} ponto percentual por década ({ptxt(tur['p_mk'])}), com "
        f"mudança depois de {int(tur['ultimo_antes_mudanca'])} (Fig. 5). A temperatura média do ar não teve tendência "
        f"({fp(tt_['sen_por_decada'], 2)} °C por década; {ptxt(tt_['p_mk'])}), nem a radiação global diurna "
        f"({fp(trad['sen_por_decada'])} W m^−2^ por década; {ptxt(trad['p_mk'])}). A Tmrt diurna subiu "
        f"{fp(ttmrt['sen_por_decada'], 2)} °C por década ({ptxt(ttmrt['p_mk'])}). A fração de horas de calmaria caiu de "
        f"{fp(100 * tcalm['media_antes'], 0)}% para {fp(100 * tcalm['media_depois'], 0)}% depois de "
        f"{int(tcalm['ultimo_antes_mudanca'])}.")
    S.p(f"Nos contrafactuais, fixar o vento reduziu a tendência dos dias em Nível 3 ou acima de "
        f"{fp(t.loc['dias_nivel_3_ou_mais', 'sen_por_decada'])} para {fp(cf_vento)} dias por década "
        f"({fp(a['vento_fixo'], 0)}% da tendência), e fixar a umidade, para {fp(cf_ur)} ({fp(a['ur_fixa'], 0)}%). Com "
        f"vento e umidade fixos, a tendência caiu para {fp(cf_vu)} dias por década e deixou de ser significativa "
        f"({ptxt(p_vu)}). Essas duas variáveis explicam, portanto, cerca de {fp(a['vento_e_ur_fixos'], 0)}% dela. Fixar a "
        f"temperatura ou a radiação quase não mudou a tendência ({fp(a['t_fixa'], 0)}% e {fp(a['radiacao_fixa'], 0)}%). "
        f"Para as horas com UTCI ≥ 34 °C, vento e umidade juntos explicaram {fp(a34['vento_e_ur_fixos'], 0)}% da "
        f"tendência, e a temperatura, {fp(a34['t_fixa'], 0)}% (Tabela 4).")
    cen = [("observado", "Observado"), ("vento_fixo", "Vento fixo"), ("ur_fixa", "Umidade relativa fixa"),
           ("vento_e_ur_fixos", "Vento e umidade fixos"), ("t_fixa", "Temperatura fixa"),
           ("radiacao_fixa", "Radiação fixa")]
    linhas = []
    for c, nome in cen:
        linhas.append([nome, sen(cfv(N, "dias_nivel_3_ou_mais", c, "sen_por_decada")),
                       fp(cfv(N, "dias_nivel_3_ou_mais", c, "p_mk"), 3),
                       "–" if c == "observado" else fp(cfv(N, "dias_nivel_3_ou_mais", c, "parcela_atribuida_%"), 0),
                       sen(cfv(N, "horas_utci_34", c, "sen_por_decada"), 0),
                       fp(cfv(N, "horas_utci_34", c, "p_mk"), 3),
                       "–" if c == "observado" else fp(cfv(N, "horas_utci_34", c, "parcela_atribuida_%"), 0)])
    S.table("Tabela 4", "Tendências observadas e contrafactuais. Em cada cenário, a média anual da variável indicada "
            "ficou fixa no valor médio de 2001–2025",
            ["Cenário", "Dias em Nível 3+ (Sen, dias/década)", "*p*", "Parte explicada (%)",
             "Horas com UTCI ≥ 34 °C (Sen, h/década)", "*p*", "Parte explicada (%)"], linhas,
            widths=[2.0, 1.3, 0.7, 1.0, 1.3, 0.7, 1.0])
    S.figure(FIG / "Fig5.png", "Fig. 5", "Médias anuais do vento diurno (a), da umidade relativa (b) e da temperatura do "
             "ar (c), com o ponto de mudança de Pettitt (linha pontilhada) e as médias antes e depois (linhas "
             "tracejadas), e dias em Nível 3 ou acima observados e nos cenários contrafactuais (d)", width_cm=16)

    S.h2("3.5 Previsão do UTCI")
    S.p(f"No teste de 2024–2025, o LightGBM teve REQM de {fp(rm[1], 2)}, {fp(rm[6], 2)} e {fp(rm[24], 2)} °C com 1, 6 e "
        f"24 h, perto dos valores da validação ({fp(cvl.loc[1], 2)}, {fp(cvl.loc[6], 2)} e {fp(cvl.loc[24], 2)} °C). "
        f"Isso reduziu o erro quadrático médio da melhor referência simples em {fp(sk[1], 0)}%, {fp(sk[6], 0)}% e "
        f"{fp(sk[24], 0)}% (Tabela 5 e Fig. 6a). O XGBoost teve o mesmo desempenho (teste de Diebold–Mariano, "
        f"*p* ≥ {fp(np.floor(100 * p_xgb) / 100, 2)} nos três horizontes), e os dois foram melhores que o ElasticNet e que todas as referências ({ptxt(p_out)}). Com 24 h, "
        f"o erro foi menor de dezembro a fevereiro ({fp(est.loc[(24, 'DJF')], 2)} °C) do que de junho a agosto "
        f"({fp(est.loc[(24, 'JJA')], 2)} °C). Nas horas mais quentes (UTCI ≥ 34 °C), o modelo subestimou o UTCI, com viés "
        f"de {fp(q.loc[1])}, {fp(q.loc[6])} e {fp(q.loc[24])} °C em 1, 6 e 24 h.")
    ordem = ["persistencia", "persistencia_diaria", "climatologia", "elasticnet", "lightgbm", "xgboost"]
    nome_mod = {"persistencia": "Persistência", "persistencia_diaria": "Persistência diária",
                "climatologia": "Climatologia", "elasticnet": "ElasticNet", "lightgbm": "LightGBM", "xgboost": "XGBoost"}
    linhas = []
    for mo in ordem:
        linhas.append([nome_mod[mo]] + [fp(m(N, mo, h, "rmse"), 2) for h in H] + [fp(m(N, mo, h, "mae"), 2) for h in H]
                      + [fp(100 * m(N, mo, h, "skill_vs_melhor_referencia"), 0) for h in H])
    S.table("Tabela 5", "Erros da previsão do UTCI no teste de 2024–2025",
            ["Modelo", "REQM 1 h", "REQM 6 h", "REQM 24 h", "EAM 1 h", "EAM 6 h", "EAM 24 h",
             "Habilidade 1 h (%)", "Habilidade 6 h (%)", "Habilidade 24 h (%)"], linhas,
            widths=[1.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 1.0, 1.0, 1.0], size_pt=8.5,
            note="REQM e EAM em °C. Habilidade: redução do erro quadrático médio em relação à melhor referência simples "
                 "de cada horizonte (valores negativos indicam piora).")

    S.h2("3.6 Limiares do protocolo e nível do dia seguinte")
    S.p(f"Para UTCI ≥ 34 °C, o CSI do LightGBM foi de {fp(ev(N, 'lightgbm', 1, 34, 'CSI'), 2)}, "
        f"{fp(ev(N, 'lightgbm', 6, 34, 'CSI'), 2)} e {fp(ev(N, 'lightgbm', 24, 34, 'CSI'), 2)} em 1, 6 e 24 h (Tabela 6 "
        f"e Fig. 6b). Em 1 e 6 h, ele superou a persistência ({fp(ev(N, 'persistencia', 1, 34, 'CSI'), 2)} e "
        f"{fp(ev(N, 'persistencia', 6, 34, 'CSI'), 2)}) e a persistência diária "
        f"({fp(ev(N, 'persistencia_diaria', 6, 34, 'CSI'), 2)}), mas em 24 h empatou com a persistência diária. Para "
        f"38 °C, o CSI caiu para {fp(ev(N, 'lightgbm', 1, 38, 'CSI'), 2)}, {fp(ev(N, 'lightgbm', 6, 38, 'CSI'), 2)} e "
        f"{fp(ev(N, 'lightgbm', 24, 38, 'CSI'), 2)}, e em 24 h a persistência diária foi melhor "
        f"({fp(ev(N, 'persistencia_diaria', 24, 38, 'CSI'), 2)}). Para 28 °C, o modelo foi melhor em todos os horizontes "
        f"({fp(ev(N, 'lightgbm', 1, 28, 'CSI'), 2)}, {fp(ev(N, 'lightgbm', 6, 28, 'CSI'), 2)} e "
        f"{fp(ev(N, 'lightgbm', 24, 28, 'CSI'), 2)}). As probabilidades mantiveram habilidade em todos os horizontes. Para "
        f"UTCI ≥ 34 °C, o BSS foi de {fp(pr(N, 1, 34, 'BSS'), 2)}, {fp(pr(N, 6, 34, 'BSS'), 2)} e "
        f"{fp(pr(N, 24, 34, 'BSS'), 2)}, a área sob a curva ROC ficou acima de "
        f"{fp(np.floor(100 * N['prob'][N['prob']['limiar'] == 34]['ROC_AUC'].min()) / 100, 2)}, e as curvas de "
        f"confiabilidade ficaram perto da diagonal (Fig. 7b). Os intervalos de 90% cobriram {fp(100 * cobert.loc[1])}%, "
        f"{fp(100 * cobert.loc[6])}% e {fp(100 * cobert.loc[24])}% das observações.")
    S.p(f"O nível-gatilho do dia seguinte previsto pelo LightGBM coincidiu com o observado em "
        f"{fp(100 * ds.loc['lightgbm', 'acerto_exato'])}% de {int(ds.loc['lightgbm', 'n_dias'])} dias e errou por no máximo "
        f"um nível em {fp(100 * ds.loc['lightgbm', 'acerto_ate_1_nivel'])}% (Fig. 7a). A persistência acertou "
        f"{fp(100 * ds.loc['persistencia', 'acerto_exato'])}%, e a climatologia, "
        f"{fp(100 * ds.loc['climatologia', 'acerto_exato'])}%. O ganho veio dos níveis baixos. Para o Nível 2 ou acima, o "
        f"CSI foi de {fp(ds.loc['lightgbm', 'CSI_2+'], 2)} contra {fp(ds.loc['persistencia', 'CSI_2+'], 2)} da "
        f"persistência, mas para o Nível 3 ou acima ({fp(ds.loc['lightgbm', 'CSI_3+'], 2)} contra "
        f"{fp(ds.loc['persistencia', 'CSI_3+'], 2)}) e para o Nível 4 ou acima ({fp(ds.loc['lightgbm', 'CSI_4+'], 2)} "
        f"contra {fp(ds.loc['persistencia', 'CSI_4+'], 2)}) o modelo não superou a persistência e tendeu a prever um "
        f"nível abaixo do observado.")
    linhas = []
    for mo in ["persistencia", "persistencia_diaria", "climatologia", "elasticnet", "lightgbm", "xgboost"]:
        lin = [nome_mod[mo]] + [fp(ev(N, mo, h, 34, "CSI"), 2) for h in H] + [fp(ev(N, mo, h, 38, "CSI"), 2) for h in H]
        if mo in ds.index and mo != "persistencia_diaria":
            lin += [fp(100 * ds.loc[mo, "acerto_exato"], 0), fp(ds.loc[mo, "HSS_multiclasse"], 2),
                    fp(ds.loc[mo, "CSI_3+"], 2)]
        else:
            lin += ["–", "–", "–"]
        linhas.append(lin)
    S.table("Tabela 6", "Acerto nos limiares horários do protocolo e no nível do dia seguinte, teste de 2024–2025",
            ["Modelo", "CSI ≥ 34 °C 1 h", "6 h", "24 h", "CSI ≥ 38 °C 1 h", "6 h", "24 h",
             "Dia seguinte, acerto (%)", "Dia seguinte, HSS", "Dia seguinte, CSI Nível 3+"], linhas,
            widths=[1.8, 0.9, 0.7, 0.7, 0.9, 0.7, 0.7, 1.0, 1.0, 1.1], size_pt=8.5,
            note="Dia seguinte: nível-gatilho previsto com as previsões de 24 h, prontas até as 23h da véspera. Com 24 h, "
                 "a persistência e a persistência diária são a mesma previsão.")
    S.figure(FIG / "Fig6.png", "Fig. 6", "REQM por horizonte no teste de 2024–2025 (a) e diagrama de desempenho para os "
             "limiares de 28, 34 e 38 °C (b). No diagrama, os símbolos cheios grandes são 1 h, os cheios pequenos 6 h e "
             "os vazios 24 h; as curvas cinza marcam o CSI e as linhas pontilhadas o viés de frequência", width_cm=16)
    S.figure(FIG / "Fig7.png", "Fig. 7", "Nível-gatilho do dia seguinte previsto pelo LightGBM com 24 h e observado (a; "
             "número de dias e porcentagem da linha) e diagrama de confiabilidade da probabilidade de UTCI ≥ 34 °C (b)",
             width_cm=16)

    S.h2("3.7 Interpretação dos modelos e estudo de caso")
    fam = lambda nome, h: fp(shp.loc[nome, h], 0)  # noqa: E731
    S.p(f"Com 1 h, o UTCI atual e seus valores passados responderam por {fam('Histórico do UTCI', 1)}% da importância do "
        f"LightGBM (Fig. 8). Com 6 h, dominaram a climatologia da hora-alvo ({fam('Climatologia (hora-alvo)', 6)}%), o "
        f"histórico do UTCI ({fam('Histórico do UTCI', 6)}%) e a umidade ({fam('Umidade', 6)}%). Com 24 h, o histórico do "
        f"UTCI ({fam('Histórico do UTCI', 24)}%) e a climatologia ({fam('Climatologia (hora-alvo)', 24)}%) continuaram à "
        f"frente, e a pressão ganhou peso ({fam('Pressão', 24)}%), o que indica que o modelo usa a mudança de pressão como "
        f"sinal de mudança do tempo.")
    S.figure(FIG / "Fig8.png", "Fig. 8", "Parcela da média dos valores absolutos de SHAP do LightGBM por família de "
             "variáveis e horizonte, teste de 2024–2025", width_cm=16)
    S.p(f"O episódio mais longo e intenso do teste durou {caso['dias']} dias, "
        f"{periodo_pt(caso['inicio'], caso['fim'])} (Fig. 9). As mínimas da noite ficaram entre {fp(tmin_lo, 0)} e {fp(tmin_hi, 0)} °C, e o "
        f"acúmulo levou ao Nível 5 de {dia_mes(n5_ini)} até o fim do episódio, com UTCI máximo de "
        f"{fp(caso['pico_utci'])} °C em {dia_mes(pico_dia)}. O LightGBM com 6 h acompanhou o ciclo diário, mas "
        f"subestimou os picos mais altos. Com 24 h, o nível-gatilho previsto coincidiu com o observado em "
        f"{cprev['acertos']} de {cprev['n']} dias. Aplicado à sequência prevista, o acúmulo daria o Nível 5 em "
        f"{cprev['n5_prev']} dias, contra {cprev['n5_obs']} observados.")
    S.figure(FIG / "Fig9.png", "Fig. 9", f"UTCI horário observado e previsto pelo LightGBM com 6 e 24 h, com o intervalo "
             f"de 90% da previsão de 24 h, "
             f"{periodo_pt(cn.index.min() - pd.Timedelta(days=2), cn.index.max() + pd.Timedelta(days=2))}. As faixas de fundo marcam os limiares horários do "
             f"protocolo. Embaixo, o nível do protocolo observado e o nível-gatilho previsto com 24 h", width_cm=16)

    # ------------------------------------------------------------------ 4 discussão
    S.h1("4 Discussão")
    S.h2("4.1 O que o histórico diz sobre o protocolo")
    S.p(f"Se o protocolo existisse desde 2001, a estação A801 teria levado ao Nível 3 ou acima em mais da metade dos dias "
        f"de novembro a março. Esse número é alto porque o UTCI do protocolo representa uma pessoa ao sol, e nas tardes "
        f"claras de verão a radiação leva o UTCI acima de 34 °C por várias horas. Para quem trabalha ao sol, a frequência "
        f"reflete uma carga real, e as medidas do Nível 3, como pausas e evitar o sol das 10h às 16h, passam a ser rotina "
        f"de verão. Para a comunicação com a população, alertas tão frequentes podem perder força. O próprio protocolo "
        f"relaciona eventos de calor, definidos pelo UTCI médio diário acima do percentil 90, às mortes semanais (Porto "
        f"Alegre 2026). Comparar os níveis diários reconstruídos aqui com desfechos de saúde é o passo natural para "
        f"calibrar os limiares e decidir quais níveis devem chegar à população e quais devem orientar só o trabalho e os "
        f"serviços.")
    S.p(f"As regras de duração e de noite mudam muito o resultado. A regra da noite fresca retira cerca de "
        f"{fp(frac_n2_rebaixado, 0)}% dos dias de Nível 2, o que faz sentido fisiológico, porque uma noite fresca permite "
        f"recuperar o corpo, e noites quentes aumentam o risco (He et al. 2022). Como a mínima da noite na temporada de "
        f"calor está subindo, essa regra deve rebaixar menos dias no futuro. Já o Nível 5 depende quase só do acúmulo, "
        f"porque o UTCI de 46 °C por 2 h quase não ocorreu em 25 anos. Na prática, o Nível 5 de Porto Alegre é um nível "
        f"de duração, emitido depois de vários dias seguidos de calor muito forte, como em fevereiro e março de 2025.")
    S.h2("4.2 Por que os dias de alerta aumentaram")
    S.p("O principal resultado físico é que os dias de alerta aumentaram sem aumento significativo da temperatura do ar "
        "em 2001–2025, e que a maior parte desse aumento veio do vento mais fraco e do ar mais úmido. Vento mais fraco "
        "reduz a perda de calor do corpo por convecção e evaporação, e umidade mais alta reduz a evaporação do suor, de "
        "modo que a mesma temperatura fica mais pesada para o corpo (Jendritzky et al. 2012; Błażejczyk et al. 2012). Um "
        "alerta baseado só na temperatura do ar não perceberia essa mudança. Nos anos mais completos (2007–2025), a "
        "temperatura máxima também subiu, o que sugere que o aquecimento do ar pode passar a somar ao efeito do vento e "
        "da umidade.")
    S.p("A queda do vento tem duas explicações possíveis. A primeira é uma mudança real no entorno. O crescimento da "
        "vegetação e a urbanização aumentam a rugosidade da superfície e reduzem o vento perto do solo (Vautard et al. "
        "2010; McVicar et al. 2012), e a estação fica em um bairro arborizado de uma região metropolitana que se "
        "urbanizou nas últimas décadas (Fontana et al. 2023). Como a queda global do vento se reverteu em parte depois de "
        "2010 (Zeng et al. 2019) e a queda nesta estação continuou, as causas parecem locais. A segunda explicação é "
        "instrumental. Trocas de sensor, recalibração ou mudanças no mastro podem deslocar séries de vento "
        "(Azorin-Molina et al. 2014). A queda brusca das horas de calmaria depois de 2018, perto da atualização dos "
        "metadados da estação em 2019, é mais típica de troca de sensor do que de um sinal climático. Para separar as "
        "duas explicações, são necessários o histórico de manutenção da estação e a comparação com estações vizinhas ou "
        "com reanálise. Até lá, a tendência deve ser lida como a do estresse térmico medido neste local. Em qualquer "
        "caso, o resultado mostra que a ventilação controla boa parte do estresse térmico ao ar livre em uma cidade "
        "subtropical úmida, e que as séries de vento precisam ser homogeneizadas antes de divulgar tendências do UTCI.")
    S.h2("4.3 Previsão para uso no protocolo")
    S.p("O modelo treinado com a série da estação é útil para as próximas horas. Com 1 h, ele detectou bem as horas acima "
        "de 34 e de 38 °C, e com 6 h ainda superou as referências no limiar de 34 °C. Isso serve à decisão do dia corrente. O "
        "painel do CISC só eleva o nível de hoje se ainda houver horas críticas pela frente (CISC 2026), e uma previsão "
        "da estação para as próximas horas pode confirmar se a tarde vai passar dos limiares. Para o dia seguinte, o "
        "modelo não superou a persistência nos níveis altos, porque a estação não tem informação sobre a mudança do "
        "tempo. Para esse horizonte, a previsão numérica, que o painel já usa, continua necessária, e o modelo da "
        "estação pode servir para corrigir localmente essa previsão. As probabilidades mantiveram habilidade e "
        "confiabilidade em 24 h e devem ser preferidas às previsões pontuais para os limiares altos, como também se viu "
        "em previsões globais do UTCI (Pappenberger et al. 2015).")
    S.h2("4.4 Limitações")
    S.p("O estudo usa uma estação, em local aberto e arborizado, e não representa o centro denso da cidade, onde o "
        "estresse térmico deve ser maior. A Tmrt foi calculada para uma pessoa ao sol, por isso os valores à sombra "
        "seriam menores. A nebulosidade foi estimada pela radiação e interpolada à noite, o que afeta a onda longa "
        "noturna. Os contrafactuais tratam as variáveis como independentes, o que é uma aproximação para um índice não "
        "linear. A classificação observada não inclui as regras de estabilidade da previsão, e a verificação do dia "
        "seguinte usou só o nível-gatilho. Por fim, o teste cobre dois anos, e os primeiros anos da série têm mais "
        "falhas, o que motivou a análise de sensibilidade com 2007–2025.")

    # ------------------------------------------------------------------ 5 conclusões
    S.h1("5 Conclusões")
    S.p(f"Se o protocolo de calor de Porto Alegre existisse desde 2001, a estação A801 teria levado ao Nível 3 ou acima "
        f"em cerca de {fp(n3t, 0)}% dos dias de novembro a março, e esses dias aumentaram cerca de "
        f"{fp(t.loc['dias_nivel_3_ou_mais', 'sen_por_decada'])} por década. A temperatura do ar quase não mudou, e o "
        f"aumento veio sobretudo do vento mais fraco e do ar mais úmido. A regra da noite fresca e o acúmulo de dias "
        f"seguidos são as regras que mais mudam os níveis, e o Nível 5 depende quase só do acúmulo. Um modelo treinado "
        f"com a série da estação previu bem o UTCI e os limiares do protocolo nas próximas horas, mas para o dia seguinte "
        f"não superou a persistência nos níveis altos, o que reforça o uso da previsão numérica do painel. Esses "
        f"resultados dão uma linha de base para revisar os limiares do protocolo e mostram que a ventilação e a "
        f"qualidade das séries de vento importam para a resiliência ao calor.")

    # ------------------------------------------------------------------ declarações
    S.h1("Declarações")
    S.plain("**Financiamento** [[Descrever o financiamento com o número dos processos ou declarar que os autores não "
            "receberam apoio de nenhuma organização para o trabalho submetido.]]")
    S.plain("**Conflito de interesses** Os autores não têm interesses financeiros ou não financeiros relevantes a "
            "declarar.")
    S.plain("**Contribuição dos autores** [[Exemplo no padrão CRediT. Conceituação, G.F.S. e ...; Metodologia, G.F.S.; "
            "Software, G.F.S.; Análise formal, G.F.S.; Curadoria de dados, ...; Redação do rascunho original, G.F.S.; "
            "Revisão e edição, todos os autores.]] Todos os autores leram e aprovaram a versão final.")
    S.plain("**Disponibilidade dos dados** Os dados horários da estação A801 estão disponíveis no portal de dados "
            "históricos do INMET (https://portal.inmet.gov.br/dadoshistoricos). A série horária de UTCI e Tmrt calculada "
            "neste estudo, os níveis de cada dia e todas as tabelas de resultados estão em "
            "https://github.com/GabrielScursone/UTCI_Porto_Alegre ([[DOI no Zenodo]]) e podem ser explorados no painel "
            "interativo https://gabrielscursone.github.io/UTCI_Porto_Alegre/.")
    S.plain("**Disponibilidade do código** O código em Python que reproduz todas as tabelas e figuras está em "
            "https://github.com/GabrielScursone/UTCI_Porto_Alegre. As funções de UTCI e de níveis de calor são as do painel do CISC "
            "(https://github.com/ciscpoa/Painel_Sensacao_Termica_POA).")
    S.plain("**Aprovação ética** Não se aplica. O estudo usa apenas dados meteorológicos públicos.")

    # ------------------------------------------------------------------ referências
    S.h1("Referências")
    refs = [REF[k].replace("Accessed [[date of download]]", "Accessed [[data do download]]") for k in CITADAS]
    S.refs(refs)
    return S, N


def conferir(S):
    """Confere citações no texto x lista e caracteres proibidos."""
    txt = texto_total(S)
    corpo = txt.split("Referências")[0]
    faltando = [k for k in CITADAS if CITA[k].replace(" and ", " e ").split(" 20")[0].split(" 19")[0] not in corpo]
    proib = [c for c in ["—"] if c in txt]
    return faltando, proib


if __name__ == "__main__":
    S, N = montar()
    faltando, proib = conferir(S)
    if faltando:
        print("ATENÇÃO, citadas na lista mas não achadas no texto:", faltando)
    if proib:
        raise SystemExit(f"Texto com caractere proibido: {proib}")
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    S.build(SAIDA)
    print("ok", SAIDA)
