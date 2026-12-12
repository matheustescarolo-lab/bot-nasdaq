"""Calibra la alarma CUSUM del monitoreo en vivo con la serie congelada (investigacion/congelado/). Semilla fija: resultado reproducible."""
import numpy as np, pandas as pd, os
AQUI = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(AQUI, '..', 'congelado', 'serie_diaria_2019_2026.csv'))
x = d.bot_usd_por_mnq_base.values
op = (((d.mnq_orb_base6 > 0) & (d.orb_usd_1mnq != 0)) | ((d.mnq_ruido_base6 > 0) & (d.ruido_usd_1mnq != 0))).values
mitad = x - 19.5*op                       # nivel «mitad» (fricción 19.5 por contrato de base por día operado)
MU0 = mitad.mean(); MU1 = 0.0; M = (MU0 + MU1)/2
rng = np.random.default_rng(20261212); SIMS, L, T = 20000, 20, 252
def caminos(serie):
    ini = rng.integers(0, len(serie) - L, size=(SIMS, T//L + 1))
    idx = (ini[:, :, None] + np.arange(L)).reshape(SIMS, -1)[:, :T]; return serie[idx]
def primer_alarma(Y, h):
    S = np.zeros(len(Y)); t = np.full(len(Y), 10**9)
    for j in range(Y.shape[1]):
        S = np.maximum(0, S + (M - Y[:, j])); t = np.where((S > h) & (t == 10**9), j + 1, t)
    return t
Y0 = caminos(mitad); Y1 = caminos(mitad - MU0)        # con ventaja «mitad» / sin ventaja (misma forma, media 0)
for h in np.arange(2000, 12001, 250):
    if np.mean(primer_alarma(Y0, h) <= T) <= 0.05: break
t1 = primer_alarma(Y1, h)
print(f"MU0 (mitad) = {MU0:.2f} $/día por MNQ base · referencia M = {M:.2f} · umbral h = {h:.0f}")
print(f"falsa alarma en 12 meses si el bot rinde «mitad»: {np.mean(primer_alarma(Y0, h) <= T):.1%}")
print(f"si el bot NO tiene ventaja: alarma en ≤60 días {np.mean(t1 <= 60):.0%} · ≤126 {np.mean(t1 <= 126):.0%} · ≤252 {np.mean(t1 <= 252):.0%} · mediana {np.median(np.minimum(t1, 9999)):.0f} días")
Y2 = caminos(mitad - MU0 - 20)
t2 = primer_alarma(Y2, h); print(f"si PIERDE $20/día por MNQ base: alarma en ≤60 días {np.mean(t2 <= 60):.0%} · ≤126 {np.mean(t2 <= 126):.0%} · ≤252 {np.mean(t2 <= 252):.0%}")

# Límites de pérdida «fuera de lo histórico»: peor suma móvil de la serie «mitad» (8 años) por ventana
VENT = (1, 5, 20, 60)
LIM = {w: pd.Series(mitad).rolling(w).sum().min() for w in VENT}
def rompe(Y):
    c = np.cumsum(Y, axis=1); r = np.zeros(len(Y), bool)
    for w in VENT:
        s = c[:, w-1:] - np.concatenate([np.zeros((len(Y), 1)), c[:, :-w]], axis=1); r |= (s < LIM[w]).any(axis=1)
    return r
print('límites por MNQ base: ' + ' · '.join(f"{w} días {LIM[w]:,.0f}" for w in VENT))
print(f"romper algún límite en 12 meses: con ventaja «mitad» {rompe(Y0).mean():.1%} · sin ventaja {rompe(Y1).mean():.1%} · perdiendo $20/día {rompe(Y2).mean():.1%}")
