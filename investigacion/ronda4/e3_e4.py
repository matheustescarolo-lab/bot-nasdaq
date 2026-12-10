"""E3 spread NQ–S&P dentro del día y E4 adelanto de los 7 gigantes (5 min). Reglas en PREREGISTRO.md. Solo 2019–26."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import R, USD, COSTO, dias, bot_series, resumen

def e3(N, E, k_sig=2.0, k=1.0):
    ks = [d for d in sorted(N) if d in E]; out = {}
    cN = np.array([N[d]['c'][76] for d in ks]); cE = np.array([E[d]['c'][76] for d in ks])
    rN = np.diff(np.log(cN), prepend=np.nan); rE = np.diff(np.log(cE), prepend=np.nan)
    Dhist = []
    for i, d in enumerate(ks):
        n, e = N[d], E[d]
        dd = (n['c']/n['o'][0]-1)
        if i >= 61:
            x, y = rE[i-60:i], rN[i-60:i]; beta = np.cov(x, y)[0, 1]/np.var(x, ddof=1)
            dd = (n['c']/n['o'][0]-1) - beta*(e['c']/e['o'][0]-1)
        if len(Dhist) >= 20 and i >= 61:
            sig = np.std(np.array(Dhist[-20:]), axis=0, ddof=1); pnl = 0.0
            for t in range(5, 76):
                if sig[t] > 0 and abs(dd[t]) > k_sig*sig[t]:
                    s = -np.sign(dd[t]); x = 76
                    for u in range(t+1, 77):
                        if np.sign(dd[u]) != np.sign(dd[t]) or u == 76: x = u; break
                    uE = beta*USD*n['c'][t]/e['c'][t]
                    pnl = s*(n['c'][x]-n['c'][t])*USD - s*uE*(e['c'][x]-e['c'][t]) - 2*k*COSTO
                    break
            out[d] = pnl
        if i >= 61: Dhist.append(dd)
    return pd.Series(out)

GIG = ['aaplususd', 'msftususd', 'nvdaususd', 'amznususd', 'googlususd', 'fbususd', 'tslaususd']

def e4(N, S, thr=0.0015, k=1.0):
    out = {}
    for d in sorted(N):
        if not all(d in s for s in S): continue
        n = N[d]; rn = n['c']/np.r_[n['o'][0], n['c'][:-1]] - 1
        rg = np.mean([s[d]['c']/np.r_[s[d]['o'][0], s[d]['c'][:-1]] - 1 for s in S], axis=0)
        pos = 0; pnl = 0.0
        for t in range(6, 76):
            sen = rg[t]-rn[t]; nuevo = 1 if sen > thr else (-1 if sen < -thr else 0)
            if nuevo != pos: pnl -= k*COSTO/2*abs(nuevo-pos); pos = nuevo
            pnl += pos*(n['c'][t+1]-n['c'][t])*USD
        pnl -= k*COSTO/2*abs(pos); out[d] = pnl
    return pd.Series(out)

if __name__ == '__main__':
    N = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); E = dias(os.path.join(R, 'extra', 'm5_usa500idxusd.csv'), 1.0)
    S = [dias(os.path.join(R, 'extra', 'acciones', f'{g}.csv.gz'), 1.0) for g in GIG]
    BOT = bot_series()['2019–26']
    print('| Variante | Días con operación | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot |')
    print('|---|---|---|---|---|---|')
    for nom, f in (('E3 spread 2σ (central)', lambda k: e3(N, E, 2.0, k)), ('E3 vecino 1.5σ', lambda k: e3(N, E, 1.5, k)), ('E3 vecino 2.5σ', lambda k: e3(N, E, 2.5, k)),
                   ('E4 gigantes 0.15% (central)', lambda k: e4(N, S, 0.0015, k)), ('E4 vecino 0.10%', lambda k: e4(N, S, 0.0010, k)), ('E4 vecino 0.20%', lambda k: e4(N, S, 0.0020, k))):
        a = f(1.0); r = resumen(a, BOT); a2 = f(2.0)
        print(f"| {nom} | {r['activos']} | {r['m']:+.2f} ({r['t']:+.2f}) | {r['h1']:+.2f} / {r['h2']:+.2f} | {a2.mean():+.2f} | {r['corr']:+.2f} |", flush=True)
