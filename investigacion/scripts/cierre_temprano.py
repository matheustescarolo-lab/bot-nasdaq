"""¿Cerrar antes de las 15:55? (3-dic-2026). A) hora de cierre fija para ORB y ruido; B) cierre condicional del ORB:
a las 14:00 NY, si la ganancia abierta ya perdió la mitad de lo que llegó a ir (y llegó a +$200), se cierra.
Reglas congeladas del bot. Corre en la carpeta del mercado (2019–26 o 2011–18)."""
import numpy as np, pandas as pd
exec(open('sobreajuste.py').read().split('def dia(')[0].replace("CACHE = 'sobre_cache.pkl'", "CACHE = 'no_cache'"))
fed = np.array([pd.Timestamp(arr[k].d) in R.FOMC for k in K])
t = lambda x: x.mean()/x.std(ddof=1)*np.sqrt(len(x))
C0 = R.CIERRE
def hora(i): m = 9*60 + 30 + 5*(i+1); return f'{m//60}:{m%60:02d}'
print(f'A) cierre fijo (vela {C0} = {hora(C0)} hoy)  | ORB $/día (Sharpe) | ruido $/día (Sharpe) | juntos Sharpe')
for T in (C0, 66, 60, 54):
    R.CIERRE = T
    o = np.array([0.0 if fed[n] else pnl(orb_p(arr[k], 150, 0.006), 3) for n, k in enumerate(K)])
    r = ruido_vec(True, 0.01)
    print(f'   cierre {hora(T):5s}                     | {o.mean():6.1f} ({sh(o):5.2f})     | {r.mean():6.1f} ({sh(r):5.2f})       | {sh(o+r):5.2f}')
R.CIERRE = C0
U = R.USD
def orb_cond(g, corte=54, frac=0.5, activa=200, sac=0.006):
    o, h, l, c = g.o, g.h, g.l, g.c; hi, lo = h[:6].max(), l[:6].min()
    for i in range(6, C0+1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            s = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1
            return pnl([(s, max(hi, o[i]) if s == 1 else min(lo, o[i]), lo if s == 1 else hi, i, i)], 3)
        if up or dn:
            s = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): return pnl([(s, e, st, i, i)], 3)
            if sac and s*(c[i]/c[i-1]-1) < -sac: return pnl([(s, e, c[i], i, i)], 3)
            maxp = max(0, (c[i]-e)*s*U); regla = dict(tipo='be', activa=150)
            for j in range(i+1, C0+1):
                x, maxp = R.gestiona(s, e, j, g, st, None, regla, maxp)
                if x is not None: return pnl([(s, e, x, i, j)], 3)
                if sac and s*(c[j]/c[j-1]-1) < -sac: return pnl([(s, e, c[j], i, j)], 3)
                if j == corte and maxp >= activa and (c[j]-e)*s*U < frac*maxp: return pnl([(s, e, c[j], i, j)], 3)
            return pnl([(s, e, c[C0], i, C0)], 3)
    return 0.0
r = ruido_vec(True, 0.01)
print('B) ORB con cierre condicional                | ORB $/día (Sharpe) | juntos Sharpe')
for corte, frac in ((54, 0.5), (60, 0.5), (66, 0.5), (54, 0.3), (60, 0.3)):
    o = np.array([0.0 if fed[n] else orb_cond(arr[k], corte, frac) for n, k in enumerate(K)])
    print(f'   a las {hora(corte)}, si perdió >{int((1-frac)*100)}% de lo ganado  | {o.mean():6.1f} ({sh(o):5.2f})     | {sh(o+r):5.2f}')
