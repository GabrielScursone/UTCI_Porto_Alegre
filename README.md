# Níveis de calor em Porto Alegre, 2001–2025

Código, resultados e painel interativo do artigo **"Níveis de calor do protocolo de Porto Alegre, Brasil, em 25 anos de UTCI horário: frequência, tendências, causas e previsão de curto prazo"**, preparado para a coleção *Climate Extremes and Urban Resilience* da revista *Theoretical and Applied Climatology*.

**Painel com todos os resultados:** https://gabrielscursone.github.io/UTCI_Porto_Alegre/

O estudo aplica o UTCI e os níveis de calor do Protocolo de Calor de Porto Alegre, com o mesmo código do [Painel de Sensação Térmica do CISC](https://github.com/ciscpoa/Painel_Sensacao_Termica_POA), a 25 anos de dados horários da estação automática A801 do INMET (Porto Alegre, Jardim Botânico).

## Principais resultados

- Com as regras do protocolo, 28% dos dias de 2001 a 2025 teriam ficado no Nível 3 (Alerta) ou acima, e 55% dos dias de novembro a março.
- A regra da noite fresca rebaixou 77% dos dias que o UTCI sozinho colocaria no Nível 2, e o Nível 5 veio quase sempre do acúmulo de dias seguidos.
- Os dias em Nível 3 ou acima aumentaram 6,5 por década (p = 0,005), sem tendência significativa da temperatura máxima do ar.
- O vento mais fraco e o ar mais úmido explicam cerca de 61% desse aumento (cenários contrafactuais).
- O LightGBM treinado só com a série da estação previu o UTCI com REQM de 1,3, 2,5 e 3,4 °C em 1, 6 e 24 h (teste 2024–2025).

## Pastas

| Pasta ou arquivo | Conteúdo |
|---|---|
| `artigo_taac.py` | Análise completa: dados, UTCI, níveis, tendências, causas e previsão |
| `figuras_taac.py` | Figuras do manuscrito (`pt` para revisão, `en` para submissão) |
| `exportar_dashboard.py` | Gera os dados do painel em `docs/dados/` |
| `src/conforto_cisc.py` | UTCI e Tmrt da estação pelo método do painel do CISC |
| `src/niveis.py` | Níveis de calor diários com as regras do painel |
| `src/cisc/` | Cópia sem alterações de `calor/indices.py` e `calor/protocolo.py` do painel do CISC (commit `2fa6ba0`) |
| `src/` (demais) | Leitura e controle de qualidade, tendências, variáveis e modelos de previsão |
| `manuscritos/` | Gerador do manuscrito em Word e figuras (PNG e PDF) |
| `resultados/artigo_taac/` | Todas as tabelas (CSV), resumo dos números, previsões do teste e série horária de UTCI calculada |
| `docs/` | Painel interativo (GitHub Pages) |

## Como rodar

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
# coloque o CSV horário da A801 em dados/ (ver dados/COLOQUE_O_CSV_AQUI.txt)
.venv/bin/python artigo_taac.py --etapa clima      # dados, níveis, tendências e causas (cerca de 2 min)
.venv/bin/python artigo_taac.py --etapa previsao   # previsão (cerca de 20 min)
.venv/bin/python figuras_taac.py pt                # figuras em português
.venv/bin/python exportar_dashboard.py             # dados do painel
cd manuscritos && npm install docx && cd ..
.venv/bin/python manuscritos/manuscrito_taac_cisc_pt.py   # manuscrito em Word (pasta entrega/)
```

Para ver o painel no computador, abra `docs/index.html` no navegador.

## Método em poucas linhas

- **Dados:** estação INMET A801, horária, 2001–2025, na versão organizada pelo CISC para o Protocolo de Calor. Hora local UTC−3.
- **UTCI:** Tmrt no esquema ERA5-HEAT (Di Napoli et al., 2020), radiação global separada pelo modelo de Razo, Müller e Wittwer, onda longa do céu de Idso corrigida pela nebulosidade (estimada pela radiação), UTCI pelo polinômio de Bröde et al. (2012) no pythermalcomfort.
- **Níveis:** horas com UTCI ≥ 28, 32, 34, 38 e 46 °C; recuperação na noite seguinte (21h–06h); persistência do Nível 2; acúmulo N3→N4 e N4→N5 no 4º dia seguido. Lacunas de até 2 h interpoladas; só dias com 24 h.
- **Tendências:** Mann–Kendall (com correção de Hamed e Rao), declive de Sen, Pettitt; contagens anuais corrigidas mês a mês pelas falhas.
- **Causas:** UTCI e níveis recalculados com a média anual de vento, umidade, temperatura ou radiação fixa.
- **Previsão:** ElasticNet, LightGBM e XGBoost em 1, 6 e 24 h; validação em janela crescente (2018–2023) e teste em 2024–2025.

## Dados

Os dados originais são do INMET (https://portal.inmet.gov.br/dadoshistoricos). O arquivo de entrada não está no repositório; a série horária de UTCI e Tmrt calculada está em `resultados/artigo_taac/serie_horaria_utci_A801.csv.gz`.

Este repositório apresenta resultados de pesquisa e não substitui os alertas oficiais da Defesa Civil e da Saúde.
