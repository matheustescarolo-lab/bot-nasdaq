"""Ronda 12: revisión de meseta pre-registrada (parámetro ×0.67 y ×1.5) de las 2 aprobadas, más controles informativos:
S&P y Dow 2019–26, versión ejecutable (señal y operaciones al cierre de las 15:55) y sin fines de semana (FTMO Estándar)."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ronda12 import *

def diario55(D):
    f = sorted(D)
    return pd.DataFrame({'o': [D[d]['o'][0] for d in f], 'h': [D[d]['h'][:77].max() for d in f], 'l': [D[d]['l'][:77].min() for d in f],
                         'c': [D[d]['c'][76] for d in f]}, index=pd.DatetimeIndex(f))

def d1(DF, thr, k=1, sin_finde=False):
    I = indic(DF); ibs = I.ibs.values; wd = DF.index.dayofweek
    return maquina(DF, lambda i: 1 if ibs[i] < thr and not (sin_finde and wd[i] == 4) else 0, lambda j, i0, s: True, 1, k)

def d4(DF, n, k=1, sin_finde=False):
    c = DF.c.values; wd = DF.index.dayofweek
    ent = lambda i: 1 if i >= n and all(c[i-u] < c[i-u-1] for u in range(n)) and not (sin_finde and wd[i] == 4) else 0
    sale = lambda j, i0, s: c[j] > c[j-1] or (sin_finde and wd[j] == 4)
    return maquina(DF, ent, sale, 5, k)

def res(s, bot=None):
    h = len(s)//2; c = '' if bot is None else f"{pd.concat([s.rename('a'), bot.rename('b')], axis=1).fillna(0).loc[s.index.min():].corr().iloc[0,1]:+.2f}"
    return f'{s.mean():+.2f} ({ts(s):+.2f}) | {s.iloc[:h].mean():+.2f} / {s.iloc[h:].mean():+.2f} | {c}'

if __name__ == '__main__':
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); B = dias(os.path.join(X, 'nsx_m5_2011_2018.csv'), 3.0)
    S = dias(os.path.join(X, 'm5_usa500idxusd.csv'), 1.0); W = dias(os.path.join(X, 'm5_usa30idxusd.csv'), 1.0)
    DA, DB, DA5 = diario(A), diario(B), diario55(A)
    DS, DW = diario(S), diario(W)
    esc = {'S&P': (DS, 13000/DS.c.mean()), 'Dow': (DW, 13000/DW.c.mean())}      # mismo nominal medio que el NQ 2019–26 (aprox.)
    print('| Variante | NQ 2019–26 $/día (t) | 1.ª / 2.ª mitad | Corr. | NQ 2011–18 $/día (t) | S&P 2019–26 (t) | Dow 2019–26 (t) |\n|---|---|---|---|---|---|---|')
    for nom, fn, ps in (('D1 IBS <', d1, (0.2, 0.134, 0.3)), ('D4 bajistas seguidos', d4, (3, 2, 5, 4))):
        for p in ps:
            sa = fn(DA, p); sb = fn(DB, p)
            otros = []
            for k_, (DF, m) in esc.items():
                D2 = DF*m; otros.append(f'{fn(D2, p).mean():+.2f} ({ts(fn(D2, p)):+.2f})')
            print(f'| {nom} {p}{" (central)" if p in (0.2, 3) else ""} | {res(sa)} | | {sb.mean():+.2f} ({ts(sb):+.2f}) | {otros[0]} | {otros[1]} |')
    print('\n| Versión ejecutable (señal y operaciones a las 15:55) | NQ 2019–26 $/día (t) | 1.ª / 2.ª mitad | Corr. con D1 |\n|---|---|---|---|')
    a1 = d1(DA5, 0.2); a4 = d4(DA5, 3); f1 = d1(DA5, 0.2, sin_finde=True); f4 = d4(DA5, 3, sin_finde=True)
    for n, s in (('D1 a las 15:55', a1), ('D4 a las 15:55', a4), ('D1 a las 15:55 sin fin de semana', f1), ('D4 a las 15:55 sin fin de semana', f4)):
        print(f'| {n} | {res(s)} {pd.concat([s, a1], axis=1).corr().iloc[0,1]:+.2f} |')
    long_ = (DA.c.diff()*USD - SWAP*DA.c.shift()*USD).fillna(0)
    print(f'\nReferencia: estar siempre largo 1 MNQ en NQ 2019–26 (con swap) = {long_.mean():+.2f}/día. D1 está invertido {(d1(DA,0.2)!=0).mean():.0%} de los días.')
    print(f'Ganancia por día invertido: D1 {d1(DA,0.2)[d1(DA,0.2)!=0].mean():+.1f} vs siempre largo {long_.mean():+.1f}.')
