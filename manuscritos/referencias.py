"""
Referências no estilo Springer (autor-ano). Só obras conferidas: as marcadas
com '# PubMed' foram conferidas no PubMed; '# web' em catálogos/editoras na web;
as demais são obras clássicas de método com DOI conhecido. Confira tudo no
Zotero/Crossref antes de submeter.
"""

REF = {
    # UTCI e Tmrt
    "Jendritzky2012": "Jendritzky G, de Dear R, Havenith G (2012) UTCI - why another thermal index? Int J Biometeorol 56:421–428. https://doi.org/10.1007/s00484-011-0513-7",  # PubMed
    "Brode2012": "Bröde P, Fiala D, Błażejczyk K, Holmér I, Jendritzky G, Kampmann B, Tinz B, Havenith G (2012) Deriving the operational procedure for the Universal Thermal Climate Index (UTCI). Int J Biometeorol 56:481–494. https://doi.org/10.1007/s00484-011-0454-1",  # PubMed
    "Blazejczyk2012": "Błażejczyk K, Epstein Y, Jendritzky G, Staiger H, Tinz B (2012) Comparison of UTCI to selected thermal indices. Int J Biometeorol 56:515–535. https://doi.org/10.1007/s00484-011-0453-2",  # PubMed
    "DiNapoli2020": "Di Napoli C, Hogan RJ, Pappenberger F (2020) Mean radiant temperature from global-scale numerical weather prediction models. Int J Biometeorol 64:1233–1245. https://doi.org/10.1007/s00484-020-01900-5",  # PubMed
    "DiNapoli2018": "Di Napoli C, Pappenberger F, Cloke HL (2018) Assessing heat-related health risk in Europe via the Universal Thermal Climate Index (UTCI). Int J Biometeorol 62:1155–1165. https://doi.org/10.1007/s00484-018-1518-2",  # PubMed
    "Pappenberger2015": "Pappenberger F, Jendritzky G, Staiger H, Dutra E, Di Giuseppe F, Richardson DS, Cloke HL (2015) Global forecasting of thermal health hazards: the skill of probabilistic predictions of the Universal Thermal Climate Index (UTCI). Int J Biometeorol 59:311–323. https://doi.org/10.1007/s00484-014-0843-3",  # PubMed
    "Kantor2011": "Kántor N, Unger J (2011) The most problematic variable in the course of human-biometeorological comfort assessment - the mean radiant temperature. Cent Eur J Geosci 3:90–100. https://doi.org/10.2478/s13533-011-0010-x",  # web
    "Erbs1982": "Erbs DG, Klein SA, Duffie JA (1982) Estimation of the diffuse radiation fraction for hourly, daily and monthly-average global radiation. Sol Energy 28:293–302. https://doi.org/10.1016/0038-092X(82)90302-4",
    "Brutsaert1975": "Brutsaert W (1975) On a derivable formula for long-wave radiation from clear skies. Water Resour Res 11:742–744. https://doi.org/10.1029/WR011i005p00742",
    "Crawford1999": "Crawford TM, Duchon CE (1999) An improved parameterization for estimating effective atmospheric emissivity for use in calculating daytime downwelling longwave radiation. J Appl Meteorol 38:474–480. https://doi.org/10.1175/1520-0450(1999)038<0474:AIPFEE>2.0.CO;2",
    "Long2008": "Long CN, Shi Y (2008) An automated quality assessment and control algorithm for surface radiation measurements. Open Atmos Sci J 2:23–37",
    "Haurwitz1945": "Haurwitz B (1945) Insolation in relation to cloudiness and cloud density. J Meteorol 2:154–166. https://doi.org/10.1175/1520-0469(1945)002<0154:IIRTCA>2.0.CO;2",
    "Alvares2013": "Alvares CA, Stape JL, Sentelhas PC, de Moraes Gonçalves JL, Sparovek G (2013) Köppen's climate classification map for Brazil. Meteorol Z 22:711–728. https://doi.org/10.1127/0941-2948/2013/0507",
    # Calor no Brasil e América do Sul
    "Geirinhas2018": "Geirinhas JL, Trigo RM, Libonati R, Coelho CAS, Palmeira AC (2018) Climatic and synoptic characterization of heat waves in Brazil. Int J Climatol 38:1760–1776. https://doi.org/10.1002/joc.5294",  # web
    "Bitencourt2020": "Bitencourt DP, Fuentes MV, Franke AE, Silveira RB, Alves MPA (2020) The climatology of cold and heat waves in Brazil from 1961 to 2016. Int J Climatol 40:2464–2478. https://doi.org/10.1002/joc.6345",  # web
    "Miranda2024": "Miranda VFV, dos Santos DM, Peres LF, Salvador C, Nieto R, Müller GV, Thielen D, Libonati R (2024) Heat stress in South America over the last four decades: a bioclimatic analysis. Theor Appl Climatol 155:911–928. https://doi.org/10.1007/s00704-023-04668-x",  # web
    "Seneviratne2021": "Seneviratne SI, Zhang X, Adnan M et al (2021) Weather and climate extreme events in a changing climate. In: Masson-Delmotte V et al (eds) Climate change 2021: the physical science basis. Contribution of Working Group I to the Sixth Assessment Report of the Intergovernmental Panel on Climate Change. Cambridge University Press, Cambridge, pp 1513–1766. https://doi.org/10.1017/9781009157896.013",
    "Perkins2013": "Perkins SE, Alexander LV (2013) On the measurement of heat waves. J Clim 26:4500–4517. https://doi.org/10.1175/JCLI-D-12-00383.1",  # web
    # Vento
    "Vautard2010": "Vautard R, Cattiaux J, Yiou P, Thépaut J-N, Ciais P (2010) Northern Hemisphere atmospheric stilling partly attributed to an increase in surface roughness. Nat Geosci 3:756–761. https://doi.org/10.1038/ngeo979",  # web
    "McVicar2012": "McVicar TR, Roderick ML, Donohue RJ et al (2012) Global review and synthesis of trends in observed terrestrial near-surface wind speeds: implications for evaporation. J Hydrol 416–417:182–205. https://doi.org/10.1016/j.jhydrol.2011.10.024",  # web
    "Zeng2019": "Zeng Z, Ziegler AD, Searchinger T et al (2019) A reversal in global terrestrial stilling and its implications for wind energy production. Nat Clim Change 9:979–985. https://doi.org/10.1038/s41558-019-0622-6",  # web
    "AzorinMolina2014": "Azorin-Molina C, Vicente-Serrano SM, McVicar TR, Jerez S, Sanchez-Lorenzo A, López-Moreno J-I, Revuelto J, Trigo RM, Lopez-Bustins JA, Espírito-Santo F (2014) Homogenization and assessment of observed near-surface wind speed trends over Spain and Portugal, 1961–2011. J Clim 27:3692–3712. https://doi.org/10.1175/JCLI-D-13-00652.1",  # web
    # Estatística de tendência
    "Mann1945": "Mann HB (1945) Nonparametric tests against trend. Econometrica 13:245–259. https://doi.org/10.2307/1907187",
    "Kendall1975": "Kendall MG (1975) Rank correlation methods, 4th edn. Charles Griffin, London",
    "Sen1968": "Sen PK (1968) Estimates of the regression coefficient based on Kendall's tau. J Am Stat Assoc 63:1379–1389. https://doi.org/10.1080/01621459.1968.10480934",
    "Hamed1998": "Hamed KH, Rao AR (1998) A modified Mann-Kendall trend test for autocorrelated data. J Hydrol 204:182–196. https://doi.org/10.1016/S0022-1694(97)00125-X",
    "Pettitt1979": "Pettitt AN (1979) A non-parametric approach to the change-point problem. J R Stat Soc Ser C Appl Stat 28:126–135. https://doi.org/10.2307/2346729",
    # Aprendizado de máquina e verificação
    "Zou2005": "Zou H, Hastie T (2005) Regularization and variable selection via the elastic net. J R Stat Soc Ser B Stat Methodol 67:301–320. https://doi.org/10.1111/j.1467-9868.2005.00503.x",
    "Ke2017": "Ke G, Meng Q, Finley T, Wang T, Chen W, Ma W, Ye Q, Liu T-Y (2017) LightGBM: a highly efficient gradient boosting decision tree. In: Advances in Neural Information Processing Systems 30. Curran Associates, Red Hook, pp 3146–3154",
    "Chen2016": "Chen T, Guestrin C (2016) XGBoost: a scalable tree boosting system. In: Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. ACM, New York, pp 785–794. https://doi.org/10.1145/2939672.2939785",
    "Lundberg2017": "Lundberg SM, Lee S-I (2017) A unified approach to interpreting model predictions. In: Advances in Neural Information Processing Systems 30. Curran Associates, Red Hook, pp 4765–4774",
    "Lundberg2020": "Lundberg SM, Erion G, Chen H, DeGrave A, Prutkin JM, Nair B, Katz R, Himmelfarb J, Bansal N, Lee S-I (2020) From local explanations to global understanding with explainable AI for trees. Nat Mach Intell 2:56–67. https://doi.org/10.1038/s42256-019-0138-9",
    "Bergmeir2012": "Bergmeir C, Benítez JM (2012) On the use of cross-validation for time series predictor evaluation. Inf Sci 191:192–213. https://doi.org/10.1016/j.ins.2011.12.028",
    "Diebold1995": "Diebold FX, Mariano RS (1995) Comparing predictive accuracy. J Bus Econ Stat 13:253–263. https://doi.org/10.1080/07350015.1995.10524599",
    "Harvey1997": "Harvey D, Leybourne S, Newbold P (1997) Testing the equality of prediction mean squared errors. Int J Forecast 13:281–291. https://doi.org/10.1016/S0169-2070(96)00719-4",
    "Roebber2009": "Roebber PJ (2009) Visualizing multiple measures of forecast quality. Weather Forecast 24:601–608. https://doi.org/10.1175/2008WAF2222159.1",  # web
    "Jolliffe2012": "Jolliffe IT, Stephenson DB (eds) (2012) Forecast verification: a practitioner's guide in atmospheric science, 2nd edn. Wiley, Chichester",
    "Pedregosa2011": "Pedregosa F, Varoquaux G, Gramfort A et al (2011) Scikit-learn: machine learning in Python. J Mach Learn Res 12:2825–2830",
    # Software
    "Tartarini2020": "Tartarini F, Schiavon S (2020) pythermalcomfort: a Python package for thermal comfort research. SoftwareX 12:100578. https://doi.org/10.1016/j.softx.2020.100578",
    "Holmgren2018": "Holmgren WF, Hansen CW, Mikofski MA (2018) pvlib python: a python package for modeling solar energy systems. J Open Source Softw 3:884. https://doi.org/10.21105/joss.00884",
    "Hussain2019": "Hussain MM, Mahmud I (2019) pyMannKendall: a python package for non parametric Mann Kendall family of trend tests. J Open Source Softw 4:1556. https://doi.org/10.21105/joss.01556",
    # Dados faltantes
    "Little2019": "Little RJA, Rubin DB (2019) Statistical analysis with missing data, 3rd edn. Wiley, Hoboken",
    "Junninen2004": "Junninen H, Niska H, Tuppurainen K, Ruuskanen J, Kolehmainen M (2004) Methods for imputation of missing values in air quality data sets. Atmos Environ. https://doi.org/10.1016/j.atmosenv.2004.02.026",  # web
    "Moritz2017": "Moritz S, Bartz-Beielstein T (2017) imputeTS: time series missing value imputation in R. R J 9:207–218. https://doi.org/10.32614/RJ-2017-009",  # web
    "Stekhoven2012": "Stekhoven DJ, Bühlmann P (2012) MissForest - non-parametric missing value imputation for mixed-type data. Bioinformatics 28:112–118. https://doi.org/10.1093/bioinformatics/btr597",  # PubMed
    "AfrifaYamoah2020": "Afrifa-Yamoah E, Mueller UA, Taylor SM, Fisher AJ (2020) Missing data imputation of high-resolution temporal climate time series data. Meteorol Appl. https://doi.org/10.1002/met.1873",  # web
    "Maziero2024": "Maziero LP, Rodrigues SA, Pai AD, Cremasco CP, Gabriel Filho LRA (2024) Comparison of the performance of multiple imputation models in filling gaps in hourly and daily meteorological series from two locations in the state of São Paulo-Brazil. Model Earth Syst Environ 10:1815–1823. https://doi.org/10.1007/s40808-023-01863-7",  # web
    "Fritsch1980": "Fritsch FN, Carlson RE (1980) Monotone piecewise cubic interpolation. SIAM J Numer Anal 17:238–246. https://doi.org/10.1137/0717021",
    "Friedman1937": "Friedman M (1937) The use of ranks to avoid the assumption of normality implicit in the analysis of variance. J Am Stat Assoc 32:675–701. https://doi.org/10.1080/01621459.1937.10503522",
    "Efron1993": "Efron B, Tibshirani RJ (1993) An introduction to the bootstrap. Chapman & Hall, New York",
    "INMET2026": "INMET (2026) Dados históricos anuais: estações automáticas. Instituto Nacional de Meteorologia, Brasília. https://portal.inmet.gov.br/dadoshistoricos. Accessed [[date of download]]",
}

