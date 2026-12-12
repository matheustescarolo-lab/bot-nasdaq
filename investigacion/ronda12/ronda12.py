"""Ronda 12: 50 ideas de un jalón (ver PREREGISTRO.md, commit 58e2b5e)."""
import os, sys, glob, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQ, '..', 'ronda4')); sys.path.insert(0, os.path.join(AQ, '..', 'ronda9'))
from comun import R, USD, COSTO, dias, ts
from ronda9 import gestionar
here = os.getcwd(); sys.path.insert(0, os.path.join(R, 'investigacion', 'scripts'))
from noticias_10am import cargar, serie
os.chdir(here)
SWAP = 0.06/360; F76 = 76; BIG = 1e18
X = os.path.join(R, 'extra')

def tr(g, t, s, e, stop, obj, fin, k):
    if stop is None: stop = -BIG if s > 0 else BIG
    if obj is None: obj = BIG if s > 0 else -BIG
    x = gestionar(g, t, s, e, stop, obj, fin); return s*(x-e)*USD - k*COSTO

def sgn(x): return 1 if x > 0 else (-1 if x < 0 else 0)

# ------------------------------------------------------------------ D: swing diario
def diario(D):
    f = sorted(D)
    return pd.DataFrame({'o': [D[d]['o'][0] for d in f], 'h': [D[d]['h'].max() for d in f], 'l': [D[d]['l'].min() for d in f],
                         'c': [D[d]['c'][-1] for d in f]}, index=pd.DatetimeIndex(f))

def maquina(DF, entra, sale, maxd, k):
    c = DF.c.values; n = len(c); pnl = np.zeros(n); i = 0
    dcal = np.r_[1, np.diff(DF.index.values).astype('timedelta64[D]').astype(int)]   # AUDIT_001 A4: swap por noche calendario
    while i < n-1:
        s = entra(i)
        if not s: i += 1; continue
        i0 = i; j = i
        while j < n-1:
            j += 1; pnl[j] += s*(c[j]-c[j-1])*USD - SWAP*c[j-1]*USD*dcal[j]
            if sale(j, i0, s) or j-i0 >= maxd: break
        pnl[j] -= k*COSTO; i = j
    return pd.Series(pnl, index=DF.index)

def indic(DF):
    c, h, l = DF.c, DF.h, DF.l
    I = pd.DataFrame(index=DF.index)
    I['sma5'], I['sma20'], I['sma200'] = c.rolling(5).mean(), c.rolling(20).mean(), c.rolling(200).mean()
    sd = c.rolling(20).std(); I['bbl'] = I.sma20 - 2*sd
    trr = pd.concat([h-l, (h-c.shift()).abs(), (l-c.shift()).abs()], axis=1).max(axis=1); I['atr'] = trr.rolling(14).mean()
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    I['rsi'] = 100 - 100/(1 + up/dn)
    I['max20'] = c.shift(1).rolling(20).max(); I['min20'] = c.shift(1).rolling(20).min(); I['min10'] = c.shift(1).rolling(10).min(); I['max10'] = c.shift(1).rolling(10).max()
    I['min7'] = c.rolling(7).min(); I['max7'] = c.rolling(7).max()
    I['ibs'] = (c-l)/(h-l).replace(0, np.nan)
    return I

