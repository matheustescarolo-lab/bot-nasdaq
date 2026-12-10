"""Ronda 5 (ver PREREGISTRO.md): F1 NR7/NR4/NR10, F2 día interior (capas del ORB) y F3 ruptura del rango del mediodía.
Detalle fijado antes de correr: en F3, si una misma vela rompe los dos lados, se cuenta como pérdida del rango completo."""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda4')); sys.path.insert(0, os.path.join(AQ, '..', 'scripts'))
from comun import R, USD, COSTO, dias, bot_series, resumen, ts

def orb_por_dia(arch, esc, con_fomc):
    here = os.getcwd(); from noticias_10am import cargar
    G = cargar(arch, esc); os.chdir(here); arr, K, FOMC, U = G['arr'], G['K'], G['FOMC'], G['USD']; out = {}; rng = {}; hl = {}
    for k in range(len(arr)):
        g = arr[k]; d = pd.Timestamp(g.d)
        hi = max(getattr(g, 'h', g.c)); lo = min(getattr(g, 'l', g.c)); rng[d] = hi-lo; hl[d] = (hi, lo)
    for k in K:
        g = arr[k]; d = pd.Timestamp(g.d); r1 = arr[k-1].c[-1]/arr[k-2].c[-1]-1
        if (con_fomc and d in FOMC) or r1 < -0.02: continue
        tr = G['orb_x'](g)
        if tr: out[d] = sum(s*(x-e)*U-3 for s, e, x, i, j in tr)
    return pd.Series(out), pd.Series(rng), hl

def capa(orb, rng, hl, tipo, n=7):
    fechas = list(rng.index); pos = {d: i for i, d in enumerate(fechas)}; m = []
    for d in orb.index:
        i = pos[d]
        if tipo == 'nr':
            v = rng.iloc[i-n:i].values; m.append(i >= n+1 and v[-1] == v.min())
        else:
            a, b = hl[fechas[i-1]], hl[fechas[i-2]]; m.append(a[0] < b[0] and a[1] > b[1])
    return np.array(m)

def dif(x, m):
    a, b = x[m], x[~m]; se = np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)); return a.mean(), b.mean(), (a.mean()-b.mean())/se, len(a)

def f3(D, i0, i1, fomc, k=1.0):
    out = {}
    for d in sorted(D):
        g = D[d]; pnl = 0.0
        if d not in fomc:
            hi = g['h'][i0:i1+1].max(); lo = g['l'][i0:i1+1].min()
            for t in range(i1+1, 77):
                up, dn = g['h'][t] >= hi, g['l'][t] <= lo
                if up and dn: pnl = -(hi-lo)*USD - k*COSTO; break
                if up or dn:
                    s = 1 if up else -1; e = max(hi, g['o'][t]) if up else min(lo, g['o'][t]); stop = lo if up else hi; x = g['c'][76]
                    for u in range(t+1, 77):
                        if (g['l'][u] <= stop) if s > 0 else (g['h'][u] >= stop): x = min(stop, g['o'][u]) if s > 0 else max(stop, g['o'][u]); break
                    pnl = s*(x-e)*USD - k*COSTO; break
        out[d] = pnl
    return pd.Series(out)

if __name__ == '__main__':
    A_arch = os.path.join(R, 'historia_nas_dukascopy.csv'); B_arch = os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv')
    oA, rA, hA = orb_por_dia(A_arch, 1.0, True); oB, rB, hB = orb_por_dia(B_arch, 3.0, False)
    print('### Capas del ORB ($/trade)\n\n| Patrón | Periodo | Días patrón | ORB $/trade patrón | resto | t dif. | 1.ª mitad dif. | 2.ª mitad dif. |\n|---|---|---|---|---|---|---|---|')
    for nom, tipo, n in (('F1 NR7 (central)', 'nr', 7), ('F1 vecino NR4', 'nr', 4), ('F1 vecino NR10', 'nr', 10), ('F2 día interior', 'in', 0)):
        for per, o, r, h in (('2019–26', oA, rA, hA), ('2011–18', oB, rB, hB)):
            m = capa(o, r, h, tipo, n); e, x, t, c = dif(o, m); H = len(o)//2
            e1, x1, _, _ = dif(o.iloc[:H], m[:H]); e2, x2, _, _ = dif(o.iloc[H:], m[H:])
            print(f'| {nom} | {per} | {c} | {e:+.1f} | {x:+.1f} | {t:+.2f} | {e1-x1:+.1f} | {e2-x2:+.1f} |')
    sys.path.insert(0, os.path.join(R, 'investigacion', 'scripts')); src = open(os.path.join(R, 'investigacion', 'scripts', 'calendario.py')).read().split('T=pd.read_pickle')[0]
    Gc = {}; exec(src, Gc); F = Gc['FOMC']; fomc = set(pd.to_datetime(F.split() if isinstance(F, str) else F))
    DA = dias(A_arch, 1.0); DB = dias(B_arch, 3.0); BOT = bot_series()
    print('\n### F3 ruptura del mediodía (1 MNQ)\n\n| Variante | Días con operación | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2011–18 $/día (t) |\n|---|---|---|---|---|---|---|')
    for nom, i0, i1 in (('F3 12:00–13:00 (central)', 30, 41), ('F3 vecino 11:30–12:30', 24, 35), ('F3 vecino 12:30–13:30', 36, 47)):
        a = f3(DA, i0, i1, fomc); ra = resumen(a, BOT['2019–26']); a2 = f3(DA, i0, i1, fomc, 2.0)
        b = f3(DB, i0, i1, set()); rb = resumen(b, BOT['2011–18'])
        print(f"| {nom} | {ra['activos']} | {ra['m']:+.2f} ({ra['t']:+.2f}) | {ra['h1']:+.2f} / {ra['h2']:+.2f} | {a2.mean():+.2f} | {ra['corr']:+.2f} | {rb['m']:+.2f} ({rb['t']:+.2f}) |")