# Como cada chave aparece no texto (para conferir citações x lista)
CITA = {
    "Jendritzky2012": "Jendritzky et al. 2012", "Brode2012": "Bröde et al. 2012",
    "Blazejczyk2012": "Błażejczyk et al. 2012", "DiNapoli2020": "Di Napoli et al. 2020",
    "DiNapoli2018": "Di Napoli et al. 2018", "Pappenberger2015": "Pappenberger et al. 2015",
    "Kantor2011": "Kántor and Unger 2011", "Erbs1982": "Erbs et al. 1982", "Brutsaert1975": "Brutsaert 1975",
    "Crawford1999": "Crawford and Duchon 1999", "Long2008": "Long and Shi 2008", "Haurwitz1945": "Haurwitz 1945",
    "Geirinhas2018": "Geirinhas et al. 2018", "Bitencourt2020": "Bitencourt et al. 2020",
    "Miranda2024": "Miranda et al. 2024", "Seneviratne2021": "Seneviratne et al. 2021",
    "Perkins2013": "Perkins and Alexander 2013", "Vautard2010": "Vautard et al. 2010",
    "McVicar2012": "McVicar et al. 2012", "Zeng2019": "Zeng et al. 2019",
    "AzorinMolina2014": "Azorin-Molina et al. 2014", "Mann1945": "Mann 1945", "Kendall1975": "Kendall 1975",
    "Sen1968": "Sen 1968", "Hamed1998": "Hamed and Rao 1998", "Pettitt1979": "Pettitt 1979",
    "Zou2005": "Zou and Hastie 2005", "Ke2017": "Ke et al. 2017", "Chen2016": "Chen and Guestrin 2016",
    "Lundberg2017": "Lundberg and Lee 2017", "Lundberg2020": "Lundberg et al. 2020",
    "Bergmeir2012": "Bergmeir and Benítez 2012", "Diebold1995": "Diebold and Mariano 1995",
    "Harvey1997": "Harvey et al. 1997", "Roebber2009": "Roebber 2009", "Jolliffe2012": "Jolliffe and Stephenson 2012",
    "Pedregosa2011": "Pedregosa et al. 2011", "Tartarini2020": "Tartarini and Schiavon 2020",
    "Holmgren2018": "Holmgren et al. 2018", "Hussain2019": "Hussain and Mahmud 2019",
    "Little2019": "Little and Rubin 2019", "Junninen2004": "Junninen et al. 2004",
    "Moritz2017": "Moritz and Bartz-Beielstein 2017", "Stekhoven2012": "Stekhoven and Bühlmann 2012",
    "AfrifaYamoah2020": "Afrifa-Yamoah et al. 2020", "Maziero2024": "Maziero et al. 2024",
    "Fritsch1980": "Fritsch and Carlson 1980", "Friedman1937": "Friedman 1937", "Efron1993": "Efron and Tibshirani 1993",
    "INMET2026": "INMET 2026", "Alvares2013": "Alvares et al. 2013",
}

