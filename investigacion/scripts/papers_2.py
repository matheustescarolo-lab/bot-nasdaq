"""Estrategia 2, ronda 3: hipótesis de papers NO probadas antes (9-dic-2026). 1 MNQ ($2/pt), costo $3 ida y vuelta,
swap CFD 6%/360 del nocional por noche en largos. 2011–18 = HistData NSX ×3 (mismo nivel de $ que 2019–26).

PRE-REGISTRO (congelado antes de correr):
 P1 Noche (Boyarchenko-Larsen-Whelan 2023; ETF NightShares): largo cierre 16:00 → apertura 9:30, solo noches entre días hábiles seguidos.
 P2 Apertura europea (BLW 2023): largo 2:00→3:00 NY, datos horarios 24 h (solo 2019–26).
 P3 Pre-Fed (Lucca-Moench 2015): largo apertura del día anterior → 14:00 del día de decisión (solo 2019–26).
 P4 Pre-feriado (Ariel 1990): largo apertura → cierre el último día hábil antes de un feriado de bolsa.
 P5 Periodicidad de media hora (Heston-Korajczyk-Sadka 2010): en 9:30–10:00 y 15:30–16:00, dirección = signo de la suma
    de esa misma media hora en los 20 días previos.
 P6 VWAP de tendencia (Zarattini-Aziz 2023): de 9:35 a 15:55, largo si el cierre de 5 min > VWAP del día, corto si <; costo por giro.
    (2011–18 no tiene volumen real → VWAP = promedio simple; se reporta igual.)
 P7 Día después de un salto del VIX (Hu-Pan-Wang-Zhu, NBER 25817): si el cambio diario del VIX está en el 10% más alto de
    los 252 días previos, largo apertura → 15:55 al día siguiente (solo 2019–26).
 P8 Reversión de las últimas 3 horas (Sheng y otros 2025, índices de China): de 12:55 a 15:55, dirección contraria al signo
    del mismo tramo de ayer.
 ACEPTA si: t ≥ 2 en 2019–26 · 2011–18 > 0 (si no hay datos de 2011–18: t ≥ 2.5 y las dos mitades de 2019–26 > 0)
            · con costos ×2 sigue > 0 · |correlación diaria con el bot| < 0.3. No se ajusta nada después de ver resultados."""
import numpy as np, pandas as pd, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
USD, COSTO, SWAP = 2.0, 3.0, 0.06/360

def dias(arch, esc):
    d = pd.read_csv(arch, parse_dates=['ny']); out = {}
    for f, g in d.groupby(d.ny.dt.date):
        g = g.sort_values('ny')
        out[pd.Timestamp(f)] = dict(t=g.ny.dt.strftime('%H:%M').values, o=g.open.values*esc, h=g.high.values*esc,
                                    l=g.low.values*esc, c=g.close.values*esc, v=g.tick_volume.values.astype(float))
    return out

def idx(g, hhmm):                       # índice de la vela que EMPIEZA a esa hora (None si no está)
    w = np.where(g['t'] == hhmm)[0]; return int(w[0]) if len(w) else None

def completos(D): return {k: g for k, g in D.items() if len(g['c']) == 78}

def p1(D, k=1.0):
    ks = sorted(D); s = {}
    for a, b in zip(ks, ks[1:]):
        if (b-a).days == 1:
            x = D[a]['c'][-1]; s[b] = (D[b]['o'][0]-x)*USD - k*COSTO - SWAP*2*x
    return pd.Series(s)

def p2(k=1.0):
    h = pd.concat([pd.read_csv(f'{R}/extra/nas_h1_{y}.csv') for y in range(2019, 2027)], ignore_index=True)
    t = pd.to_datetime(h.timestamp, unit='ms', utc=True).dt.tz_convert('America/New_York')
    h = h[(t.dt.hour == 2) & (t.dt.weekday < 5)].copy(); h['d'] = t[h.index].dt.tz_localize(None).dt.normalize().values
    return pd.Series(((h.close-h.open)*USD - k*COSTO).values, index=pd.to_datetime(h.d.values)).groupby(level=0).sum()

def p3(D, fomc, k=1.0):
    ks = sorted(D); s = {}
    for a, b in zip(ks, ks[1:]):
        if b in fomc and (i := idx(D[b], '13:55')) is not None:
            e = D[a]['o'][0]; x = D[b]['c'][i]; s[b] = (x-e)*USD - k*COSTO - SWAP*2*e*(b-a).days
    return pd.Series(s)

def p4(D, k=1.0):
    ks = sorted(D); s = {}
    for a, b in zip(ks, ks[1:]):
        if np.busday_count(a.date(), b.date()) > 1:                       # se salta al menos un día hábil = feriado
            g = D[a]; s[a] = (g['c'][-1]-g['o'][0])*USD - k*COSTO
    return pd.Series(s)

def p5(D, k=1.0):
    C = completos(D); ks = sorted(C); s = {}; hist = {0: [], 72: []}
    for d in ks:
        g = C[d]; tot = 0.0; hubo = False
        for i0 in (0, 72):
            r = g['c'][i0+5] - g['o'][i0]
            if len(hist[i0]) >= 20:
                sg = np.sign(sum(hist[i0][-20:]))
                if sg: tot += sg*r*USD - k*COSTO; hubo = True
            hist[i0].append(r/g['o'][i0])
        if hubo: s[d] = tot
    return pd.Series(s)

