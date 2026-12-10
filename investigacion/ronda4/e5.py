"""E5 ORB de 5 min en «acciones en juego» (Zarattini-Barbon-Aziz 2024), universo de 34 acciones del Nasdaq-100. Reglas en PREREGISTRO.md.
Detalle de implementación fijado antes de correr: nocional máximo $150,000 por operación (3 operaciones < 5× de $100k, apalancamiento
de acciones en FTMO); si la vela toca entrada y stop a la vez, cuenta como stop; si abre más allá de la entrada, entra a la apertura."""
import os, sys, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import R, dias, bot_series, resumen

RIESGO, TOPE, COM = 100.0, 150_000.0, 0.0005

def preparar():
    S = {}
    for f in sorted(glob.glob(os.path.join(R, 'extra', 'acciones', '*.csv.gz'))):
        D = dias(f, 1.0); ks = sorted(D)
        c = np.array([D[d]['c'][-1] for d in ks]); h = np.array([D[d]['h'].max() for d in ks]); l = np.array([D[d]['l'].min() for d in ks])
        tr = np.maximum(h, np.r_[c[0], c[:-1]]) - np.minimum(l, np.r_[c[0], c[:-1]])
        atr = pd.Series(tr).rolling(14).mean().shift(1).values                     # ATR hasta ayer
        v0 = np.array([D[d]['v'][0] for d in ks]); rv = v0/pd.Series(v0).rolling(14).mean().shift(1).values
        S[os.path.basename(f).split('ususd')[0]] = (D, dict(zip(ks, atr)), dict(zip(ks, rv)))
    return S

def operar(g, atr, k):
    o0, c0 = g['o'][0], g['c'][0]
    if c0 == o0 or not np.isfinite(atr) or atr <= 0: return None
    s = 1 if c0 > o0 else -1; niv = g['h'][0] if s > 0 else g['l'][0]; dist = 0.10*atr
    for t in range(1, 77):
        tocado = g['h'][t] >= niv if s > 0 else g['l'][t] <= niv
        if not tocado: continue
        e = max(niv, g['o'][t]) if s > 0 else min(niv, g['o'][t]); stop = e - s*dist
        q = min(RIESGO/dist, TOPE/e); cost = lambda p: k*COM*q*p
        if (g['l'][t] <= stop) if s > 0 else (g['h'][t] >= stop):
            return s*(stop-e)*q - cost(e) - cost(stop)
        for u in range(t+1, 77):
            if (g['l'][u] <= stop) if s > 0 else (g['h'][u] >= stop):
                x = min(stop, g['o'][u]) if s > 0 else max(stop, g['o'][u])
                return s*(x-e)*q - cost(e) - cost(x)
        x = g['c'][76]; return s*(x-e)*q - cost(e) - cost(x)
    return 0.0

def e5(S, top=3, k=1.0):
    fechas = sorted(set().union(*[set(D) for D, _, _ in S.values()])); out = {}
    for d in fechas:
        cand = [(rv[d], n) for n, (D, atr, rv) in S.items() if d in D and np.isfinite(rv.get(d, np.nan)) and rv[d] >= 1.0]
        tot = 0.0
        for _, n in sorted(cand, reverse=True)[:top]:
            D, atr, rv = S[n]; p = operar(D[d], atr[d], k)
            if p is not None: tot += p
        out[d] = tot
    s = pd.Series(out); return s[s.index >= fechas[20]]

if __name__ == '__main__':
    S = preparar(); BOT = bot_series()['2019–26']
    print('| Variante | Días con operación | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | Sin costos |')
    print('|---|---|---|---|---|---|---|')
    for nom, top in (('E5 top 3 (central)', 3), ('E5 vecino top 1', 1), ('E5 vecino top 5', 5)):
        a = e5(S, top, 1.0); r = resumen(a, BOT); a2 = e5(S, top, 2.0); a0 = e5(S, top, 0.0)
        print(f"| {nom} | {r['activos']} | {r['m']:+.2f} ({r['t']:+.2f}) | {r['h1']:+.2f} / {r['h2']:+.2f} | {a2.mean():+.2f} | {r['corr']:+.2f} | {a0.mean():+.2f} |", flush=True)
