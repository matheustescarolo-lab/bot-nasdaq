"""¿Cerrar más tarde que las 15:55 NY? (9-dic-2026). Reglas congeladas del bot (ORB BE150/sacudida 0.6%/sin Fed, ruido escalera/stop 1%,
capas y pesos reales). Variantes para lo que sigue abierto a las 15:55:
 A) cerrar a las 16:00 (campana)
 B) dejarlo de noche y cerrar en la apertura siguiente (9:30) · C) cerrar a las 10:00 del día siguiente
 D) solo de noche si va ganando · viernes/feriados siempre cierra 15:55 (FTMO: nada en fin de semana)
Swap estimado CFD: 6%/360 del nocional (2×precio por MNQ). Corre en la carpeta del mercado."""
import numpy as np, pandas as pd, reglas as R
arr, K, f, USD = R.arr, R.K, R.fechas, R.USD
C0 = R.CIERRE; MO, MR = (np.nan_to_num(x, nan=1.0) for x in R.pesos()); no = np.round(6*MO); nr = np.round(6*MR)
sh = lambda x: x.mean()/x.std(ddof=1)*np.sqrt(252)
fed = np.array([pd.Timestamp(arr[k].d) in R.FOMC for k in K])

def trades(k, cierre):
    R.CIERRE = cierre; g = arr[k]; hist = [np.abs(arr[j].c/arr[j].o[0]-1) for j in range(k-14, k)]
    o = [] if pd.Timestamp(g.d) in R.FOMC else R.orb_x(g)
    r = R.ruido_x(g, hist, arr[k-1].c[-1], True, 0.01); R.CIERRE = C0
    return o, r

def val(trs, g, k, modo, cost):
    tot = 0.0; noche = 0.0
    sig = k+1 < len(arr) and (pd.Timestamp(arr[k+1].d)-pd.Timestamp(g.d)).days == 1
    for s, e, x, a, b in trs:
        abierta = b == C0 and x == g.c[C0]
        if abierta and modo in ('ap', '10', 'gana') and sig and not (modo == 'gana' and s*(x-e) <= 0):
            n = arr[k+1]; x2 = n.o[0] if modo != '10' else n.c[5]
            swap = 0.06/360*2*g.c[C0]
            noche += s*(x2-x)*USD - swap; x = x2 - s*swap/USD
        tot += s*(x-e)*USD - cost
    return tot, noche

base = [trades(k, C0) for k in K]; c16 = [trades(k, C0+1) for k in K]
def serie(modo):
    O = []; Rr = []; N = []
    for n, k in enumerate(K):
        to, tr = c16[n] if modo == '16' else base[n]
        a, na = val(to, arr[k], k, modo, 3); b, nb = val(tr, arr[k], k, modo, 4)
        O.append(a); Rr.append(b); N.append((no[n]*na + nr[n]*nb)/6)
    O, Rr, N = map(np.array, (O, Rr, N))
    return (no*O + nr*Rr)/6, N
yrs = f.year.values; h1 = R.h1
print(f'{len(K)} días {f[0].date()}–{f[-1].date()} · $/día por MNQ base (bot completo) · Sharpe anual')
print('variante                        $/día  Sharpe  1ª mitad  2ª mitad  peor día  días<-$1k(×6)  noches  noche peor')
ref = None
for nom, m in (('actual 15:55', 'base'), ('16:00 campana', '16'), ('de noche → 9:30', 'ap'), ('de noche → 10:00', '10'), ('de noche solo si gana → 9:30', 'gana')):
    d, N = serie(m); ref = d if ref is None else ref
    dif = d-ref; t = dif.mean()/dif.std(ddof=1)*np.sqrt(len(dif)) if dif.std() > 0 else 0
    print(f'{nom:30s} {d.mean():6.1f}  {sh(d):5.2f}   {d[h1].mean():6.1f}   {d[~h1].mean():6.1f}  {6*d.min():8.0f}  {int((6*d < -1000).sum()):5d}        {int((N != 0).sum()):4d}  {6*N.min():8.0f}   t dif={t:+.2f}')
