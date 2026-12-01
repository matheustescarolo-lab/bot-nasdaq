"""¿Diciembre es mal mes para empezar? $/día por MNQ base del bot completo por mes del año (8 años, Dukascopy).
Usa sobre_series.pkl, que genera sobreajuste.py."""
import pickle, numpy as np, pandas as pd
S = pickle.load(open('sobre_series.pkl', 'rb')); x = pd.Series(S['full'], index=pd.to_datetime(S['fechas']))
t = lambda s: s.mean()/s.std()*np.sqrt(len(s))
print('mes:', ' '.join(f'{k}:{v:.0f}' for k, v in x.groupby(x.index.month).mean().items()))
d = x[x.index.month == 12]
print('diciembre por año:', ' · '.join(f'{y}: {d[d.index.year == y].mean():+.0f}' for y in sorted(set(d.index.year))))
a, b = d[d.index.day <= 15], d[d.index.day > 15]
print(f'1–15 dic {a.mean():.1f} (t {t(a):.1f}) · 16–31 dic {b.mean():.1f} (t {t(b):.1f}) · resto del año {x[x.index.month != 12].mean():.1f}')
