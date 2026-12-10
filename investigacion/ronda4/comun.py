"""Utilidades comunes de la ronda 4 (ver PREREGISTRO.md)."""
import os, sys, pickle, numpy as np, pandas as pd
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
USD, COSTO, SWAP = 2.0, 3.0, 0.06/360
CACHE = '/tmp/ronda4_cache.pkl'

def dias(arch, esc):
    d = pd.read_csv(arch, parse_dates=['ny']); out = {}
    for f, g in d.groupby(d.ny.dt.date):
        g = g.sort_values('ny')
        if len(g) != 78: continue
        out[pd.Timestamp(f)] = dict(o=g.open.values*esc, h=g.high.values*esc, l=g.low.values*esc,
                                    c=g.close.values*esc, v=g.tick_volume.values.astype(float))
    return out

def bot_series():
    """Serie diaria del bot (ORB + ruido, reglas base, 1 MNQ) para correlación, por época."""
    if os.path.exists(CACHE): return pickle.load(open(CACHE, 'rb'))
    sys.path.insert(0, os.path.join(R, 'investigacion', 'scripts')); here = os.getcwd()
    from noticias_10am import cargar, serie
    A = cargar(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); oA, rA = serie(A)
    B = cargar(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0); oB, rB = serie(B, False)
    os.chdir(here); out = {'2019–26': oA+rA, '2011–18': oB+rB}; pickle.dump(out, open(CACHE, 'wb')); return out

def ts(x): x = np.asarray(x, float); return x.mean()/x.std(ddof=1)*np.sqrt(len(x)) if len(x) > 2 and x.std() > 0 else 0.0

def resumen(s, bot=None):
    """s: Series diaria (todos los días hábiles del periodo, ceros incluidos)."""
    h = len(s)//2
    c = s.to_frame('s').join(bot.rename('b'), how='inner').corr().iloc[0, 1] if bot is not None else np.nan
    return dict(m=s.mean(), t=ts(s), h1=s.iloc[:h].mean(), h2=s.iloc[h:].mean(), activos=int((s != 0).sum()), corr=c)
