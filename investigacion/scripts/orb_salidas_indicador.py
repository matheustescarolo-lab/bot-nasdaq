"""¿Salida por indicador en el ORB (y reentrada si «vuela»)? (3-dic-2026). Reglas congeladas: rango 30 min, stop al otro lado,
break even a +$150/MNQ, sin ORB en Fed. Solo cambia la salida. Corre en la carpeta del mercado (2019–26 o 2011–18)."""
import numpy as np, pandas as pd
exec(open('sobreajuste.py').read().split('def dia(')[0].replace("CACHE = 'sobre_cache.pkl'", "CACHE = 'no_cache'"))
U = R.USD; FIN = R.CIERRE

def ema(c, n=9):
    out = np.empty_like(c); a = 2/(n+1); out[0] = c[0]
    for i in range(1, len(c)): out[i] = a*c[i] + (1-a)*out[i-1]
    return out

def gestiona(g, s, e, i0, st, modo, sac, e9, vw, activa=200):
    """Lleva una posición desde la vela i0+1. Devuelve (salida, vela)."""
    o, h, l, c = g.o, g.h, g.l, g.c; maxp = max(0, (c[i0]-e)*s*U); be = False
    for j in range(i0+1, FIN+1):
        if maxp >= 150: be = True
        nivel = st if not be else (max(st, e) if s == 1 else min(st, e))
        if (s == 1 and l[j] <= nivel) or (s == -1 and h[j] >= nivel):
            return (min(nivel, o[j]) if s == 1 else max(nivel, o[j])), j
        maxp = max(maxp, (h[j]-e)*U if s == 1 else (e-l[j])*U)
        if sac and s*(c[j]/c[j-1]-1) < -sac: return c[j], j
        if maxp >= activa:
            if modo == 'ema' and s*(c[j]-e9[j]) < 0: return c[j], j
            if modo == 'vwap' and s*(c[j]-vw[j]) < 0: return c[j], j
    return c[FIN], FIN

def orb_dia(g, modo, sac=0.006, reentra=False):
    o, h, l, c = g.o, g.h, g.l, g.c; hi, lo = h[:6].max(), l[:6].min()
    e9 = ema(c); tp = (h+l+c)/3; v = np.maximum(g.v, 1e-9); vw = np.cumsum(tp*v)/np.cumsum(v)
    for i in range(6, FIN+1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            s = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1
            return (lo-max(hi, o[i]))*U if s == 1 else (min(lo, o[i])-hi)*U*-1 - 0, 1
        if up or dn:
            s = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): return s*(st-e)*U - 3, 1
            if sac and s*(c[i]/c[i-1]-1) < -sac: return s*(c[i]-e)*U - 3, 1
            x, j = gestiona(g, s, e, i, st, modo, sac, e9, vw)
            tot = s*(x-e)*U - 3; n = 1
            if reentra and modo in ('ema', 'vwap'):
                ext = h[i:j+1].max() if s == 1 else l[i:j+1].min()          # extremo alcanzado antes de salir
                while j < FIN - 1:
                    k = next((m for m in range(j+1, FIN) if (s == 1 and h[m] > ext) or (s == -1 and l[m] < ext)), None)
                    if k is None: break
                    e2 = max(ext, o[k]) if s == 1 else min(ext, o[k])
                    st2 = l[j:k+1].min() if s == 1 else h[j:k+1].max()            # stop: el mínimo/máximo desde la salida
                    x, j = gestiona(g, s, e2, k, st2, modo, sac, e9, vw)
                    tot += s*(x-e2)*U - 3; n += 1
                    ext = max(ext, h[k:j+1].max()) if s == 1 else min(ext, l[k:j+1].min())
            return tot, n
    return 0.0, 0

r = ruido_vec(True, 0.01)
fed = np.array([pd.Timestamp(arr[k].d) in R.FOMC for k in K])
t = lambda x: x.mean()/x.std(ddof=1)*np.sqrt(len(x))
print('salida del ORB                                  | $/día | t     | Sharpe ORB | Sharpe ORB+ruido | operaciones/día')
for nom, modo, sac, re in (('actual (BE +$150, sacudida 0.6%)', None, 0.006, False),
                           ('sacudida más sensible 0.4%', None, 0.004, False),
                           ('sacudida más sensible 0.3%', None, 0.003, False),
                           ('cierre contra la EMA 9 (desde +$200)', 'ema', 0.006, False),
                           ('cierre contra el VWAP (desde +$200)', 'vwap', 0.006, False),
                           ('EMA 9 + reentrada si hace nuevo extremo', 'ema', 0.006, True),
                           ('VWAP + reentrada si hace nuevo extremo', 'vwap', 0.006, True)):
    res = [(0.0, 0) if fed[n] else orb_dia(arr[k], modo, sac, re) for n, k in enumerate(K)]
    o = np.array([x for x, _ in res]); ops = np.mean([m for _, m in res])
    print(f'{nom:47s} | {o.mean():5.1f} | {t(o):+5.1f} | {sh(o):10.2f} | {sh(o + r):16.2f} | {ops:5.2f}')
