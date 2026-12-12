"""Rescate (ver PREREGISTRO.md, commit d98c97c): 14 ideas «casi» re-probadas en índices mundiales 2011–26, en % del precio."""
import os, sys, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda12'))
from mundo import diario as diario_mundo, t_
COST, SW = 0.0002, 0.06/360
DIARIOS = {'spx': 'S&P 500', 'grx': 'DAX', 'frx': 'CAC 40', 'ukx': 'FTSE 100', 'aux': 'ASX 200', 'hkx': 'Hang Seng', 'jpx': 'Nikkei 225'}
SES = {'spx': ('America/New_York', '09:30', '16:00'), 'grx': ('Europe/Berlin', '09:00', '17:30'), 'frx': ('Europe/Paris', '09:00', '17:30'),
       'ukx': ('Europe/London', '08:00', '16:30'), 'jpx': ('Asia/Tokyo', '09:00', '15:00')}
arch = lambda k: glob.glob(f'/tmp/mundo/{k}*_m5.csv.gz')[0]

# ------------------------------------------------------------ diarias
def maquina(DF, entra, sale, maxd):
    c = DF.c.values; n = len(c); r = np.zeros(n); i = 0
    dcal = np.r_[1, np.diff(DF.index.values).astype('timedelta64[D]').astype(int)]
    while i < n-1:
        if not entra(i): i += 1; continue
        i0 = j = i
        while j < n-1:
            j += 1; r[j] += c[j]/c[j-1]-1 - SW*dcal[j]
            if sale(j, i0) or j-i0 >= maxd: break
        r[j] -= COST; i = j
    return pd.Series(r, index=DF.index)

def rsi(c, n):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return (100 - 100/(1 + up/dn)).values

def diarias(DF):
    c, h, l, o = DF.c.values, DF.h.values, DF.l.values, DF.o.values; C = DF.c; wd = DF.index.dayofweek
    s5, s20, s200 = C.rolling(5).mean().values, C.rolling(20).mean().values, C.rolling(200).mean().values
    mn7, mx7 = C.rolling(7).min().values, C.rolling(7).max().values
    trr = pd.concat([DF.h-DF.l, (DF.h-C.shift()).abs(), (DF.l-C.shift()).abs()], axis=1).max(axis=1); atr = trr.rolling(14).mean().values
    r14, r2 = rsi(C, 14), rsi(C, 2); nxt = lambda j, i0: True
    return {
        'R1 martes de rebote': maquina(DF, lambda i: i > 0 and wd[i] == 0 and c[i] < c[i-1], nxt, 1),
        'R2 cierre en el 10% bajo sobre MA200': maquina(DF, lambda i: h[i] > l[i] and (c[i]-l[i])/(h[i]-l[i]) < 0.1 and c[i] > s200[i], nxt, 1),
        'R3 doble 7': maquina(DF, lambda i: c[i] <= mn7[i] and c[i] > s200[i], lambda j, i0: c[j] >= mx7[j], 10),
        'R4 día >2 ATR bajista': maquina(DF, lambda i: i > 0 and h[i]-l[i] > 2*atr[i-1] and c[i] < o[i], nxt, 1),
        'R5 MA5 bajo MA20 en tendencia': maquina(DF, lambda i: i > 0 and s5[i] < s20[i] and s5[i-1] >= s20[i-1] and c[i] > s200[i], lambda j, i0: False, 5),
        'R6 RSI14 < 30': maquina(DF, lambda i: r14[i] < 30, lambda j, i0: r14[j] > 50, 15),
        'R7 RSI(2) de Connors': maquina(DF, lambda i: r2[i] < 10 and c[i] > s200[i], lambda j, i0: c[j] > s5[j], 10),
    }

