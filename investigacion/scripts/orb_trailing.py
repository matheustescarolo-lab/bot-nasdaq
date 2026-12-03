"""¿Trailing / escalera en el ORB? (3-dic-2026). Reglas congeladas del bot, solo cambia la gestión del ORB tras entrar.
Corre en la carpeta del mercado (2019–26 o 2011–18)."""
import numpy as np, pandas as pd
exec(open('sobreajuste.py').read().split('def dia(')[0].replace("CACHE = 'sobre_cache.pkl'", "CACHE = 'no_cache'"))
def orb_r(g, regla, sac=0.006):
    o, h, l, c = g.o, g.h, g.l, g.c; hi, lo = h[:6].max(), l[:6].min()
    for i in range(6, R.CIERRE+1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            s = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1
            return [(s, max(hi, o[i]) if s == 1 else min(lo, o[i]), lo if s == 1 else hi, i, i)]
        if up or dn:
            s = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): return [(s, e, st, i, i)]
            if sac and s*(c[i]/c[i-1]-1) < -sac: return [(s, e, c[i], i, i)]
            maxp = max(0, (c[i]-e)*s*R.USD)
            for j in range(i+1, R.CIERRE+1):
                x, maxp = R.gestiona(s, e, j, g, st, None, regla, maxp)
                if x is not None: return [(s, e, x, i, j)]
                if sac and s*(c[j]/c[j-1]-1) < -sac: return [(s, e, c[j], i, j)]
            return [(s, e, c[R.CIERRE], i, R.CIERRE)]
    return []
r = ruido_vec(True, 0.01)
fed = np.array([pd.Timestamp(arr[k].d) in R.FOMC for k in K])
t = lambda x: x.mean()/x.std(ddof=1)*np.sqrt(len(x))
print('regla del ORB (por MNQ)            | ORB $/día | t     | Sharpe ORB | Sharpe ORB+ruido | días ORB > +$300')
for nom, regla in (('actual: break even a +$150', dict(tipo='be', activa=150)),
                   ('escalera desde +$200', dict(tipo='escalera', activa=200)),
                   ('escalera desde +$300', dict(tipo='escalera', activa=300)),
                   ('trailing $150 desde +$200', dict(tipo='trailing', activa=200, dist=150)),
                   ('trailing $250 desde +$300', dict(tipo='trailing', activa=300, dist=250)),
                   ('trailing $400 desde +$400', dict(tipo='trailing', activa=400, dist=400))):
    o = np.array([0.0 if fed[n] else pnl(orb_r(arr[k], regla), 3) for n, k in enumerate(K)])
    print(f'{nom:34s} | {o.mean():8.1f} | {t(o):+5.1f} | {sh(o):10.2f} | {sh(o + r):16.2f} | {(o > 300).mean():6.1%}')
