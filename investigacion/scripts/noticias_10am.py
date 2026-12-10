"""Información que mueve el mercado y no habíamos probado (10-dic-2026). PRE-REGISTRO (congelado antes de correr):
 N1 Datos a las 10:00 NY (ISM manufacturero = 1.er día hábil; ISM servicios = 3.er día hábil; en enero 2.º y 4.º;
    Conference Board = último martes del mes). El rango del ORB cierra justo a las 10:00 → hipótesis: el ORB rinde PEOR
    esos días (latigazo del dato). Regla candidata: no ORB esos días.
 N2 Mismos días, zona de ruido (sin dirección esperada).
 N3 Periodo de silencio de la Fed (blackout: del 2.º sábado antes de la reunión al jueves después de la decisión),
    sin contar el día de la decisión. Hipótesis: menos titulares de la Fed → cambia el rendimiento del bot (sin dirección).
 Base: reglas del bot (BE, sacudida, sin ORB en Fed, escalera, stop 1%, filtro de caída), sin las demás capas, 1 MNQ,
 costo $3 ORB / $4 ruido. 2011–18 = HistData ×3 (no tiene fechas FOMC: N3 solo 2019–26).
 ACEPTA si: |t| de la diferencia ≥ 2 en 2019–26, mismo signo en las dos mitades y en 2011–18
           (N3 sin 2011–18: |t| ≥ 2.5 y mismo signo en las dos mitades)."""
import os, sys, numpy as np, pandas as pd
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def cargar(arch, esc):
    os.chdir(os.path.join(R, 'investigacion', 'scripts')); sys.path.insert(0, os.getcwd())
    if esc != 1:
        d = pd.read_csv(arch)
        for c in ('open', 'high', 'low', 'close'): d[c] *= esc
        arch = '/tmp/_precio_x3.csv'; d.to_csv(arch, index=False)
    os.environ['ARCH'] = arch
    src = open('reglas.py').read().split("W = pd.read_pickle")[0].replace("os.environ['ARCH'] = 'historia_nas_dukascopy.csv'", "")
    G = {}; exec(src, G); return G

def dias_10am(fechas):
    f = pd.DatetimeIndex(fechas); s = set()
    for (y, m), g in pd.Series(f, index=f).groupby([f.year, f.month]):
        d = sorted(g.values); a, b = (1, 3) if m == 1 else (0, 2)
        if len(d) > b: s.add(pd.Timestamp(d[a])); s.add(pd.Timestamp(d[b]))
        mar = [x for x in d if pd.Timestamp(x).weekday() == 1]
        ult = pd.Timestamp(y, m, 1) + pd.offsets.MonthEnd(0)
        lt = ult - pd.Timedelta(days=(ult.weekday()-1) % 7)
        if pd.Timestamp(lt) in set(pd.DatetimeIndex(mar)): s.add(pd.Timestamp(lt))
    return s

def blackout(fomc):
    s = set()
    for d in fomc:
        ini = d - pd.Timedelta(days=1)                                  # martes, inicio de la reunión
        sab = ini - pd.Timedelta(days=(ini.weekday()-5) % 7 + 7)        # 2.º sábado antes
        for x in pd.date_range(sab, d + pd.Timedelta(days=1)):
            if x != d: s.add(x)
    return s

def serie(G, con_fomc=True):
    arr, K, FOMC, USD = G['arr'], G['K'], G['FOMC'], G['USD']; O = {}; Rr = {}
    for k in K:
        g = arr[k]; d = pd.Timestamp(g.d); r1 = arr[k-1].c[-1]/arr[k-2].c[-1]-1
        o = 0.0; r = 0.0
        if not ((con_fomc and d in FOMC) or r1 < -0.02):
            o = sum(s*(x-e)*USD-3 for s, e, x, i, j in G['orb_x'](g))
        if not r1 < -0.01:
            hist = [np.abs(arr[j].c/arr[j].o[0]-1) for j in range(k-14, k)]
            r = sum(s*(x-e)*USD-4 for s, e, x, i, j in G['ruido_x'](g, hist, arr[k-1].c[-1], True, 0.01))
        O[d] = o; Rr[d] = r
    return pd.Series(O), pd.Series(Rr)

def dif(x, mask):
    a, b = x[mask], x[~mask]
    se = np.sqrt(a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b)); return a.mean(), b.mean(), (a.mean()-b.mean())/se, len(a)

if __name__ == '__main__':
    A = cargar(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); oA, rA = serie(A)
    fomc = set(pd.Timestamp(x) for x in A['FOMC']); bl = blackout(fomc)
    B = cargar(os.path.join(R, 'extra', 'nsx_m5_2011_2018.csv'), 3.0); oB, rB = serie(B, False)
    print('| Hipótesis | Periodo | Días evento | $/día evento | $/día resto | t dif. | 1.ª mitad (dif.) | 2.ª mitad (dif.) |')
    print('|---|---|---|---|---|---|---|---|')
    for nom, xA, xB, ev in (('N1 ORB en días de dato 10:00', oA, oB, 'diez'), ('N2 Ruido en días de dato 10:00', rA, rB, 'diez'),
                            ('N3 Bot completo en silencio Fed', oA+rA, None, 'bl')):
        for per, x in (('2019–26', xA), ('2011–18', xB)):
            if x is None: continue
            s = dias_10am(x.index) if ev == 'diez' else bl
            m = x.index.isin(list(s)); e, o, t, n = dif(x, m); h = len(x)//2
            e1, o1, _, _ = dif(x.iloc[:h], m[:h]); e2, o2, _, _ = dif(x.iloc[h:], m[h:])
            print(f'| {nom} | {per} | {n} | {e:+.1f} | {o:+.1f} | {t:+.2f} | {e1-o1:+.1f} | {e2-o2:+.1f} |')
