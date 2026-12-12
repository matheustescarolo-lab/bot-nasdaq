"""SUPERADO por confirmar3.py (versión estricta con una vela de rezago; AUDIT_002 A3 de neon-rescate). Se conserva como registro.
"""Rescate 2 (PREREGISTRO_2.md): C1 D4 ejecutable a las 15:55 en muestras nuevas; C2 R12 como capa del bot."""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda12'))
from ronda12 import *
import importlib.util as _u
_sp = _u.spec_from_file_location('meseta12', os.path.join(AQ, '..', 'ronda12', 'meseta.py')); _m = _u.module_from_spec(_sp); _sp.loader.exec_module(_m)
diario55, d4 = _m.diario55, _m.d4
import glob

def sesiones_spx_ny():
    x = pd.read_csv(glob.glob('/tmp/mundo/spx*_m5.csv.gz')[0]); x['ny'] = pd.to_datetime(x.iloc[:, 0])
    x = x.rename(columns={'open': 'open', 'high': 'high', 'low': 'low', 'close': 'close'}); x['tick_volume'] = 0
    x = x[(x.ny.dt.strftime('%H:%M') >= '09:30') & (x.ny.dt.strftime('%H:%M') < '16:00') & (x.ny < '2019-01-01')]
    p = '/tmp/spx_2011_2018.csv'; x[['ny', 'open', 'high', 'low', 'close', 'tick_volume']].to_csv(p, index=False); return dias(p, 1.0)

def sh(x): x = np.asarray(x); return x.mean()/x.std(ddof=1)*np.sqrt(252)

if __name__ == '__main__':
    B = dias(os.path.join(X, 'nsx_m5_2011_2018.csv'), 3.0); S = dias(os.path.join(X, 'm5_usa500idxusd.csv'), 1.0)
    W = dias(os.path.join(X, 'm5_usa30idxusd.csv'), 1.0); S0 = sesiones_spx_ny()
    print('## C1 D4 ejecutable a las 15:55 (muestras nuevas)\n| Muestra | Días | $/día por unidad equivalente a 1 MNQ (t) | Sin fin de semana (t) |\n|---|---|---|---|')
    zs = []
    for nom, D in (('NQ 2011–18', B), ('S&P 2019–26', S), ('Dow 2019–26', W), ('S&P 2011–18 (HistData)', S0)):
        DF = diario55(D); m = 13000/DF.c.mean() if 'NQ' not in nom else 1.0; DF = DF*m
        s = d4(DF, 3); f = d4(DF, 3, sin_finde=True); zs.append(ts(s))
        print(f'| {nom} | {len(DF)} | {s.mean():+.2f} ({ts(s):+.2f}) | {f.mean():+.2f} ({ts(f):+.2f}) |')
    z = sum(zs)/np.sqrt(len(zs)); ok = all(v > 0 for v in zs) and z >= 2
    print(f'Stouffer de las 4: {z:+.2f} → {"✅ PASA" if ok else "❌ NO PASA"}')
    # C2
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0)
    src = open(os.path.join(R, 'investigacion', 'scripts', 'calendario.py')).read().split('T=pd.read_pickle')[0]; Gc = {}; exec(src, Gc)
    Fm = Gc['FOMC']; fomc = set(pd.to_datetime(Fm.split() if isinstance(Fm, str) else Fm))
    GA = cargar(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); oA, rA = serie(GA); os.chdir(here)
    GB = cargar(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0); oB, rB = serie(GB, False); os.chdir(here)
    rA12 = ideas_I(A, fomc, 1)['I13 hueco y sigue']; rB12 = ideas_I(B, set(), 1)['I13 hueco y sigue']
    print('\n## C2 R12 como capa del bot (1 MNQ cada uno)\n| Época | Sharpe bot | Sharpe bot + R12 | 1.ª mitad (bot → +R12) | 2.ª mitad | Corr. |\n|---|---|---|---|---|---|')
    oks = []
    for nom, bot, r in (('2019–26', oA+rA, rA12), ('2011–18', oB+rB, rB12)):
        df = pd.concat([bot.rename('b'), r.rename('r')], axis=1).fillna(0); h = len(df)//2; tot = df.b+df.r
        a, b2 = sh(df.b), sh(tot); oks.append(b2 > a)
        if nom == '2019–26': oks += [sh(tot[:h]) > sh(df.b[:h]), sh(tot[h:]) > sh(df.b[h:])]
        print(f'| {nom} | {a:.2f} | {b2:.2f} | {sh(df.b[:h]):.2f} → {sh(tot[:h]):.2f} | {sh(df.b[h:]):.2f} → {sh(tot[h:]):.2f} | {df.corr().iloc[0,1]:+.2f} |')
    print(f'→ {"✅ PASA" if all(oks) else "❌ NO PASA"}')
