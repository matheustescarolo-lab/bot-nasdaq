"""Ronda 12-b (PREREGISTRO_MUNDO.md): D1 y D4 en 7 índices mundiales, retornos en % del nominal."""
import sys, numpy as np, pandas as pd
COST, SW = 0.0002, 0.06/360
IDX = {'spx': 'S&P 500', 'grx': 'DAX', 'frx': 'CAC 40', 'ukx': 'FTSE 100', 'aux': 'ASX 200', 'hkx': 'Hang Seng', 'jpx': 'Nikkei 225'}

def diario(arch):
    d = pd.read_csv(arch, header=None, names=['t', 'o', 'h', 'l', 'c'], usecols=[0, 1, 2, 3, 4]) if False else pd.read_csv(arch)
    d.columns = ['t', 'o', 'h', 'l', 'c'] + list(d.columns[5:]); d['t'] = pd.to_datetime(d.t)
    dia = (d.t + pd.Timedelta(hours=7)).dt.normalize()            # 17:00 → día siguiente
    g = d.groupby(dia).agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), n=('c', 'size'))
    g = g[(g.index.dayofweek < 5) & (g.n >= 24)]                   # al menos 2 h de datos
    return g

def correr(DF, regla):
    c, h, l = DF.c.values, DF.h.values, DF.l.values; n = len(c); r = np.zeros(n)
    dcal = np.r_[1, np.diff(DF.index.values).astype('timedelta64[D]').astype(int)]
    ibs = (c-l)/np.where(h > l, h-l, np.nan); i = 0
    while i < n-1:
        ent = (ibs[i] < 0.2) if regla == 'D1' else (i >= 3 and c[i] < c[i-1] < c[i-2] < c[i-3])
        if not ent: i += 1; continue
        i0 = i; j = i
        while j < n-1:
            j += 1; r[j] += c[j]/c[j-1]-1 - SW*dcal[j]
            if regla == 'D1' or c[j] > c[j-1] or j-i0 >= 5: break
        r[j] -= COST; i = j
    return pd.Series(r, index=DF.index)

def t_(x): x = np.asarray(x); return x.mean()/x.std(ddof=1)*np.sqrt(len(x))

if __name__ == '__main__':
    D = {k: diario(f'/tmp/mundo/{k}{"usd" if k=="spx" else ""}' if False else next(iter([f for f in __import__('glob').glob(f'/tmp/mundo/{k}*_m5.csv.gz')]))) for k in IDX}
    for regla in ('D1', 'D4'):
        S = pd.DataFrame({k: correr(D[k], regla) for k in IDX})
        print(f'\n## {regla}\n| Índice | Días | pb/día 2011–18 (t) | pb/día 2019–26 (t) | Total (t) |\n|---|---|---|---|---|')
        for k in IDX:
            s = S[k].dropna(); a, b = s[s.index < '2019-01-01'], s[s.index >= '2019-01-01']
            print(f'| {IDX[k]} | {len(s)} | {a.mean()*1e4:+.2f} ({t_(a):+.2f}) | {b.mean()*1e4:+.2f} ({t_(b):+.2f}) | {s.mean()*1e4:+.2f} ({t_(s):+.2f}) |')
        p = S.mean(axis=1, skipna=True); a, b = p[p.index < '2019-01-01'], p[p.index >= '2019-01-01']
        pos = sum(S[k].dropna().mean() > 0 for k in IDX)
        ok = a.mean() > 0 and b.mean() > 0 and pos >= 5 and t_(p) >= 2
        print(f'| **Promedio 7 índices** | {len(p)} | {a.mean()*1e4:+.2f} ({t_(a):+.2f}) | {b.mean()*1e4:+.2f} ({t_(b):+.2f}) | {p.mean()*1e4:+.2f} ({t_(p):+.2f}) |')
        print(f'Índices positivos: {pos}/7 → {"✅ PASA" if ok else "❌ NO PASA"}')
