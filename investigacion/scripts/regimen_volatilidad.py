"""Exploratorio: ¿la ventaja depende de la volatilidad? Vol = promedio de |cierre/apertura−1| de los 14 días previos (sin ver el futuro)."""
import pickle, os, numpy as np, pandas as pd
exec(open('sobreajuste.py').read().split('def dia(')[0].replace("CACHE = 'sobre_cache.pkl'", "CACHE = 'sobre_cache.pkl' if os.path.exists('sobre_cache.pkl') and 'val_' not in os.getcwd() else 'no_cache'"))
o = np.array([0.0 if pd.Timestamp(arr[k].d) in R.FOMC else pnl(orb_p(arr[k], 150, 0.006), 3) for k in K]) if 'val_' in os.getcwd() else pickle.load(open('sobre_cache.pkl','rb'))[0][(150, 0.006)]
r = ruido_vec(True, 0.01) if 'val_' in os.getcwd() else pickle.load(open('sobre_cache.pkl','rb'))[1][(True, 0.01)]
vol = np.array([np.mean([abs(arr[j].c[-1]/arr[j].o[0]-1) for j in range(k-14, k)]) for k in K])
px = np.array([arr[k].o[0] for k in K])
pd.DataFrame(dict(o=o/px*1e4, r=r/px*1e4, vol=vol), index=f).to_pickle('regimen.pkl')
