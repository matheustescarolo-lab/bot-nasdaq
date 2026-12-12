"""Paso 4 (ver investigacion/robustez/PREREGISTRO_ESTRES.md). Correr en la carpeta del estudio."""
import numpy as np, sys
import ftmo_plan_intradia as F
G = {k: getattr(F, k).copy() for k in ('Co', 'Wo', 'Cr', 'Wr', 'MO', 'MR', 'mx_margen', 'fechas')}; N0 = F.N   # fechas: B2 de AUDIT_001 (anio() no las usa)
def poner(idx):
    for k, v in G.items(): setattr(F, k, v[idx])
    F.N = len(idx)
def resumen(v, fd):
    v = np.array(v); fd = np.array([x if x is not None else 9999 for x in fd])
    return f"${v.mean():8,.0f} | ${np.median(v):8,.0f} | {np.mean(v < 0):4.0%} | ${np.percentile(v, 5):8,.0f} | {np.mean(fd <= 252):4.0%}"
rng = np.random.default_rng(20261212); SIMS = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
print('A. BOOTSTRAP POR BLOQUES (2,000 años de 252 días) · escenario · bloque | promedio | mediana | pierde | p5 | fondeada ≤12m', flush=True)
for nom, pen in (('realista', 14.0), ('mitad', 19.5)):
    for L in (5, 10, 20, 60):
        v, fd = [], []
        for _ in range(SIMS):
            ini = rng.integers(0, N0 - L, size=252//L + 1); idx = np.concatenate([np.arange(a, a + L) for a in ini])[:252]
            poner(idx); r = F.anio(0, 6, 6, 6, pen); v.append(r[0]); fd.append(r[1])
        print(f'| {nom} | {L} | ' + resumen(v, fd) + ' |', flush=True)
poner(np.arange(N0))
print('\nB. FRICCIÓN (orden real, arranques cada 2 días) · fricción | promedio | mediana | pierde | p5 | fondeada ≤12m | mediana 1.ª · 2.ª mitad', flush=True)
starts = np.arange(0, N0 - F.H, 2); mid = F.fechas[N0//2]; h1 = np.array([F.fechas[s] < mid for s in starts])
for pen in (14.0, 19.5, 25.0, 30.0, 37.0, 45.0):
    Rr = [F.anio(s, 6, 6, 6, pen) for s in starts]; v = np.array([r[0] for r in Rr])
    print(f'| {pen:g} | ' + resumen(v, [r[1] for r in Rr]) + f' | ${np.median(v[h1]):,.0f} · ${np.median(v[~h1]):,.0f} |', flush=True)
