"""Ronda 9 (ver PREREGISTRO.md): J1 reversión a la apertura en la ventana de las 10:00; J2 divergencia SMT NQ–S&P."""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda4'))
from comun import R, USD, COSTO, dias, bot_series, resumen

def gestionar(g, t, s, e, stop, obj, fin):
    """Desde la vela t+1 hasta `fin`: stop primero si la misma vela toca stop y objetivo."""
    for u in range(t+1, fin+1):
        if (g['h'][u] >= stop) if s < 0 else (g['l'][u] <= stop): return max(stop, g['o'][u]) if s < 0 else min(stop, g['o'][u])
        if (g['l'][u] <= obj) if s < 0 else (g['h'][u] >= obj): return min(obj, g['o'][u]) if s < 0 else max(obj, g['o'][u])
    return g['c'][fin]

def j1(D, fomc, thr=0.0035, k=1.0):
    out = {}
    for d in sorted(D):
        g = D[d]; o = g['o'][0]; pnl = 0.0
        if d not in fomc:
            up = g['h'][:6].max()-o; dn = o-g['l'][:6].min()
            if max(up, dn) >= thr*o:
                s = -1 if up >= dn else 1                                     # se apuesta a volver a la apertura
                for t in range(6, 12):
                    rev = (g['c'][t] < g['o'][t] and g['c'][t] < g['l'][t-1]) if s < 0 else (g['c'][t] > g['o'][t] and g['c'][t] > g['h'][t-1])
                    if not rev: continue
                    e = g['c'][t]
                    if (e <= o) if s < 0 else (e >= o): break                    # ya llegó a la apertura
                    stop = g['h'][:t+1].max() if s < 0 else g['l'][:t+1].min()
                    x = gestionar(g, t, s, e, stop, o, 17); pnl = s*(x-e)*USD - k*COSTO; break
        out[d] = pnl
    return pd.Series(out)

def j2(N, E, fomc, i0=3, i1=14, fin=17, k=1.0):
    out = {}
    for d in sorted(N):
        if d not in E: continue
        g, h = N[d], E[d]; o = g['o'][0]; pnl = 0.0
        if d not in fomc:
            for t in range(i0, i1+1):
                bajo = g['l'][t] < g['l'][:t].min() and h['l'][t] >= h['l'][:t].min()
                alto = g['h'][t] > g['h'][:t].max() and h['h'][t] <= h['h'][:t].max()
                if not (bajo or alto) or (bajo and alto): continue
                s = 1 if bajo else -1; e = g['c'][t]
                if (e >= o) if s > 0 else (e <= o): break
                stop = g['l'][t] if s > 0 else g['h'][t]
                x = gestionar(g, t, s, e, stop, o, fin); pnl = s*(x-e)*USD - k*COSTO; break
        out[d] = pnl
    return pd.Series(out)

if __name__ == '__main__':
    src = open(os.path.join(R, 'investigacion', 'scripts', 'calendario.py')).read().split('T=pd.read_pickle')[0]; Gc = {}; exec(src, Gc)
    F = Gc['FOMC']; fomc = set(pd.to_datetime(F.split() if isinstance(F, str) else F))
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); B = dias(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0)
    E = dias(os.path.join(R, 'extra', 'm5_usa500idxusd.csv'), 1.0); BOT = bot_series()
    print('| Variante | Días con operación | $/trade | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2011–18 $/día (t) |')
    print('|---|---|---|---|---|---|---|---|')
    for nom, fa, fb in (('J1 extensión 0.35% (central)', lambda k: j1(A, fomc, 0.0035, k), lambda: j1(B, set(), 0.0035)),
                        ('J1 vecino 0.25%', lambda k: j1(A, fomc, 0.0025, k), lambda: j1(B, set(), 0.0025)),
                        ('J1 vecino 0.45%', lambda k: j1(A, fomc, 0.0045, k), lambda: j1(B, set(), 0.0045)),
                        ('J2 SMT 9:45–10:45 (central)', lambda k: j2(A, E, fomc, 3, 14, 17, k), None),
                        ('J2 vecino 9:45–11:15', lambda k: j2(A, E, fomc, 3, 20, 23, k), None),
                        ('J2 vecino 9:40–10:30', lambda k: j2(A, E, fomc, 2, 11, 14, k), None)):
        a = fa(1.0); r = resumen(a, BOT['2019–26']); a2 = fa(2.0); n = int((a != 0).sum())
        ob = 'sin datos'
        if fb: b = fb(); rb = resumen(b); ob = f"{rb['m']:+.2f} ({rb['t']:+.2f})"
        print(f"| {nom} | {n} | {a[a != 0].mean():+.1f} | {r['m']:+.2f} ({r['t']:+.2f}) | {r['h1']:+.2f} / {r['h2']:+.2f} | {a2.mean():+.2f} | {r['corr']:+.2f} | {ob} |", flush=True)