def ideas_D(DF, k):
    I = indic(DF); c = DF.c.values; o = DF.o.values; h = DF.h.values; l = DF.l.values; wd = DF.index.dayofweek; v = lambda col: I[col].values
    ibs, s200, s5, s20 = v('ibs'), v('sma200'), v('sma5'), v('sma20')
    nxt = lambda j, i0, s: True
    out = {}
    out['D1 IBS<0.2 compra'] = maquina(DF, lambda i: 1 if ibs[i] < 0.2 else 0, nxt, 1, k)
    out['D2 IBS>0.8 venta'] = maquina(DF, lambda i: -1 if ibs[i] > 0.8 else 0, nxt, 1, k)
    out['D3 martes de rebote'] = maquina(DF, lambda i: 1 if i > 0 and wd[i] == 0 and c[i] < c[i-1] else 0, nxt, 1, k)
    out['D4 3 bajistas → compra'] = maquina(DF, lambda i: 1 if i > 2 and c[i] < c[i-1] < c[i-2] < c[i-3] else 0, lambda j, i0, s: c[j] > c[j-1], 5, k)
    out['D5 cierre en el 10% bajo, sobre MA200'] = maquina(DF, lambda i: 1 if h[i] > l[i] and (c[i]-l[i])/(h[i]-l[i]) < 0.1 and c[i] > s200[i] else 0, nxt, 1, k)
    out['D6 doble 7'] = maquina(DF, lambda i: 1 if c[i] <= v('min7')[i] and c[i] > s200[i] else 0, lambda j, i0, s: c[j] >= v('max7')[j], 10, k)
    viernes = {}
    def d7(i):
        if wd[i] != 4: return 0
        prev = [j for j in range(i-1, max(i-8, -1), -1) if wd[j] == 4]
        return 1 if prev and c[i] < c[prev[0]] else 0
    out['D7 semana bajista → lunes'] = maquina(DF, d7, nxt, 1, k)
    mx20, mn20, mn10, mx10 = v('max20'), v('min20'), v('min10'), v('max10')
    out['D8 Donchian 20/10'] = maquina(DF, lambda i: 1 if c[i] > mx20[i] else (-1 if c[i] < mn20[i] else 0),
                                       lambda j, i0, s: (c[j] < mn10[j]) if s > 0 else (c[j] > mx10[j]), 10**6, k)
    bbl = v('bbl')
    out['D9 Bollinger inferior'] = maquina(DF, lambda i: 1 if c[i] < bbl[i] else 0, lambda j, i0, s: c[j] > s20[j], 10, k)
    atr = v('atr')
    out['D10 día de rango >2 ATR bajista'] = maquina(DF, lambda i: 1 if i > 0 and h[i]-l[i] > 2*atr[i-1] and c[i] < o[i] else 0, nxt, 1, k)
    out['D11 reversión clave'] = maquina(DF, lambda i: 1 if i > 0 and l[i] < l[i-1] and c[i] > h[i-1] else 0, nxt, 1, k)
    out['D12 5 alcistas → venta'] = maquina(DF, lambda i: -1 if i > 4 and all(c[i-u] > c[i-u-1] for u in range(5)) else 0, nxt, 1, k)
    out['D13 MA5 cruza bajo MA20 en tendencia'] = maquina(DF, lambda i: 1 if i > 0 and s5[i] < s20[i] and s5[i-1] >= s20[i-1] and c[i] > s200[i] else 0, lambda j, i0, s: False, 5, k)
    rsi = v('rsi')
    out['D14 RSI<30'] = maquina(DF, lambda i: 1 if rsi[i] < 30 else 0, lambda j, i0, s: rsi[j] > 50, 15, k)
    p15 = np.zeros(len(c))
    for i in range(len(c)-1):
        if h[i] > l[i] and (c[i]-l[i])/(h[i]-l[i]) > 0.9: p15[i+1] = (o[i+1]-c[i])*USD - k*COSTO - SWAP*c[i]*USD*(DF.index[i+1]-DF.index[i]).days
    out['D15 noche tras cierre fuerte'] = pd.Series(p15, index=DF.index)
    return out

