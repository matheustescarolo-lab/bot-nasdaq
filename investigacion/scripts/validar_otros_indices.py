"""Validación con otros datos: mismas reglas congeladas del bot (ORB 30 min + zona de ruido; BE $150, sacudida 0.6%, sin ORB en Fed,
escalera, stop 1%), sin capas, en otro índice escalado al nivel del Nasdaq (mismos costos en bps). Corre en la carpeta del mercado."""
import numpy as np, pandas as pd
exec(open('sobreajuste.py').read().split('def dia(')[0].replace("CACHE = 'sobre_cache.pkl'", "CACHE = 'no_cache'"))
o = np.array([0.0 if pd.Timestamp(arr[k].d) in R.FOMC else pnl(orb_p(arr[k], 150, 0.006), 3) for k in K])
r = ruido_vec(True, 0.01)
o0 = orb_vec(None, None, fed=False); r0 = ruido_vec(False, None)
px = np.array([arr[k].o[0] for k in K]); yrs = f.year.values
t = lambda x: x.mean()/x.std(ddof=1)*np.sqrt(len(x))
for nom, x in (('ORB', o), ('Ruido', r), ('ORB + ruido', o + r), ('desnudo (sin reglas de ejecución)', o0 + r0)):
    b = x/px*1e4
    print(f"{nom:34} ${x.mean():6.1f}/día (t {t(x):+.1f}; bps t {t(b):+.1f}) · Sharpe {sh(x):.2f} · 1.ª mitad ${x[h1].mean():5.1f} · 2.ª mitad ${x[h2].mean():5.1f}")
tot = o + r
print('por año:', ' · '.join(f"{y}: {tot[yrs == y].mean():+.0f}" for y in sorted(set(yrs))), '| años positivos', sum(tot[yrs == y].mean() > 0 for y in sorted(set(yrs))), 'de 8')
pd.DataFrame(dict(o=o, r=r), index=f).to_pickle('val_serie.pkl')
