"""Ronda 7 (ver PREREGISTRO.md): ORB y zona de ruido del bot aplicados a BTC a las 9:30 NY.
Escala (fijada antes de correr; aclaración del pre-registro): factor suave = promedio de 60 días del cierre del NQ / promedio de
60 días del cierre de BTC, hasta ayer. Un factor diario puro rompería los retornos entre días (filtro de caída, cierre de ayer).
Uso: python ronda7.py <ruta a btcusdt_m5_utc.csv.gz>"""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda4')); sys.path.insert(0, os.path.join(AQ, '..', 'scripts'))
from comun import R, bot_series, ts

def preparar(f):
    b = pd.read_csv(f); b['utc'] = pd.to_datetime(b.utc, format='mixed')
    b['ny'] = b.utc.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None)
    m = b.ny.dt.hour*60 + b.ny.dt.minute; b = b[(m >= 570) & (m < 960)]
    nq = pd.read_csv(os.path.join(R, 'historia_nas_dukascopy.csv'), parse_dates=['ny']); dias = set(nq.ny.dt.normalize())
    b = b[b.ny.dt.normalize().isin(dias)]
    n = b.groupby(b.ny.dt.normalize()).size(); ok = n[n == 78].index; b = b[b.ny.dt.normalize().isin(ok)].copy()
    cn = nq.groupby(nq.ny.dt.normalize()).close.last(); cb = b.groupby(b.ny.dt.normalize()).close.last()
    fac = (cn.reindex(cb.index).rolling(60).mean() / cb.rolling(60).mean()).shift(1).dropna()
    b = b[b.ny.dt.normalize().isin(fac.index)].copy(); x = fac.reindex(b.ny.dt.normalize()).values
    for c in ('open', 'high', 'low', 'close'): b[c] = b[c]*x
    b['tick_volume'] = b.vol; b['spread'] = 0
    arch = '/tmp/btc_escalado.csv'; b[['ny', 'open', 'high', 'low', 'close', 'tick_volume', 'spread']].to_csv(arch, index=False); return arch

def series(arch, costo_pct):
    here = os.getcwd(); from noticias_10am import cargar
    G = cargar(arch, 1.0); os.chdir(here); arr, K, U = G['arr'], G['K'], G['USD']; O = {}; Rr = {}
    for k in K:
        g = arr[k]; d = pd.Timestamp(g.d); r1 = arr[k-1].c[-1]/arr[k-2].c[-1]-1
        c = lambda e: costo_pct*U*e                                           # % del nocional (1 MNQ eq. = $2 × precio)
        O[d] = 0.0 if r1 < -0.02 else sum(s*(x-e)*U - c(e) for s, e, x, i, j in G['orb_x'](g))
        hist = [np.abs(arr[j].c/arr[j].o[0]-1) for j in range(k-14, k)]
        Rr[d] = 0.0 if r1 < -0.01 else sum(s*(x-e)*U - c(e) for s, e, x, i, j in G['ruido_x'](g, hist, arr[k-1].c[-1], True, 0.01))
    return pd.Series(O), pd.Series(Rr)

if __name__ == '__main__':
    arch = preparar(sys.argv[1]); BOT = bot_series()['2019–26']
    o1, r1 = series(arch, 0.001); o2, r2 = series(arch, 0.002)
    print('| Estrategia en BTC | Días | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2018 $/día |')
    print('|---|---|---|---|---|---|---|')
    for nom, s, s2 in (('H1 ORB 30 min', o1, o2), ('H2 Zona de ruido', r1, r2), ('H1+H2 juntas', o1+r1, o2+r2)):
        a = s[s.index >= '2019-01-01']; b = s[s.index < '2019-01-01']; h = len(a)//2
        c = a.to_frame('s').join(BOT.rename('b'), how='inner').corr().iloc[0, 1]
        print(f"| {nom} | {len(a)} | {a.mean():+.2f} ({ts(a):+.2f}) | {a.iloc[:h].mean():+.2f} / {a.iloc[h:].mean():+.2f} | {s2[s2.index >= '2019-01-01'].mean():+.2f} | {c:+.2f} | {b.mean():+.2f} ({len(b)} d) |")