def p6(D, k=1.0):
    C = completos(D); s = {}
    for d, g in C.items():
        tp = (g['h']+g['l']+g['c'])/3; vw = np.cumsum(tp*g['v'])/np.cumsum(g['v'])
        pos = 0; pnl = 0.0
        for i in range(0, 76):                                            # decide al cierre de la vela i, mantiene la i+1
            nuevo = int(np.sign(g['c'][i]-vw[i]))
            if nuevo != pos: pnl -= k*COSTO/2*(abs(nuevo-pos)); pos = nuevo
            pnl += pos*(g['c'][i+1]-g['c'][i])*USD
        pnl -= k*COSTO/2*abs(pos); s[d] = pnl
    return pd.Series(s)

def p7(D, k=1.0):
    v = pd.read_csv(f'{R}/extra/vix_curva.csv', parse_dates=['fecha']).set_index('fecha')['^VIX'].dropna()
    ch = v.pct_change(); um = ch.rolling(252).quantile(0.9).shift(1)
    senal = (ch >= um); ks = sorted(D); s = {}
    for a, b in zip(ks, ks[1:]):
        if a in senal.index and senal.loc[a]:
            g = D[b]; s[b] = (g['c'][-1]-g['o'][0])*USD - k*COSTO
    return pd.Series(s)

def p8(D, k=1.0):
    C = completos(D); ks = sorted(C); s = {}
    for a, b in zip(ks, ks[1:]):
        ra = C[a]['c'][-2] - C[a]['c'][40]; g = C[b]
        if ra: s[b] = -np.sign(ra)*(g['c'][-2]-g['c'][40])*USD - k*COSTO
    return pd.Series(s)

def ts(x): return x.mean()/x.std(ddof=1)*np.sqrt(len(x)) if len(x) > 2 and x.std() > 0 else 0.0

if __name__ == '__main__':
    import sys; sys.path.insert(0, os.path.dirname(__file__))
    src = open(os.path.join(os.path.dirname(__file__), 'calendario.py')).read().split('T=pd.read_pickle')[0]; G = {}; exec(src, G)
    F = G['FOMC']; fomc = set(pd.to_datetime(F.split() if isinstance(F, str) else F))
    A = dias(f'{R}/historia_nas_dukascopy.csv', 1.0); B = dias(f'{R}/extra/nsx_m5_2011_2018.csv', 3.0)
    todosA = pd.DatetimeIndex(sorted(A)); todosB = pd.DatetimeIndex(sorted(B))
    bot = pd.read_csv(f'{R}/investigacion/resultados/bot_diario_2019_2026.csv', parse_dates=['fecha']).set_index('fecha')
    bot = bot.orb_usd_por_mnq + bot.ruido_usd_por_mnq
    H = {'P1 Noche': (lambda k: p1(A, k), lambda k: p1(B, k)), 'P2 Apertura europea 2–3 am': (lambda k: p2(k), None),
         'P3 Pre-Fed': (lambda k: p3(A, fomc, k), None), 'P4 Pre-feriado': (lambda k: p4(A, k), lambda k: p4(B, k)),
         'P5 Periodicidad media hora': (lambda k: p5(A, k), lambda k: p5(B, k)), 'P6 VWAP tendencia': (lambda k: p6(A, k), lambda k: p6(B, k)),
         'P7 Día tras salto del VIX': (lambda k: p7(A, k), None), 'P8 Reversión últimas 3 h': (lambda k: p8(A, k), lambda k: p8(B, k))}
    print('| Hipótesis | Trades | $/trade | $/día 2019–26 (t) | 1.ª / 2.ª mitad | 2011–18 $/día (t) | costos ×2 $/día | corr. bot | Veredicto |')
    print('|---|---|---|---|---|---|---|---|---|')
    for nom, (fa, fb) in H.items():
        sa = fa(1.0); da = sa.reindex(todosA, fill_value=0.0); da = da[da.index >= todosA[20]]
        m = len(da)//2; h1, h2 = da.iloc[:m].mean(), da.iloc[m:].mean(); ta = ts(da)
        d2 = fa(2.0).reindex(da.index, fill_value=0.0).mean()
        cb = pd.concat([da, bot], axis=1, join='inner').corr().iloc[0, 1]
        if fb:
            db = fb(1.0).reindex(todosB, fill_value=0.0); db = db[db.index >= todosB[20]]; ob = f'{db.mean():+.2f} ({ts(db):+.2f})'; okb = db.mean() > 0
        else: ob = 'sin datos'; okb = ta >= 2.5 and h1 > 0 and h2 > 0
        ok = ta >= 2 and okb and d2 > 0 and abs(cb) < 0.3
        print(f'| {nom} | {len(sa)} | {sa.mean():+.1f} | {da.mean():+.2f} ({ta:+.2f}) | {h1:+.2f} / {h2:+.2f} | {ob} | {d2:+.2f} | {cb:+.2f} | {"✅ PASA" if ok else "❌"} |')
