"""Prueba pre-registrada (PREREGISTRO.md). Correr en la carpeta del estudio: python3 prueba.py RAIZ_DEL_REPO [reportes_sec.csv | --ensayo]
--ensayo usa un calendario AL AZAR para 2011–18: solo comprueba que el código corre; sus cifras no significan nada."""
import sys, os, re, math, pickle, numpy as np, pandas as pd
RAIZ, ARCH = sys.argv[1], sys.argv[2]; sys.path.insert(0, RAIZ); sys.path.insert(0, os.getcwd())
import contexto as CX, reglas as RG
BOT = ['NVDA', 'MSFT', 'AAPL', 'AMZN', 'GOOGL', 'META', 'AVGO', 'TSLA', 'NFLX', 'COST', 'AMD', 'PLTR', 'ASML', 'ADBE']
EPOCA = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'INTC', 'CSCO', 'QCOM', 'ORCL']
FED11 = pd.to_datetime("""2011-01-26 2011-03-15 2011-04-27 2011-06-22 2011-08-09 2011-09-21 2011-11-02 2011-12-13 2012-01-25 2012-03-13 2012-04-25 2012-06-20 2012-08-01 2012-09-13 2012-10-24 2012-12-12
2013-01-30 2013-03-20 2013-05-01 2013-06-19 2013-07-31 2013-09-18 2013-10-30 2013-12-18 2014-01-29 2014-03-19 2014-04-30 2014-06-18 2014-07-30 2014-09-17 2014-10-29 2014-12-17
2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16 2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13 2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19""".split())
t_ = lambda x: x.mean()/x.std(ddof=1)*math.sqrt(len(x)) if len(x) > 2 and x.std() > 0 else 0.0

def calendario_sec(arch, lista, sesiones):
    """Días de gigantes con las mismas reglas que contexto.py + factor_evento."""
    R = pd.read_csv(arch, dtype=str).fillna(''); S = set(sesiones); orden = sorted(S); sig = dict(zip(orden, orden[1:])); D = set(); n = 0
    for s, a, p, z in zip(R.simbolo, R.forma, R.puntos, R.aceptado_utc):
        if s not in lista: continue
        t = pd.Timestamp(z).tz_convert('America/New_York').to_pydatetime()
        if not CX.es_reporte_sec(s, a, p, t): continue
        d, hm = pd.Timestamp(t.date()), t.hour*60 + t.minute; n += 1
        if hm < 570 and d in S: D.add(d)
        elif hm >= 960 and d in sig: D.add(sig[d])
    return D, n

def pesos(vol, co, cr, g, k): e = np.where(g, k, 1.0); return np.minimum(vol*co*e, 2), np.minimum(vol*cr*e, 2)
def diario(C, w, fr):
    no, nr = np.round(6*w[0]), np.round(6*w[1]); po, pr = C[0][:, -1], C[2][:, -1]
    return (no*(po - fr/2*(po != 0)) + nr*(pr - fr/2*(pr != 0)))/6