REF.update({
    "Brode2012b": "Bröde P, Krüger EL, Rossi FA, Fiala D (2012b) Predicting urban outdoor thermal comfort by the Universal Thermal Climate Index UTCI - a case study in Southern Brazil. Int J Biometeorol 56:471–480. https://doi.org/10.1007/s00484-011-0452-3",  # PubMed
    "Idso1981": "Idso SB (1981) A set of equations for full spectrum and 8- to 14-μm and 10.5- to 12.5-μm thermal radiation from cloudless skies. Water Resour Res 17:295–304. https://doi.org/10.1029/WR017i002p00295",  # web
    "Unsworth1975": "Unsworth MH, Monteith JL (1975) Long-wave radiation at the ground I. Angular distribution of incoming radiation. Q J R Meteorol Soc 101:13–24",  # web
    "Zippenfenig2023": "Zippenfenig P (2023) Open-Meteo.com Weather API [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.7970649",  # web
    "Fontana2023": "Fontana AG, Nascimento VF, Ometto JP, do Amaral FHF (2023) Analysis of past and future urban growth on a regional scale using remote sensing and machine learning. Front Remote Sens 4:1123254. https://doi.org/10.3389/frsen.2023.1123254",  # web
    "INMET2022": "INMET (2022) Porto Alegre (RS) ganha nova estação meteorológica automática. Instituto Nacional de Meteorologia, Brasília. https://portal.inmet.gov.br/noticias/porto-alegre-rs-ganha-nova-estação-meteorológica-automática. Accessed 17 December 2026",  # web
    "PortoAlegre2026": "Porto Alegre (2026) Protocolo de ações frente ao calor extremo. Prefeitura Municipal de Porto Alegre, Centro de Informação em Saúde e Clima (CISC), Porto Alegre. [[inserir o link ou o número do documento oficial]]",
    "CISC2026": "CISC (2026) Painel de Sensação Térmica de Porto Alegre: código-fonte. Centro de Informação em Saúde e Clima de Porto Alegre. https://github.com/ciscpoa/Painel_Sensacao_Termica_POA. Accessed 17 December 2026",  # web
    "McGregor2015": "McGregor GR, Bessemoulin P, Ebi K, Menne B (eds) (2015) Heatwaves and health: guidance on warning-system development. WMO-No. 1142. World Meteorological Organization and World Health Organization, Geneva",  # web
    "Casanueva2019": "Casanueva A, Burgstall A, Kotlarski S, Messeri A, Morabito M, Flouris AD, Nybo L, Spirig C, Schwierz C (2019) Overview of existing heat-health warning systems in Europe. Int J Environ Res Public Health 16:2657. https://doi.org/10.3390/ijerph16152657",  # PubMed
    "Ebi2021": "Ebi KL, Capon A, Berry P, Broderick C, de Dear R, Havenith G, Honda Y, Kovats RS, Ma W, Malik A, Morris NB, Nybo L, Seneviratne SI, Vanos J, Jay O (2021) Hot weather and heat extremes: health risks. Lancet 398:698–708. https://doi.org/10.1016/S0140-6736(21)01208-3",  # PubMed
    "Gasparrini2015": "Gasparrini A, Guo Y, Hashizume M et al (2015) Mortality risk attributable to high and low ambient temperature: a multicountry observational study. Lancet 386:369–375. https://doi.org/10.1016/S0140-6736(14)62114-0",  # PubMed
    "He2022": "He C, Kim H, Hashizume M et al (2022) The effects of night-time warming on mortality burden under future climate change scenarios: a modelling study. Lancet Planet Health 6:e648–e657. https://doi.org/10.1016/S2542-5196(22)00139-5",  # PubMed
})
CITA.update({
    "Brode2012b": "Bröde et al. 2012b", "Idso1981": "Idso 1981",
    "Unsworth1975": "Unsworth and Monteith 1975", "Zippenfenig2023": "Zippenfenig 2023",
    "Fontana2023": "Fontana et al. 2023", "INMET2022": "INMET 2022", "PortoAlegre2026": "Porto Alegre 2026",
    "CISC2026": "CISC 2026", "McGregor2015": "McGregor et al. 2015", "Casanueva2019": "Casanueva et al. 2019",
    "Ebi2021": "Ebi et al. 2021", "Gasparrini2015": "Gasparrini et al. 2015", "He2022": "He et al. 2022",
})
