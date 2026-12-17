"""
UTCI horário da estação A801 calculado com o mesmo código do painel de calor do CISC.

As funções físicas vêm de src/cisc/indices.py, cópia sem alterações de
calor/indices.py do repositório ciscpoa/Painel_Sensacao_Termica_POA
(commit 2fa6ba06aa2e382c39196ba1766a491de867a941, 17/12/2026):

- posição do Sol (zenite_solar);
- temperatura radiante média (Tmrt) no esquema ERA5-HEAT completo
  (Di Napoli et al., 2020): fator de área projetada de Jendritzky,
  radiação direta normal, difusa e refletida pelo solo (albedo 0,20),
  onda longa do céu pela emissividade de céu claro de Idso (1981)
  corrigida pela nebulosidade (Unsworth; Monteith, 1975);
- UTCI pelo polinômio de Bröde et al. (2012) na implementação de
  referência do pythermalcomfort, com vento limitado a 0,5–17 m/s.

O que muda em relação ao painel é só a origem das entradas:
- radiação global medida na estação (kJ/m² na hora que termina no horário
  indicado → W/m² médio), com o Sol no meio do intervalo;
- separação em direta e difusa pelo mesmo modelo de Razo, Müller e Wittwer
  usado pelo painel e pelo Open-Meteo (função do painel reproduzida aqui
  em forma vetorial);
- nebulosidade estimada pela própria estação (1 − GHI/GHI de céu claro de
  Haurwitz, de dia; interpolada à noite), porque não há nebulosidade de
  modelo para 2001–2025.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import config as C
from src.cisc import indices

CONSTANTE_SOLAR = 1367.7          # mesmo valor da função do painel
COS_87 = np.cos(np.radians(87.0))


def zenite_meio_intervalo(indice_utc: pd.DatetimeIndex) -> np.ndarray:
    """Ângulo zenital (graus) no meio da hora de acumulação da radiação."""
    tempos = pd.DatetimeIndex(indice_utc).tz_localize("UTC") + pd.Timedelta(minutes=C.DESLOCAMENTO_SOLAR_MIN)
    return np.asarray(indices.zenite_solar(tempos, C.LATITUDE, C.LONGITUDE), dtype=float)


def ghi_ceu_claro_haurwitz(zenite) -> np.ndarray:
    """Radiação global de céu claro (W/m²) de Haurwitz (1945)."""
    mu = np.cos(np.radians(np.asarray(zenite, float)))
    out = np.zeros_like(mu)
    pos = mu > 0.01
    out[pos] = 1098.0 * mu[pos] * np.exp(-0.057 / mu[pos])
    return out


def separar_razo_muller_wittwer(ghi, zenite):
    """
    Versão vetorial de _separar_radiacao_razo_muller_witwer (calor/estacoes.py do painel).
    Devolve (difusa, direta horizontal, direta normal) em W/m².
    """
    ghi = np.clip(np.asarray(ghi, float), 0.0, None)
    zen = np.asarray(zenite, float)
    cos_zen = np.cos(np.radians(zen))
    dhi = ghi.copy()                      # sem Sol: tudo difuso, como no painel
    dir_h = np.zeros_like(ghi)
    dni = np.zeros_like(ghi)
    ok = np.isfinite(ghi) & (ghi > 1.0) & (cos_zen > 5.0 / CONSTANTE_SOLAR)
    if ok.any():
        exrad = np.maximum(cos_zen[ok] * CONSTANTE_SOLAR, 1.0)
        kt = ghi[ok] / exrad
        aoi = np.arccos(np.clip(cos_zen[ok], -1.0, 1.0))
        kd = (1.58 * kt + 0.991 * aoi - 5.084 * kt ** 2 - 2.11 * kt * aoi
              - 1.16 * aoi ** 2 + 2.918 * kt ** 3 + 1.307 * kt ** 2 * aoi
              + 0.762 * kt * aoi ** 2 + 0.432 * aoi ** 3 + 0.718)
        d = np.minimum(np.maximum(kd * ghi[ok], 0.0), ghi[ok])
        dhi[ok] = d
        dir_h[ok] = ghi[ok] - d
        dni[ok] = dir_h[ok] / np.maximum(cos_zen[ok], COS_87)
    dhi = np.where(np.isfinite(ghi), dhi, np.nan)
    return dhi, dir_h, dni


def nebulosidade_estimada(ghi, ghi_claro, zenite, indice, meses) -> np.ndarray:
    """
    Fração de céu coberto (0–1): c = 1 − GHI/GHI_claro com o Sol acima de 10°
    (Crawford; Duchon, 1999), interpolada no tempo à noite (até 18 h) e, onde
    ainda faltar, preenchida com a média do mês.
    """
    ghi = np.asarray(ghi, float)
    elev = 90.0 - np.asarray(zenite, float)
    c = np.full(ghi.shape, np.nan)
    dia = (elev > 10) & (ghi_claro > 50) & np.isfinite(ghi)
    c[dia] = np.clip(1.0 - ghi[dia] / ghi_claro[dia], 0.0, 1.0)
    s = pd.Series(c, index=indice).interpolate(limit=18, limit_area="inside")
    media_mes = s.groupby(np.asarray(meses)).transform("mean")
    return s.fillna(media_mes).fillna(0.5).to_numpy()


def utci_painel(df: pd.DataFrame, col_t="t", col_ur="ur", col_v="vvel", col_rad="rad_w") -> pd.DataFrame:
    """
    Tmrt e UTCI hora a hora pelo método do painel do CISC.
    Exige no df: índice horário UTC e as colunas de T, UR, vento a 10 m e radiação (W/m²).
    """
    zen = zenite_meio_intervalo(df.index)
    ghi = df[col_rad].to_numpy(float)
    ghi = np.where(zen >= 90.0, np.where(np.isfinite(ghi), 0.0, np.nan), ghi)
    claro = ghi_ceu_claro_haurwitz(zen)
    meses = (df.index + pd.Timedelta(hours=C.FUSO_HORARIO_H)).month
    nuvens = nebulosidade_estimada(ghi, claro, zen, df.index, meses)
    dhi, dir_h, dni = separar_razo_muller_wittwer(np.nan_to_num(ghi, nan=0.0), zen)

    ta = df[col_t].to_numpy(float)
    ur = np.clip(df[col_ur].to_numpy(float), 1, 100)
    va = df[col_v].to_numpy(float)
    tmrt = np.full(len(df), np.nan)
    ut = np.full(len(df), np.nan)

    ok_tmrt = np.isfinite(ta) & np.isfinite(ur) & np.isfinite(ghi)
    tmrt[ok_tmrt] = indices.tmrt_era5(ta[ok_tmrt], dni[ok_tmrt], dhi[ok_tmrt], dir_h[ok_tmrt],
                                      zen[ok_tmrt], ur=ur[ok_tmrt], cobertura_nuvens=100.0 * nuvens[ok_tmrt])
    ok = ok_tmrt & np.isfinite(va)
    ut[ok] = indices.utci(ta[ok], tmrt[ok], va[ok], ur[ok])
    return pd.DataFrame({"zenite_painel": zen, "ghi_claro": claro, "nebulosidade": nuvens,
                         "difusa": dhi, "direta_normal": dni, "tmrt": tmrt, "utci_painel": ut},
                        index=df.index)