# ------------------------------------------------------------------ I: intradía NQ
def ideas_I(N, fomc, k, S=None, G=None, W=None):
    f = sorted(N); out = {f'I{i}': {} for i in range(1, 21)}
    for q in range(2, len(f)):
        d, d1, d2 = f[q], f[q-1], f[q-2]; g = N[d]; o, h, l, c = g['o'], g['h'], g['l'], g['c']
        for key in out: out[key][d] = 0.0
        if d in fomc: continue
        cp, cp2 = N[d1]['c'][-1], N[d2]['c'][-1]
        r0 = c[0]/o[0]-1
        if abs(r0) > 0.001:
            s = sgn(r0); out['I1'][d] = tr(g, 0, s, c[0], l[0] if s > 0 else h[0], None, 11, k)
        s = sgn(c[2]-o[0])
        if s: out['I2'][d] = tr(g, 2, s, c[2], l[:3].min() if s > 0 else h[:3].max(), None, 29, k)
        hi6, lo6 = h[:6].max(), l[:6].min(); bu = bd = False
        for t in range(6, 18):
            bu |= h[t] > hi6; bd |= l[t] < lo6
            if bu and c[t] < hi6: out['I3'][d] = tr(g, t, -1, c[t], h[:t+1].max(), lo6, F76, k); break
            if bd and c[t] > lo6: out['I3'][d] = tr(g, t, 1, c[t], l[:t+1].min(), hi6, F76, k); break
        tp = (h+l+c)/3; tw = np.cumsum(tp)/np.arange(1, 79)
        for t in range(18, 66):
            dev = c[t]/tw[t]-1
            if abs(dev) > 0.006:
                s = -sgn(dev); e = c[t]; out['I4'][d] = tr(g, t, s, e, e*(1-s*0.006), tw[t], F76, k); break
        for t in range(10, 71):
            up = all(c[u] > o[u] for u in range(t-4, t+1)); dn = all(c[u] < o[u] for u in range(t-4, t+1))
            if up or dn:
                s = -1 if up else 1; e = c[t]; out['I5'][d] = tr(g, t, s, e, e*(1-s*0.003), None, min(t+6, F76), k); break
        for t in range(18, 71):
            if h[t]-l[t] > 3*np.mean(h[t-12:t]-l[t-12:t]):
                s = sgn(c[t]-o[t])
                if s: out['I6'][d] = tr(g, t, s, c[t], l[t] if s > 0 else h[t], None, min(t+6, F76), k)
                break
        s = sgn(c[65]-c[53])
        if s: out['I7'][d] = tr(g, 65, s, c[65], None, None, F76, k)
        m = c[29]/o[0]-1
        if abs(m) > 0.005:
            s = -sgn(m); e = c[29]; out['I8'][d] = tr(g, 29, s, e, e*(1-s*0.005), None, 53, k)
        for t in range(54, 75):
            if c[t] > h[:t].max(): out['I9'][d] = tr(g, t, 1, c[t], l[t-5:t+1].min(), None, F76, k); break
            if c[t] < l[:t].min(): out['I9'][d] = tr(g, t, -1, c[t], h[t-5:t+1].max(), None, F76, k); break
        ih, il = h[:12].max(), l[:12].min()
        if not (h[12:18].max() > ih or l[12:18].min() < il):
            for t in range(18, 66):
                if c[t] > ih: out['I10'][d] = tr(g, t, 1, c[t], (ih+il)/2, None, F76, k); break
                if c[t] < il: out['I10'][d] = tr(g, t, -1, c[t], (ih+il)/2, None, F76, k); break
        ah, al = h[42:54].max(), l[42:54].min()
        for t in range(54, 72):
            if c[t] > ah: out['I11'][d] = tr(g, t, 1, c[t], al, None, F76, k); break
            if c[t] < al: out['I11'][d] = tr(g, t, -1, c[t], ah, None, F76, k); break
        for t in range(7, 18):                                       # AUDIT_001 A3: la recuperación es en la vela siguiente al nuevo extremo
            if l[t-1] < l[:t-1].min() and c[t] > h[t-1]: out['I12'][d] = tr(g, t, 1, c[t], l[:t+1].min(), None, F76, k); break
            if h[t-1] > h[:t-1].max() and c[t] < l[t-1]: out['I12'][d] = tr(g, t, -1, c[t], h[:t+1].max(), None, F76, k); break
        gap = o[0]/cp-1
        if abs(gap) > 0.005:
            s = sgn(gap)
            if s*(c[5]-o[0]) > 0: out['I13'][d] = tr(g, 5, s, c[5], o[0], None, F76, k)
        if abs(gap) > 0.01:
            s = -sgn(gap); e = c[0]; out['I14'][d] = tr(g, 0, s, e, e*(1-s*0.005), cp, 29, k)
        r1 = cp/cp2-1
        if abs(r1) > 0.01:
            s = sgn(r1); e = c[0]; out['I15'][d] = tr(g, 0, s, e, e*(1-s*0.01), None, F76, k)
        m = c[11]/o[0]-1
        if abs(m) > 0.01:
            s = -sgn(m); out['I16'][d] = tr(g, 11, s, c[11], h[:12].max() if s < 0 else l[:12].min(), None, F76, k)
        hh, ll = h[:66].max(), l[:66].min(); c65 = c[65]
        a, b = c65 >= hh*(1-0.001), c65 <= ll*(1+0.001)
        if a != b: out['I17'][d] = tr(g, 65, 1 if a else -1, c65, None, None, F76, k)
        if S is not None and d in S:
            dd = (c[11]/o[0]-1) - (S[d]['c'][11]/S[d]['o'][0]-1)
            if abs(dd) > 0.002: out['I18'][d] = tr(g, 11, sgn(dd), c[11], None, None, F76, k)
        if G is not None and d in G:
            rg = G[d]['c'][11]/G[d]['o'][0]-1
            if abs(rg) > 0.005: out['I19'][d] = tr(g, 11, -sgn(rg), c[11], None, None, F76, k)
        if W is not None and d in W:
            rn, rd = sgn(c[29]-o[0]), sgn(W[d]['c'][29]-W[d]['o'][0])
            if rn and rd and rn != rd: out['I20'][d] = tr(g, 29, -rn, c[29], None, None, F76, k)
    nombres = {'I1': 'I1 empuje de la 1.ª vela', 'I2': 'I2 dirección de 15 min → 12:00', 'I3': 'I3 ORB30 fallido', 'I4': 'I4 reversión al TWAP',
               'I5': 'I5 5 velas seguidas → contra', 'I6': 'I6 vela de expansión', 'I7': 'I7 hora fuerte 15:00', 'I8': 'I8 desvanecer la mañana',
               'I9': 'I9 ruptura después de las 14:00', 'I10': 'I10 rango de la 1.ª hora tardío', 'I11': 'I11 rango 13–14 h', 'I12': 'I12 falla de mínimo/máximo',
               'I13': 'I13 hueco y sigue', 'I14': 'I14 hueco grande → cerrar', 'I15': 'I15 ayer ±1% → sigue', 'I16': 'I16 1.ª hora >1% → contra',
               'I17': 'I17 cierre en el extremo', 'I18': 'I18 NQ vs S&P 1.ª hora', 'I19': 'I19 oro 1.ª hora → contra NQ', 'I20': 'I20 NQ vs Dow a las 12:00'}
    return {nombres[k_]: pd.Series(v) for k_, v in out.items() if (k_ not in ('I18',) or S is not None) and (k_ != 'I19' or G is not None) and (k_ != 'I20' or W is not None)}

