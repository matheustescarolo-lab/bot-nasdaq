"""Ronda 8: P5 al revés en S&P y Dow (ver PREREGISTRO.md)."""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda4'))
from comun import R, USD, COSTO, dias, ts

def p5_reves(D, esc, k=1.0):
    ks = sorted(D); hist = {0: [], 72: []}; out = {}
    for d in ks:
        g = D[d]; tot = 0.0; hubo = False
        for i0 in (0, 72):
            r = (g['c'][i0+5]-g['o'][i0])*esc[d]
            if len(hist[i0]) >= 20:
                sg = -np.sign(sum(hist[i0][-20:]))
                if sg: tot += sg*r*USD - k*COSTO; hubo = True
            hist[i0].append(r/(g['o'][i0]*esc[d]))
        out[d] = tot if hubo else 0.0
    return pd.Series(out)

if __name__ == '__main__':
    NQ = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0)
    cn = pd.Series({d: NQ[d]['c'][-1] for d in NQ})
    print('| Mercado | Días | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 |\n|---|---|---|---|---|')
    for nom, f in (('NQ (referencia, ya visto)', 'historia_nas_dukascopy.csv'), ('S&P 500', 'extra/m5_usa500idxusd.csv'), ('Dow', 'extra/m5_usa30idxusd.csv')):
        D = dias(os.path.join(R, f), 1.0); c = pd.Series({d: D[d]['c'][-1] for d in D})
        esc = (cn/c).reindex(sorted(D)).ffill().bfill().to_dict()             # mismo nivel de $ que el NQ
        s = p5_reves(D, esc); s = s.iloc[20:]; s2 = p5_reves(D, esc, 2.0).iloc[20:]; h = len(s)//2
        print(f'| {nom} | {len(s)} | {s.mean():+.2f} ({ts(s):+.2f}) | {s.iloc[:h].mean():+.2f} / {s.iloc[h:].mean():+.2f} | {s2.mean():+.2f} |')
