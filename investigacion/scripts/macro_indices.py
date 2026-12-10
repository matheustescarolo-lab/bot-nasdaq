"""PRE-REGISTRO (10-dic-2026, escrito ANTES de bajar los datos). Índices públicos como contexto del bot.
 M1 Salto de riesgo geopolítico (GPR diario en el 10% más alto de los 252 días previos) → el bot al día siguiente.
 M2 Incertidumbre de política económica alta (promedio de 20 días del EPU en el 20% más alto de los 252 días previos).
 M3 Liquidez neta de la Fed (WALCL − TGA − RRP) subiendo vs bajando en las últimas 4 semanas.
 Medida: $/día del bot (ORB + ruido, reglas base, 1 MNQ) en días «evento» contra el resto.
 ACEPTA como capa de tamaño solo si |t| ≥ 2 en 2019–26, mismo signo en las dos mitades y en 2011–18.
 (El código del estudio se escribe cuando los datos estén en extra/macro/; las reglas de arriba no cambian.)"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noticias_10am import cargar, serie, dif, R

def señales(idx):
    g = pd.read_excel(os.path.join(R, 'extra', 'macro', 'gpr_diario.xls'))
    g = g[pd.to_numeric(g.DAY, errors='coerce').notna()]
    gs = pd.Series(g.GPRD.astype(float).values, index=pd.to_datetime(g.DAY.astype(int).astype(str))).sort_index()
    e = pd.read_csv(os.path.join(R, 'extra', 'macro', 'epu_diario.csv'))
    es = pd.Series(e.daily_policy_index.values, index=pd.to_datetime(dict(year=e.year, month=e.month, day=e.day))).sort_index()
    m1 = gs >= gs.rolling(252).quantile(0.9).shift(1)                       # salto de GPR ese día
    e20 = es.rolling(20).mean(); m2 = e20 >= e20.rolling(252).quantile(0.8).shift(1)
    out = {}
    for nom, s in (('M1', m1), ('M2', m2)):
        s = s.astype(float)
        # sin ver el futuro: para el día de trading d se usa el último valor publicado ANTES de d (≤ d−1)
        out[nom] = np.array([bool(s.asof(d - pd.Timedelta(days=1)) == 1.0) for d in idx])
    return out

if __name__ == '__main__':
    A = cargar(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); oA, rA = serie(A)
    B = cargar(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0); oB, rB = serie(B, False)
    print('| Hipótesis | Periodo | Días evento | $/día evento | $/día resto | t dif. | 1.ª mitad (dif.) | 2.ª mitad (dif.) |')
    print('|---|---|---|---|---|---|---|---|')
    for per, x in (('2019–26', oA+rA), ('2011–18', oB+rB)):
        S = señales(x.index)
        for nom, lab in (('M1', 'Día tras salto de riesgo geopolítico (GPR)'), ('M2', 'Incertidumbre de política alta (EPU 20 d)')):
            m = S[nom]; e, o, t, n = dif(x, m); h = len(x)//2
            e1, o1, _, _ = dif(x.iloc[:h], m[:h]); e2, o2, _, _ = dif(x.iloc[h:], m[h:])
            print(f'| {nom} {lab} | {per} | {n} | {e:+.1f} | {o:+.1f} | {t:+.2f} | {e1-o1:+.1f} | {e2-o2:+.1f} |')