# ------------------------------------------------------------------ X: otros mercados
def d1(arch):
    d = pd.read_csv(arch); t = pd.to_datetime(d.timestamp, unit='ms').dt.normalize(); s = pd.Series(d.close.values, index=t)
    return s[s.index.dayofweek < 5]

def intradia_sig(N, fomc, señal, k):
    """señal: dict fecha_operación → lado. NQ apertura → 15:55."""
    out = {}
    for d in sorted(N):
        out[d] = 0.0; s = señal.get(d, 0)
        if s and d not in fomc: g = N[d]; out[d] = tr(g, 0, s, g['o'][0], None, None, F76, k)  # entra a la apertura (vela 0)
    return pd.Series(out)

def siguiente(fechas_nq, cond):
    """cond: dict fecha → lado (fecha de la señal). Devuelve fecha del siguiente día de NQ → lado."""
    f = sorted(fechas_nq); out = {}
    for a, b in zip(f[:-1], f[1:]):
        if a in cond and cond[a]: out[b] = cond[a]
    return out

def ideas_X(N, DF, fomc, k, VIX, BON, DOL, G, S, ACC):
    out = {}; fN = sorted(N)
    vr = VIX.pct_change()
    e1 = {d: 1 for d, r in vr.items() if r > 0.15}; e2 = {d: 1 for d, v in VIX.items() if v > 30}
    for nom, e in (('X1 VIX +15% → largo 5 días', e1), ('X2 VIX >30 → largo 5 días', e2)):
        idx = DF.index; s = maquina(DF, lambda i: e.get(idx[i], 0), lambda j, i0, s_: False, 5, k)
        out[nom] = s[s.index >= VIX.index.min()]
    br = BON.pct_change(); dr = DOL.pct_change()
    out['X3 bono +1% → largo NQ'] = intradia_sig(N, fomc, siguiente(fN, {d: 1 for d, r in br.items() if r > 0.01}), k)
    out['X4 dólar ±0.7% → contra NQ'] = intradia_sig(N, fomc, siguiente(fN, {d: (-1 if r > 0 else 1) for d, r in dr.items() if abs(r) > 0.007}), k)
    gd = {d: G[d]['c'][-1]/G[d]['o'][0]-1 for d in G}
    out['X5 oro +1.5% → corto NQ'] = intradia_sig(N, fomc, siguiente(fN, {d: -1 for d, r in gd.items() if r > 0.015}), k)
    sc = pd.Series({d: S[d]['c'][-1] for d in sorted(S)}); m52 = sc.rolling(252).max()
    out['X6 S&P en máximo de 52 sem → largo NQ'] = intradia_sig(N, fomc, siguiente(fN, {d: 1 for d in sc.index if sc[d] >= m52[d]}), k)
    semis = ['amd', 'nvda', 'avgo', 'mu', 'amat', 'lrcx', 'qcom', 'txn', 'intc', 'adi']; x7 = {}
    for d in fN:
        x7[d] = 0.0
        if d in fomc: continue
        r = {s_: ACC[s_][d]['c'][11]/ACC[s_][d]['o'][0]-1 for s_ in ACC if d in ACC[s_]}
        a = [r[s_] for s_ in semis if s_ in r]; b = [r[s_] for s_ in r if s_ not in semis]
        if len(a) >= 6 and len(b) >= 15:
            dd = np.mean(a)-np.mean(b)
            if abs(dd) > 0.005: g = N[d]; x7[d] = tr(g, 11, sgn(dd), g['c'][11], None, None, F76, k)
    out['X7 semis vs resto → NQ'] = pd.Series(x7)
    nqr = DF.c.pct_change(); c8 = {d: -1 for d in vr.index if d in nqr.index and nqr[d] > 0 and vr[d] > 0}
    s8 = intradia_sig(N, fomc, siguiente(fN, c8), k); out['X8 NQ y VIX suben juntos → corto'] = s8[s8.index >= VIX.index.min()]
    return out