# ------------------------------------------------------------ intradía
def sesiones(k):
    z, ap, ci = SES[k]; x = pd.read_csv(arch(k)); x['t'] = pd.to_datetime(x.iloc[:, 0]); x = x.set_index('t')
    x.index = x.index.tz_localize('America/New_York', ambiguous='NaT', nonexistent='NaT').tz_convert(z).tz_localize(None); x = x[x.index.notna()]
    hm = x.index.strftime('%H:%M'); x = x[(hm >= ap) & (hm < ci)]
    n = int((pd.Timestamp(f'2000-01-01 {ci}') - pd.Timestamp(f'2000-01-01 {ap}')).total_seconds()//300); D = {}
    for d, g in x.groupby(x.index.date):
        if len(g) == n and g.index[0].strftime('%H:%M') == ap:
            D[pd.Timestamp(d)] = dict(o=g.open.values, h=g.high.values, l=g.low.values, c=g.close.values)
    return D, n

def gest(g, t, s, e, stop, fin):
    for u in range(t+1, fin+1):
        if stop is not None and ((g['l'][u] <= stop) if s > 0 else (g['h'][u] >= stop)):
            x = min(stop, g['o'][u]) if s > 0 else max(stop, g['o'][u]); return s*(x/e-1) - COST
    return s*(g['c'][fin]/e-1) - COST

def intradia(D, n):
    f = sorted(D); out = {k: {} for k in ('R8', 'R9', 'R10', 'R11', 'R12', 'R13', 'orb')}; ins = {}
    a8, fin = n-38, n-2; i0 = int(round(0.385*n)); i1 = i0+11
    for q in range(2, len(f)):
        d, d1, d2 = f[q], f[q-1], f[q-2]; g, p, pp = D[d], D[d1], D[d2]; o, h, l, c = g['o'], g['h'], g['l'], g['c']
        for k in out: out[k][d] = 0.0
        ra = p['c'][fin]-p['c'][a8]
        if ra: out['R8'][d] = -np.sign(ra)*(c[fin]/c[a8]-1) - COST
        hi, lo = h[i0:i1+1].max(), l[i0:i1+1].min()
        for t in range(i1+1, fin+1):
            up, dn = h[t] >= hi, l[t] <= lo
            if up and dn: out['R9'][d] = -(hi-lo)/lo - COST; break
            if up or dn:
                s = 1 if up else -1; e = max(hi, o[t]) if up else min(lo, o[t]); out['R9'][d] = gest(g, t, s, e, lo if up else hi, fin); break
        for t in range(18, n-8):
            if h[t]-l[t] > 3*np.mean(h[t-12:t]-l[t-12:t]):
                s = np.sign(c[t]-o[t])
                if s: out['R10'][d] = gest(g, t, s, c[t], l[t] if s > 0 else h[t], min(t+6, fin))
                break
        r0 = c[0]/o[0]-1
        if abs(r0) > 0.001: s = np.sign(r0); out['R11'][d] = gest(g, 0, s, c[0], l[0] if s > 0 else h[0], 11)
        gap = o[0]/p['c'][-1]-1
        if abs(gap) > 0.005:
            s = np.sign(gap)
            if s*(c[5]-o[0]) > 0: out['R12'][d] = gest(g, 5, s, c[5], o[0], fin)
        rh, rl = h[:6].max(), l[:6].min()
        for t in range(6, fin+1):
            up, dn = h[t] > rh, l[t] < rl
            if up and dn: out['orb'][d] = -(rh-rl)/rl - COST; break
            if up or dn:
                s = 1 if up else -1; e = max(rh, o[t]) if up else min(rl, o[t]); out['orb'][d] = gest(g, t, s, e, rl if up else rh, fin); break
        ins[d] = p['h'].max() <= pp['h'].max() and p['l'].min() >= pp['l'].min()
    # R13 EMA 4/8/16 en velas de 60 min (continuas entre días, plano de noche)
    filas = []
    for d in f:
        g = D[d]
        for a in range(0, n, 12):
            b = min(a+12, n)
            filas.append((d, g['o'][a], g['c'][b-1]))
    H = pd.DataFrame(filas, columns=['d', 'o', 'c']); cc = H.c
    e4, e8, e16 = (cc.ewm(span=m, adjust=False).mean() for m in (4, 8, 16))
    sig = pd.Series(np.where((e4 > e8) & (e4 > e16), 1, np.where((e4 < e8) & (e4 < e16), -1, np.nan))).ffill().fillna(0)
    pos = sig.shift(1).fillna(0); prim = H.d != H.d.shift(1); pos[prim] = 0
    ult = H.d != H.d.shift(-1); ret = (H.o.shift(-1)/H.o - 1).fillna(0); ret[ult] = (H.c/H.o - 1)[ult]
    pnl = pos*ret - pos.diff().abs().fillna(pos.abs())*COST/2
    out['R13'] = pnl.groupby(H.d).sum().to_dict()
    return {k: pd.Series(v) for k, v in out.items()}, pd.Series(ins)

def resumen(nom, S, minpos):
    print(f'\n### {nom}\n| Mercado | pb/día 2011–18 (t) | pb/día 2019–26 (t) | Total (t) |\n|---|---|---|---|')
    for k in S:
        s = S[k].dropna(); a, b = s[s.index < '2019-01-01'], s[s.index >= '2019-01-01']
        print(f'| {k} | {a.mean()*1e4:+.2f} ({t_(a):+.2f}) | {b.mean()*1e4:+.2f} ({t_(b):+.2f}) | {s.mean()*1e4:+.2f} ({t_(s):+.2f}) |')
    p = S.mean(axis=1, skipna=True); a, b = p[p.index < '2019-01-01'], p[p.index >= '2019-01-01']
    pos = sum(S[k].dropna().mean() > 0 for k in S); ok = a.mean() > 0 and b.mean() > 0 and pos >= minpos and t_(p) >= 2
    print(f'| **Promedio** | {a.mean()*1e4:+.2f} ({t_(a):+.2f}) | {b.mean()*1e4:+.2f} ({t_(b):+.2f}) | {p.mean()*1e4:+.2f} ({t_(p):+.2f}) |')
    print(f'Mercados positivos: {pos}/{S.shape[1]} → {"✅ PASA" if ok else "❌ NO PASA"}'); return ok

if __name__ == '__main__':
    res = {}
    DD = {DIARIOS[k]: diario_mundo(arch(k)) for k in DIARIOS}
    R = {m: diarias(DD[m]) for m in DD}
    for nom in R['S&P 500']:
        res[nom] = resumen(nom, pd.DataFrame({m: R[m][nom] for m in R}), 5)
    I = {}; INS = {}
    for k in SES:
        D, n = sesiones(k); I[DIARIOS[k]], INS[DIARIOS[k]] = intradia(D, n); print(f'{DIARIOS[k]}: {len(D)} sesiones completas de {n} velas', flush=True)
    nombres = {'R8': 'R8 P8 reversión últimas 3 h', 'R9': 'R9 ruptura del mediodía', 'R10': 'R10 vela de expansión', 'R11': 'R11 empuje de la 1.ª vela',
               'R12': 'R12 hueco y sigue', 'R13': 'R13 EMAs 4/8/16 en 60 min'}
    for k, nom in nombres.items():
        res[nom] = resumen(nom, pd.DataFrame({m: I[m][k] for m in I}), 4)
    print('\n### R14 día interior: ORB 30 min en días tras un día interior vs el resto (pb por operación)\n| Mercado | Diferencia 2011–18 | Diferencia 2019–26 | Diferencia total (t) | Días interiores |\n|---|---|---|---|---|')
    dif = {'a': [], 'b': [], 't': []}; se2 = {'a': [], 'b': [], 't': []}; posm = 0
    for m in I:
        o = I[m]['orb']; ms = INS[m].reindex(o.index).fillna(False).astype(bool); o = o[o != 0]; ms = ms.reindex(o.index)
        def dd(x, mm):
            a, b = x[mm], x[~mm]; return a.mean()-b.mean(), a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)
        row = []
        for key, sel in (('a', o.index < '2019-01-01'), ('b', o.index >= '2019-01-01'), ('t', np.ones(len(o), bool))):
            x, v = dd(o[sel], ms[sel]); dif[key].append(x); se2[key].append(v); row.append((x, v))
        posm += row[2][0] > 0
        print(f'| {m} | {row[0][0]*1e4:+.2f} | {row[1][0]*1e4:+.2f} | {row[2][0]*1e4:+.2f} ({row[2][0]/np.sqrt(row[2][1]):+.2f}) | {int(ms.sum())} |')
    tt = sum(dif['t'])/np.sqrt(sum(se2['t'])); ok = np.mean(dif['a']) > 0 and np.mean(dif['b']) > 0 and posm >= 4 and tt >= 2
    print(f'| **Promedio** | {np.mean(dif["a"])*1e4:+.2f} | {np.mean(dif["b"])*1e4:+.2f} | {np.mean(dif["t"])*1e4:+.2f} ({tt:+.2f}) | |\nMercados positivos: {posm}/5 → {"✅ PASA" if ok else "❌ NO PASA"}')
    res['R14 día interior'] = ok
    print(f'\nPasan: {[k for k, v in res.items() if v]} de {len(res)}')
