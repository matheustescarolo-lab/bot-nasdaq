"""Chequeos extra del DAX ORB (ver PREREGISTRO.md, sección de chequeos extra)."""
import sys, os, numpy as np, pandas as pd
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '.']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'multimercado.py')).read().split("if __name__ == '__main__':")[0])
x = leer('grxeur'); dias, n_esp = sesiones(x, 'NY', 'Europe/Berlin', '09:00', '17:30'); f = pd.DatetimeIndex(sorted(dias))
_orb = orb
def orb_var(g, m, b, cost, sac=True):
    if sac: return _orb(g, m, b, cost)
    import builtins
    o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values
    g2 = g.copy(); return _orb(g2, m, b, cost)
def serie(m, b, cost=0.008):
    return pd.Series([orb(dias[d], m, b, cost) for d in f], index=f)
print('1) Malla y vecinos (bp/día, t) · 2011–18 | 2019–26')
for m in (10, 15, 20, 25, 30, 60):
    fila = []
    for b in (0.15, 0.25, 0.35, 0.5, 1.0, None):
        s = serie(m, b); a, c = s[f.year < 2019], s[f.year >= 2019]
        fila.append(f"b{b}: {a.mean()*1e4:+.2f}({st(a)[1]:+.1f}) | {c.mean()*1e4:+.2f}({st(c)[1]:+.1f})")
    print(f'm{m}: ' + ' · '.join(fila), flush=True)
s = serie(15, 0.25)
print('2) Por año (m15 b0.25):', ' '.join(f"{y}:{v*1e4:+.1f}" for y, v in s.groupby(s.index.year).mean().items()), '· positivos', (s.groupby(s.index.year).mean() > 0).mean().round(2))
print('4) 2011–18', round(s[f.year < 2019].mean()*1e4, 2), 't', round(st(s[f.year < 2019])[1], 2), '· 2019–26', round(s[f.year >= 2019].mean()*1e4, 2), 't', round(st(s[f.year >= 2019])[1], 2), '· todo t', round(st(s)[1], 2))
s2 = serie(15, 0.25, 0.016); print('5) costos ×2: 2011–18', round(s2[f.year < 2019].mean()*1e4, 2), '· 2019–26', round(s2[f.year >= 2019].mean()*1e4, 2))
s.to_csv('/tmp/dax_orb15.csv')