# ------------------------------------------------------------------ S: corte transversal
NOT = 10_000; CP = 0.0003
def leg(e, x, s, k): return s*NOT*(x/e-1) - k*2*CP*NOT

def ideas_S(ACC, k):
    syms = sorted(ACC); fechas = sorted(set().union(*[set(ACC[s]) for s in syms])); out = {f'S{i}': {} for i in range(1, 8)}
    disp = lambda d: [s for s in syms if d in ACC[s]]
    for q in range(2, len(fechas)):
        d, d1, d2 = fechas[q], fechas[q-1], fechas[q-2]
        for key in ('S1', 'S2', 'S3', 'S4', 'S5'): out[key][d] = 0.0
        u = [s for s in disp(d) if d1 in ACC[s] and d2 in ACC[s]]
        if len(u) < 20: continue
        A = {s: ACC[s][d] for s in u}; P = {s: ACC[s][d1] for s in u}; PP = {s: ACC[s][d2] for s in u}
        def neutro(score, ent, sal, rev):
            o_ = sorted(u, key=lambda s: score[s]); bajos, altos = o_[:3], o_[-3:]
            lg, sh = (bajos, altos) if rev else (altos, bajos)
            return sum(leg(ent(s), sal(s), 1, k) for s in lg) + sum(leg(ent(s), sal(s), -1, k) for s in sh)
        out['S1'][d] = neutro({s: P[s]['c'][-1]/PP[s]['c'][-1]-1 for s in u}, lambda s: A[s]['c'][0], lambda s: A[s]['c'][F76], True)
        out['S2'][d] = neutro({s: A[s]['o'][0]/P[s]['c'][-1]-1 for s in u}, lambda s: A[s]['c'][0], lambda s: A[s]['c'][F76], True)
        out['S3'][d] = neutro({s: A[s]['c'][5]/A[s]['o'][0]-1 for s in u}, lambda s: A[s]['c'][5], lambda s: A[s]['c'][F76], False)
        out['S4'][d] = neutro({s: A[s]['c'][71]/P[s]['c'][-1]-1 for s in u}, lambda s: A[s]['c'][71], lambda s: A[s]['c'][F76], True)
        if q >= 22:
            hist = {}
            for s in u:
                rs = [ACC[s][fechas[j]]['c'][F76]/ACC[s][fechas[j]]['c'][70]-1 for j in range(q-20, q) if fechas[j] in ACC[s]]
                if len(rs) >= 15: hist[s] = np.mean(rs)
            if len(hist) >= 20:
                u2 = list(hist); o_ = sorted(u2, key=lambda s: hist[s])
                out['S5'][d] = sum(leg(A[s]['c'][70], A[s]['c'][F76], 1, k) for s in o_[-3:]) + sum(leg(A[s]['c'][70], A[s]['c'][F76], -1, k) for s in o_[:3])
    C = pd.DataFrame({s: pd.Series({d: ACC[s][d]['c'][-1] for d in ACC[s]}) for s in syms}).sort_index()
    Rt = C.pct_change(); dcal = np.r_[1, np.diff(C.index.values).astype('timedelta64[D]').astype(int)]
    def cartera(rebal, dur, nlg, rank_fn, rev):                       # AUDIT_001 A5: marca diaria a mercado
        p = pd.Series(0.0, index=C.index)
        for a_, b_ in zip(rebal[:-1], rebal[1:]):
            r = rank_fn(a_)
            if r is None or len(r) < 20: continue
            o_ = r.sort_values(); bajos, altos = list(o_.index[:nlg]), list(o_.index[-nlg:])
            lg, sh = (bajos, altos) if rev else (altos, bajos)
            for j in range(a_+1, b_+1):
                p.iloc[j] += NOT*(Rt.iloc[j][lg].fillna(0).sum() - Rt.iloc[j][sh].fillna(0).sum()) - 2*nlg*NOT*SWAP*dcal[j]
            p.iloc[b_] -= k*2*CP*NOT*2*nlg
        return p
    out['S6'] = cartera(list(range(5, len(C), 5)), 5, 3, lambda a_: (C.iloc[a_]/C.iloc[a_-5]-1).dropna(), True)
    mes = C.index.to_period('M'); prim = [j for j in range(1, len(C)) if mes[j] != mes[j-1] and j >= 252]
    out['S7'] = cartera(prim, None, 5, lambda a_: (C.iloc[a_-21]/C.iloc[a_-252]-1).dropna(), False)
    nombres = {'S1': 'S1 reversión de ayer', 'S2': 'S2 noche contra día', 'S3': 'S3 impulso 1.ª media hora', 'S4': 'S4 reversión de fin de día',
               'S5': 'S5 misma media hora', 'S6': 'S6 reversión semanal', 'S7': 'S7 impulso 12-1'}
    return {nombres[k_]: pd.Series(v) if isinstance(v, dict) else v for k_, v in out.items()}

