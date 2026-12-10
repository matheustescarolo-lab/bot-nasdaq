"""Ronda 6 (ver PREREGISTRO.md): G1 ruptura de Londres, G2 ORB de apertura de Londres (EURUSD, GBPUSD) y G3 ORB del oro en COMEX.
Datos: rama datos-fx (fx/*_m5_est.csv.gz, hora EST fija UTC−5). Uso: python ronda6.py <carpeta con los csv.gz>"""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda4'))
from comun import bot_series, ts

def cargar(f, zona):
    d = pd.read_csv(f, parse_dates=['est'])
    t = (d.est + pd.Timedelta(hours=5)).dt.tz_localize('UTC').dt.tz_convert(zona).dt.tz_localize(None)
    d['t'] = t; d['fecha'] = t.dt.normalize(); d['min'] = t.dt.hour*60 + t.dt.minute
    return {f: g.sort_values('t') for f, g in d[t.dt.weekday < 5].groupby('fecha')}

def ruptura(D, r0, r1, e1, salida, usd, costo, k=1.0):
    """Rango [r0, r1) en minutos del día local; entradas [r1, e1); salida al cierre de la vela que termina en `salida`."""
    out = {}
    for f, g in D.items():
        m = g['min'].values; o, h, l, c = (g[x].values for x in ('open', 'high', 'low', 'close'))
        rg = (m >= r0) & (m < r1)
        if rg.sum() < (r1-r0)//5*0.8: continue
        hi, lo = h[rg].max(), l[rg].min(); pnl = 0.0
        idx = np.where((m >= r1) & (m < e1))[0]; fin = np.where(m < salida)[0]
        if not len(idx) or not len(fin): continue
        last = fin[-1]
        for t in idx:
            up, dn = h[t] >= hi, l[t] <= lo
            if up and dn: pnl = -(hi-lo)*usd - k*costo; break
            if up or dn:
                s = 1 if up else -1; e = max(hi, o[t]) if up else min(lo, o[t]); stop = lo if up else hi; x = c[last]
                for u in range(t+1, last+1):
                    if (l[u] <= stop) if s > 0 else (h[u] >= stop): x = min(stop, o[u]) if s > 0 else max(stop, o[u]); break
                pnl = s*(x-e)*usd - k*costo; break
        out[f] = pnl
    return pd.Series(out).sort_index()

if __name__ == '__main__':
    car = sys.argv[1]; BOT = pd.concat(bot_series().values()).sort_index()
    filas = []
    for par, usd, costo in (('eurusd', 100000, 10.0), ('gbpusd', 100000, 15.0)):
        D = cargar(os.path.join(car, f'{par}_m5_est.csv.gz'), 'Europe/London')
        for nom, a, b in (('G1 Londres rango 00–07 (central)', 0, 420), ('G1 vecino rango 00–06', 0, 360), ('G1 vecino rango 00–08', 0, 480)):
            filas.append((f'{par.upper()} {nom}', lambda k, D=D, a=a, b=b, usd=usd, costo=costo: ruptura(D, a, b, 720, 960, usd, costo, k)))
        for nom, a, b in (('G2 ORB 08:00–08:30 (central)', 480, 510), ('G2 vecino 15 min', 480, 495), ('G2 vecino 60 min', 480, 540)):
            filas.append((f'{par.upper()} {nom}', lambda k, D=D, a=a, b=b, usd=usd, costo=costo: ruptura(D, a, b, 720, 960, usd, costo, k)))
    DG = cargar(os.path.join(car, 'xauusd_m5_est.csv.gz'), 'America/New_York')
    for nom, a, b in (('G3 oro COMEX 08:20–08:50 (central)', 500, 530), ('G3 vecino 15 min', 500, 515), ('G3 vecino 60 min', 500, 560)):
        filas.append((f'XAUUSD {nom}', lambda k, a=a, b=b: ruptura(DG, a, b, 720, 805, 100, 40.0, k)))
    print('| Mercado y variante | Días | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2011–18 $/día (t) |')
    print('|---|---|---|---|---|---|---|')
    for nom, f in filas:
        s = f(1.0); s2 = f(2.0); a = s[s.index >= '2019-01-01']; b = s[(s.index >= '2011-01-01') & (s.index < '2019-01-01')]
        h = len(a)//2; c = a.to_frame('s').join(BOT.rename('b'), how='inner').corr().iloc[0, 1]
        print(f"| {nom} | {len(a)} | {a.mean():+.2f} ({ts(a):+.2f}) | {a.iloc[:h].mean():+.2f} / {a.iloc[h:].mean():+.2f} | {s2[s2.index >= '2019-01-01'].mean():+.2f} | {c:+.2f} | {b.mean():+.2f} ({ts(b):+.2f}) |", flush=True)