# 2011–18
B = {}; src = open('reglas_2011.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]; exec(compile(src, 'reglas_2011.py', 'exec'), B)
f11 = B['fechas']; C11 = tuple(x.copy() for x in pickle.load(open('rg_2011.pkl', 'rb'))); fed = f11.isin(FED11); C11[0][fed] = 0; C11[1][fed] = 0
arr, K = B['arr'], list(B['K'])
v = pd.Series([np.mean([arr[j].h.max()-arr[j].l.min() for j in range(k-14, k)])/arr[k-1].c[-1] for k in K]); med = v.rolling(250, min_periods=60).median().fillna(v.expanding().median())
P11 = (np.clip(med/v, .5, 1.5).values, np.where(B['ret1'] < -.02, 0, 1.), np.where(B['ret1'] < -.01, 0, 1.))
# 2019–26
f19 = RG.fechas; C19 = pickle.load(open('rg_base.pkl', 'rb')); P19 = (RG.W.vol.values, np.where(RG.ret1 < -.02, 0, 1.), np.where(RG.ret1 < -.01, 0, 1.)); g19 = RG.W.gig.fillna(False).values.astype(bool)
print(f'2011–18: {len(f11)} días, {fed.sum()} de la Fed · 2019–26: {len(f19)} días, {g19.sum()} de gigantes')
h = f19 < f19[len(f19)//2]; q = f19 >= '2025'
# días de 2011–18 con volatilidad como la de 2025–26 (rango medio de 14 sesiones / cierre anterior, p10–p90)
ar9, K9 = RG.arr, list(RG.K); v19 = np.array([np.mean([ar9[j].h.max()-ar9[j].l.min() for j in range(k-14, k)])/ar9[k-1].c[-1] for k in K9])
lo, hi = np.quantile(v19[q], [.1, .9]); PAR = ((v >= lo) & (v <= hi)).values; print(f'2011–18 con volatilidad como hoy ({lo:.2%}–{hi:.2%}): {PAR.sum()} días')
def aporte(C, P, g, k=1.5, fr=14): return diario(C, pesos(*P, g, k), fr) - diario(C, pesos(*P, g, 1.0), fr)
x19 = aporte(C19, P19, g19); print('control 2019–26 (debe dar +3.40, t 2.3):', f'{x19.mean():+.2f} (t {t_(x19):+.1f})')
if ARCH == '--ensayo':
    print('*** ENSAYO: calendario al azar, cifras sin significado ***'); rng = np.random.default_rng(99); cal = {n: (rng.random(len(f11)) < .13, -1) for n in ('bot', 'época')}
else:
    cal = {}
    for n, l in (('bot', BOT), ('época', EPOCA)): D, c = calendario_sec(ARCH, l, list(f11)); cal[n] = (f11.isin(D), c)
sig = {}
for n, (g, c) in cal.items():
    print(f'\n== Lista {n}: {c} reportes usados, {g.sum()} días de gigantes en 2011–18')
    for k in (1.5, 1.25):
        for fr in ((14, 7, 0) if k == 1.5 else (14,)):
            x = aporte(C11, P11, g, k, fr); y = x[PAR]; print(f'  ×{k} fricción {fr:2}: días parecidos {y.mean():+.2f} (t {t_(y):+.2f}) · todo 2011–18 {x.mean():+.2f} (t {t_(x):+.2f})')
            if k == 1.5 and fr == 14: sig[n] = y
    s = C11[0][:, -1] + C11[2][:, -1]; a, b = s[g & PAR], s[~g & PAR]
    print(f'  sin capas: gigantes {a.mean():+.1f} $/día, resto {b.mean():+.1f}, diferencia t {(a.mean()-b.mean())/math.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)):+.2f}')
def percentil(C, P, g, r, m=None, n=2000):                    # el azar se reparte solo dentro de los días que se miden
    m = np.ones(len(g), bool) if m is None else m; rng = np.random.default_rng(5); pl = []
    for _ in range(n): z = np.zeros(len(g), bool); z[m] = rng.permutation(g[m]); pl.append(aporte(C, P, z)[m].mean())
    return np.mean(np.array(pl) < r), np.array(pl)
x = sig['bot']; p11, pl11 = percentil(C11, P11, cal['bot'][0], x.mean(), PAR)
def veredicto(m, t, p): return 'CONTRADICE' if t <= -1 and p <= .10 else 'CONFIRMA' if m > 0 and p >= .80 else 'NO DECIDE'
ver = veredicto(x.mean(), t_(x), p11)
if np.sign(sig['época'].mean()) != np.sign(x.mean()):
    print('\nOJO: las dos listas dan signos opuestos'); ver = 'NO DECIDE' if ver == 'CONFIRMA' else ver
print(f'\nCRITERIO, días parecidos de 2011–18: {x.mean():+.2f} (t {t_(x):+.2f}), percentil {p11:.0%} (azar {pl11.mean():+.2f}) → {ver}')
for k in (1.5, 1.25): y = aporte(C19, P19, g19, k); print(f'×{k} 2019–26 {y.mean():+.2f} (t {t_(y):+.1f}) · 2025–26 {y[q].mean():+.2f} (t {t_(y[q]):+.1f})')
for nom, C, P, g in (('todo 2011–18', C11, P11, cal['bot'][0]), ('2019–26', C19, P19, g19)):
    pc, pl = percentil(C, P, g, aporte(C, P, g).mean()); print(f'placebo {nom}: la capa supera al {pc:.0%} de los calendarios al azar (promedio al azar {pl.mean():+.2f})')
if ARCH == '--ensayo':                                       # calibración: qué diría el criterio si la capa fuera puro azar, o si esos días ganaran más
    rng = np.random.default_rng(11); X = []
    for _ in range(3000): y = aporte(C11, P11, rng.random(len(f11)) < .13)[PAR]; X.append((y.mean(), t_(y)))
    X = np.array(X); print('CALIBRACIÓN con azar:', pd.Series([veredicto(m, t, np.mean(X[:, 0] < m)) for m, t in X]).value_counts(normalize=True).round(2).to_dict())
    for ef in (15, 30, -15, -30):
        W = []
        for _ in range(400):
            gg = rng.random(len(f11)) < .13; C = list(C11); C[0] = C11[0].copy(); C[2] = C11[2].copy(); C[0][gg] += ef*(C11[0][gg] != 0); C[2][gg] += ef*(C11[2][gg] != 0)
            y = aporte(C, P11, gg)[PAR]; W.append(veredicto(y.mean(), t_(y), np.mean(X[:, 0] < y.mean())))
        print(f'  si esos días ganan ${ef:+} por operación:', pd.Series(W).value_counts(normalize=True).round(2).to_dict())
# reto FTMO desde el saldo del 22-dic
def camino(k):
    w = pesos(*P19, g19, k); no, nr = np.round(6*w[0]), np.round(6*w[1]); r = diario(C19, w, 14)*6; return r, np.minimum((no[:, None]*C19[1] + nr[:, None]*C19[3]).min(1), r)
def fase1(r, w, idx, b=3314.52):
    for i in idx:
        sala = min(5000, 10000+b); fr = sala-400; b += r[i] if w[i] > -fr else -min(fr+60, sala)
        if b <= -8000: return 0
        if b >= 10000: return 1
    return 2
for nom, m in (('2019–26', f19 >= '2019'), ('2025–26', q)):
    n = m.sum(); o = []
    for k in (1.5, 1.25, 1.0):
        r, w = (z[m] for z in camino(k)); rng = np.random.default_rng(7); u = np.array([fase1(r, w, np.concatenate([(s+np.arange(25)) % n for s in rng.integers(n, size=6)])[:126]) for _ in range(6000)]); o.append(f'×{k}: {np.mean(u == 1):.1%} / {np.mean(u == 0):.1%}')
    print(f'fase 1, 6 meses, días {nom} (pasa / se quema): ' + ' · '.join(o))
