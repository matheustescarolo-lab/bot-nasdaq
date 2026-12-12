"""AUDIT_001 A4: el DAX con la malla ORIGINAL del pre-registro (m 15/30/60 × BE 0.5% / 1% / sin BE), elegido en 2011–18 por Sharpe."""
import sys, os, numpy as np, pandas as pd
aqui = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], sys.argv[1]]; G = {}
exec(open(os.path.join(aqui, 'multimercado.py')).read().split("if __name__ == '__main__':")[0], G)
x = G['leer']('grxeur'); dias, _ = G['sesiones'](x, 'NY', 'Europe/Berlin', '09:00', '17:30'); f = pd.DatetimeIndex(sorted(dias)); tr = f.year < 2019
res = {}
for m in (15, 30, 60):
    for b in (0.5, 1.0, None):
        res[(m, b)] = np.array([G['orb'](dias[d], m, b, 0.008) for d in f])
mejor = max(res, key=lambda k: G['st'](res[k][tr])[2])
for k, v in res.items():
    a, t = G['st'](v[~tr])[:2]; at, tt = G['st'](v[tr])[:2]
    print(f"{'→' if k == mejor else ' '} m{k[0]} BE {k[1]}: 2011–18 {at*1e4:+.2f} (t {tt:+.1f}) · 2019–26 {a*1e4:+.2f} (t {t:+.1f})")
print('Elegida con la malla original:', mejor, '· mediana de la malla en prueba', round(np.median([v[~tr].mean() for v in res.values()])*1e4, 2))
