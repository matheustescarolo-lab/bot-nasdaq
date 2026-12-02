"""Mezcla ORB / zona de ruido (2-dic-2026). Reglas congeladas del bot (ORB BE $150 + sacudida 0.6% + sin ORB en Fed; ruido con
escalera y stop 1%), sin capas. Mismo total de 12 MNQ repartido distinto. Corre en la carpeta del mercado (2019–26 o 2011–18)."""
import numpy as np, pandas as pd
exec(open('sobreajuste.py').read().split('def dia(')[0].replace("CACHE = 'sobre_cache.pkl'", "CACHE = 'no_cache'"))
o = np.array([0.0 if pd.Timestamp(arr[k].d) in R.FOMC else pnl(orb_p(arr[k], 150, 0.006), 3) for k in K])
r = ruido_vec(True, 0.01)
t = lambda x: x.mean()/x.std(ddof=1)*np.sqrt(len(x))
def dd(x):
    c = np.cumsum(x); return (np.maximum.accumulate(c) - c).max()
print(f'días {len(o)} · corr ORB-ruido {np.corrcoef(o, r)[0,1]:+.2f}')
print('ORB/ruido (MNQ) | $/día  | t     | Sharpe | peor día | máx caída | días < −$1,500')
for wo, wr in ((6, 6), (4, 8), (3, 9), (2, 10), (0, 12), (0, 6)):
    x = wo*o + wr*r
    print(f'{wo:>3}/{wr:<3}          | {x.mean():6.0f} | {t(x):+5.1f} | {sh(x):5.2f}  | {x.min():8.0f} | {dd(x):9.0f} | {(x < -1500).mean():6.1%}')

# Reto FTMO 100K simplificado a nivel diario (mismo modelo para las dos épocas): fase 1 = +$10,000 antes de −$10,000 total o un día
# peor que −$5,000; tamaño fijo; costos «realista» extra $14/día por MNQ en días con operación (como ftmo_plan_intradia).
def reto(x, opera, mnq, dias=126):
    res = []
    for s in range(0, len(x) - dias, 2):
        bal = 0.0; out = 'vence'
        for d in range(dias):
            v = x[s+d] - (14*mnq if opera[s+d] else 0)
            if v <= -5000 or bal + v <= -10000: out = 'quema'; break
            bal += v
            if bal >= 10000: out = 'pasa'; break
        res.append(out)
    res = np.array(res); return (res == 'pasa').mean(), (res == 'quema').mean()
print('Reto fase 1 (6 meses) · ORB/ruido | pasa | quema')
for wo, wr in ((3, 3), (2, 4), (1.5, 4.5), (1, 5), (0, 6)):
    x = wo*o + wr*r; op = (o != 0) | (r != 0)
    p, q = reto(x, op, (wo + wr)/2)
    print(f'   {wo}/{wr} | {p:5.0%} | {q:5.0%}')