# ------------------------------------------------------------------ reporte
def fila(nom, s1, s2, sb, bot, tieneB, sb3=None):
    s1 = s1.sort_index(); h = len(s1)//2; act = s1[s1 != 0]
    c = pd.concat([s1.rename('a'), bot.rename('b')], axis=1).fillna(0).loc[s1.index.min():s1.index.max()].corr().iloc[0, 1]
    t = ts(s1); okB = (sb.mean() > 0) if tieneB else (t >= 2.5)
    pasa = t >= 2 and s1.iloc[:h].mean() > 0 and s1.iloc[h:].mean() > 0 and s2.mean() > 0 and abs(c) < 0.3 and okB
    b = f'{sb.mean():+.2f} ({ts(sb):+.2f}) · costo×3 {sb3.mean():+.2f}' if tieneB else 'sin datos'
    return pasa, f'| {nom} | {len(act)} | {act.mean():+.1f} | {s1.mean():+.2f} ({t:+.2f}) | {s1.iloc[:h].mean():+.2f} / {s1.iloc[h:].mean():+.2f} | {s2.mean():+.2f} | {c:+.2f} | {b} | {"✅" if pasa else "❌"} |'

if __name__ == '__main__':
    src = open(os.path.join(R, 'investigacion', 'scripts', 'calendario.py')).read().split('T=pd.read_pickle')[0]; Gc = {}; exec(src, Gc)
    Fm = Gc['FOMC']; fomc = set(pd.to_datetime(Fm.split() if isinstance(Fm, str) else Fm))
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); B = dias(os.path.join(X, 'nsx_m5_2011_2018.csv'), 3.0)
    S = dias(os.path.join(X, 'm5_usa500idxusd.csv'), 1.0); W = dias(os.path.join(X, 'm5_usa30idxusd.csv'), 1.0); G = dias(os.path.join(X, 'm5_xauusd.csv'), 1.0)
    ACC = {os.path.basename(p).replace('ususd.csv.gz', ''): dias(p, 1.0) for p in sorted(glob.glob(os.path.join(X, 'acciones', '*.csv.gz')))}
    VIX, BON, DOL = d1(os.path.join(X, 'volidxusd_d1.csv')), d1(os.path.join(X, 'ustbondtrusd_d1.csv')), d1(os.path.join(X, 'dollaridxusd_d1.csv'))
    GA = cargar(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); oA, rA = serie(GA); os.chdir(here); bot = oA+rA
    DA, DB = diario(A), diario(B)
    res = []
    print('| Idea | Días con operación | $/operación | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2011–18 $/día (t) | Pasa |\n|---|---|---|---|---|---|---|---|---|')
    D1, D2, DBk, DB3 = ideas_D(DA, 1), ideas_D(DA, 2), ideas_D(DB, 1), ideas_D(DB, 3)
    for n in D1: p, txt = fila(n, D1[n], D2[n], DBk[n], bot, True, DB3[n]); res.append((n, p)); print(txt, flush=True)
    I1, I2, IB, IB3 = ideas_I(A, fomc, 1, S, G, W), ideas_I(A, fomc, 2, S, G, W), ideas_I(B, set(), 1), ideas_I(B, set(), 3)
    for n in I1: p, txt = fila(n, I1[n], I2[n], IB.get(n, pd.Series([0.0])), bot, n in IB, IB3.get(n)); res.append((n, p)); print(txt, flush=True)
    X1, X2 = ideas_X(A, DA, fomc, 1, VIX, BON, DOL, G, S, ACC), ideas_X(A, DA, fomc, 2, VIX, BON, DOL, G, S, ACC)
    for n in X1: p, txt = fila(n, X1[n], X2[n], pd.Series([0.0]), bot, False); res.append((n, p)); print(txt, flush=True)
    S1, S2 = ideas_S(ACC, 1), ideas_S(ACC, 2)
    for n in S1: p, txt = fila(n, S1[n], S2[n], pd.Series([0.0]), bot, False); res.append((n, p)); print(txt, flush=True)
    ok = [n for n, p in res if p]
    print(f'\n{len(res)} ideas probadas · pasan el criterio central: {len(ok)} → {ok}')
