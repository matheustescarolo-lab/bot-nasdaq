"""Auditoría de reglas (chat V3, 23-nov): bot completo vs el bot sin UNA regla (o con la variante), 8 años Dukascopy.
$/día por MNQ base (base 6, redondeo como el bot), t de la diferencia diaria pareada, por mitades y 2025–2026,
y FTMO 2-Step 4 retos 12 m (freno actual + agotado 0.8%, = el bot) con bot como en pruebas y bot a la mitad."""
import os, re, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
os.environ['ARCH'] = 'nsx3_2011_2018.csv'
G = {}; exec(open('agresivo.py').read().split("D_orb=[]; D_ru=[]")[0], G)
arr, USD, CIERRE, gestiona = G['arr'], G['USD'], G['CIERRE'], G['gestiona']
cal = open('calendario.py').read(); FOMC = set(pd.to_datetime(re.search(r'FOMC="""(.*?)"""', cal, re.S).group(1).split()))
K = range(20, len(arr)); fechas = pd.DatetimeIndex([pd.Timestamp(arr[k].d) for k in K]).astype('datetime64[ns]')

def orb_x(g, be=True, sac=True):
    o, h, l, c = g.o, g.h, g.l, g.c; hi, lo = h[:6].max(), l[:6].min(); regla = dict(tipo='be', activa=150) if be else None
    for i in range(6, CIERRE+1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            s = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1
            return [(s, max(hi, o[i]) if s == 1 else min(lo, o[i]), lo if s == 1 else hi, i, i)]
        if up or dn:
            s = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): return [(s, e, st, i, i)]
            if sac and i > 0 and s*(c[i]/c[i-1]-1) < -0.006: return [(s, e, c[i], i, i)]
            maxp = max(0, (c[i]-e)*s*USD)
            for j in range(i+1, CIERRE+1):
                x, maxp = gestiona(s, e, j, g, st, None, regla, maxp)
                if x is not None: return [(s, e, x, i, j)]
                if sac and s*(c[j]/c[j-1]-1) < -0.006: return [(s, e, c[j], i, j)]
            return [(s, e, c[CIERRE], i, CIERRE)]
    return []

def ruido_x(g, hist, prev, esc=True, stop=None):
    o, h, l, c, v = g.o, g.h, g.l, g.c, g.v; op = o[0]
    sig = np.array([np.mean([m[i] if len(m) > i else m[-1] for m in hist]) for i in range(len(c))])
    ub = max(op, prev)*(1+sig); lb = min(op, prev)*(1-sig)
    vw = np.cumsum((h+l+c)/3*v)/np.maximum(np.cumsum(v), 1)
    pos = 0; e = 0; ie = 0; res = []; maxp = 0; regla = dict(tipo='escalera', activa=200) if esc else None
    for i in range(CIERRE):
        if pos and i > ie:
            st = e*(1-pos*stop) if stop else None
            x, maxp = gestiona(pos, e, i, g, st, None, regla, maxp)
            if x is not None: res.append((pos, e, x, ie, i)); pos = 0
        fin = (i+1)*5+570
        if fin < 600 or fin % 30: continue
        old = pos
        if pos == 1 and c[i] < max(ub[i], vw[i]): res.append((1, e, c[i], ie, i)); pos = 0
        elif pos == -1 and c[i] > min(lb[i], vw[i]): res.append((-1, e, c[i], ie, i)); pos = 0
        if pos == 0:
            s = 1 if c[i] > ub[i] else -1 if c[i] < lb[i] else 0
            if s and old == s: t = res.pop(); pos, e, ie = s, t[1], t[3]
            elif s: pos, e, ie, maxp = s, c[i], i, 0
    if pos: res.append((pos, e, c[CIERRE], ie, CIERRE))
    return res

def caminos(trs, g, cost):
    c = np.zeros(78); w = np.zeros(78)
    for t in range(78):
        vc = vw = 0.0
        for s, e, x, a, b in trs:
            if t > b: r = s*(x-e)*USD-cost; vc += r; vw += r
            elif t >= a: vc += s*(g.c[t]-e)*USD-cost; vw += s*((g.l[t] if s == 1 else g.h[t])-e)*USD-cost
        c[t] = vc; w[t] = vw
    return c, w

def construir(be=True, sac=True, fed=True, costo_orb=3, esc=True, stop_r=None, cost_r=4):
    Co, Wo, Cr, Wr = [], [], [], []
    for k in K:
        g = arr[k]; hist = [np.abs(arr[j].c/arr[j].o[0]-1) for j in range(k-14, k)]
        to = [] if (fed and pd.Timestamp(g.d) in FOMC) else orb_x(g, be, sac)
        a, b = caminos(to, g, costo_orb); Co.append(a); Wo.append(b)
        a, b = caminos(ruido_x(g, hist, arr[k-1].c[-1], esc, stop_r), g, cost_r); Cr.append(a); Wr.append(b)
    return tuple(np.array(x) for x in (Co, Wo, Cr, Wr))


ret1 = np.array([arr[k-1].c[-1]/arr[k-2].c[-1]-1 for k in K])
pay = np.array([(arr[k-1].c[-1]-arr[k-1].l.min())/max(arr[k-1].h.max()-arr[k-1].l.min(), 1e-9) for k in K])
precio = np.array([arr[k-1].c[-1] for k in K])
co = np.where(ret1 < -0.02, 0, 1.0); cr = np.where(ret1 < -0.01, 0, 1.0); py = np.where(pay > 0.8, 1.5, np.where(pay < 0.2, 0.5, 1))
MO = np.minimum(co, 2.0); MR = np.minimum(cr*py, 2.0)
if __name__ == '__main__':
    import pickle
    print('días', len(K), fechas[0].date(), fechas[-1].date(), 'FOMC en rango', sum(1 for f in fechas if f in FOMC), flush=True)
    CB = construir(); pickle.dump(CB, open('rg_2011.pkl', 'wb'))
    pickle.dump(dict(MO=MO, MR=MR, precio=precio, fechas=fechas), open('pesos_2011.pkl', 'wb'))
    print('ok', CB[0].shape, 'ORB $/día 1 MNQ', CB[0][:, -1].mean(), 'ruido', CB[2][:, -1].mean())
