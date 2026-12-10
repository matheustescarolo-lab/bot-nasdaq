"""E1 RSI(2) de Connors (diario, con salida el viernes) y E2 tendencia diaria expresada en el día. Reglas en PREREGISTRO.md."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import R, USD, COSTO, SWAP, dias, bot_series, resumen

def rsi2(c):
    d = np.diff(c, prepend=c[0]); up = np.clip(d, 0, None); dn = np.clip(-d, 0, None)
    au = pd.Series(up).ewm(alpha=1/2, adjust=False).mean(); ad = pd.Series(dn).ewm(alpha=1/2, adjust=False).mean()
    return (100 - 100/(1 + au/ad.replace(0, np.nan))).fillna(100).values

def e1(D, th=10, sal=5, k=1.0):
    ks = sorted(D); c = np.array([D[d]['c'][76] for d in ks]); r = rsi2(c)
    sma200 = pd.Series(c).rolling(200).mean().values; smas = pd.Series(c).rolling(sal).mean().values
    pnl = np.zeros(len(ks)); pos = False; dias_ = 0
    for i in range(200, len(ks)):
        fin_semana = i+1 >= len(ks) or (ks[i+1]-ks[i]).days >= 3
        if pos:
            pnl[i] += (c[i]-c[i-1])*USD - SWAP*2*c[i-1]*(ks[i]-ks[i-1]).days
            dias_ += 1
            if c[i] > smas[i] or dias_ >= 5 or fin_semana: pos = False; pnl[i] -= k*COSTO/2
        elif r[i] < th and c[i] > sma200[i] and not fin_semana:
            pos = True; dias_ = 0; pnl[i] -= k*COSTO/2
    return pd.Series(pnl, index=ks)

def e2(D, L=20, k=1.0):
    ks = sorted(D); c = np.array([D[d]['c'][76] for d in ks]); pnl = np.zeros(len(ks))
    for i in range(L+1, len(ks)):
        s = np.sign(c[i-1]/c[i-1-L]-1)
        if s: g = D[ks[i]]; pnl[i] = s*(g['c'][76]-g['o'][0])*USD - k*COSTO
    return pd.Series(pnl, index=ks)

if __name__ == '__main__':
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); B = dias(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0)
    BOT = bot_series()
    filas = [('E1 RSI(2)<10, sale >MA5 (central)', lambda D, k: e1(D, 10, 5, k)), ('E1 vecino umbral 5', lambda D, k: e1(D, 5, 5, k)),
             ('E1 vecino umbral 15', lambda D, k: e1(D, 15, 5, k)), ('E1 vecino sale >MA3', lambda D, k: e1(D, 10, 3, k)),
             ('E1 vecino sale >MA10', lambda D, k: e1(D, 10, 10, k)),
             ('E2 tendencia 20 d (central)', lambda D, k: e2(D, 20, k)), ('E2 vecino 10 d', lambda D, k: e2(D, 10, k)), ('E2 vecino 60 d', lambda D, k: e2(D, 60, k))]
    print('| Variante | Días con posición | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2011–18 $/día (t) |')
    print('|---|---|---|---|---|---|---|')
    for nom, f in filas:
        a = f(A, 1.0); a = a[a.index >= sorted(A)[220]]; ra = resumen(a, BOT['2019–26'])
        a2 = f(A, 2.0); a2 = a2[a2.index >= sorted(A)[220]]
        b = f(B, 1.0); b = b[b.index >= sorted(B)[220]]; rb = resumen(b, BOT['2011–18'])
        print(f"| {nom} | {ra['activos']} | {ra['m']:+.2f} ({ra['t']:+.2f}) | {ra['h1']:+.2f} / {ra['h2']:+.2f} | {a2.mean():+.2f} | {ra['corr']:+.2f} | {rb['m']:+.2f} ({rb['t']:+.2f}) |")
