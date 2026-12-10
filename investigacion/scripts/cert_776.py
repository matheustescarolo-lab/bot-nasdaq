"""Certificación 7/7/6 vs 6/6/6 (10-dic-2026): por año de arranque, emparejado (mismos arranques)."""
import numpy as np, os, pandas as pd
src = open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]; exec(src)
PEN = float(os.environ.get('PEN', '14'))
starts = np.arange(0, N - H, 2); yr = np.array([fechas[s].year for s in starts])
a = np.array([anio(s, 6, 6, 6, PEN)[0] for s in starts]); b = np.array([anio(s, 7, 7, 6, PEN)[0] for s in starts])
d = b - a
print(f'PEN {PEN}: 6/6/6 prom ${a.mean():,.0f} med ${np.median(a):,.0f} pierde {np.mean(a<0):.0%} | 7/7/6 prom ${b.mean():,.0f} med ${np.median(b):,.0f} pierde {np.mean(b<0):.0%}')
print(f'diferencia emparejada: prom ${d.mean():,.0f}; gana 7/7/6 en {np.mean(d>0):.0%} de arranques, pierde en {np.mean(d<0):.0%}, empata {np.mean(d==0):.0%}')
# incertidumbre: bootstrap por bloques de 63 arranques (~6 meses), arranques muy solapados
rng = np.random.default_rng(0); L = 63; n = len(d); bs = []
for _ in range(4000):
    idx = np.concatenate([np.arange(i, min(i+L, n)) for i in rng.integers(0, n, n//L+1)])[:n]; bs.append(d[idx].mean())
print(f'bootstrap por bloques: IC 90% de la diferencia media [{np.percentile(bs,5):,.0f}, {np.percentile(bs,95):,.0f}]; P(dif>0) {np.mean(np.array(bs)>0):.0%}')
for y in sorted(set(yr)):
    m = yr == y; print(f'  arranques {y}: 6/6/6 ${np.median(a[m]):,.0f} · 7/7/6 ${np.median(b[m]):,.0f} · dif media ${d[m].mean():+,.0f} · pierde 6/6/6 {np.mean(a[m]<0):.0%} vs 7/7/6 {np.mean(b[m]<0):.0%}')
