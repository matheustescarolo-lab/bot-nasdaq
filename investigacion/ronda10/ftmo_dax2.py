"""AUDIT_001 A2 + A5 — DAX + Nasdaq en la misma cuenta FTMO, vela a vela (12-dic-2026).
Corrige ftmo_dax.py: en vez de «peor punto del DAX y luego el Nasdaq desplazado», arma UNA línea de tiempo de 5 min en hora NY
(2:00–16:00, 168 velas) y suma vela a vela el flotante del DAX y del Nasdaq: P&L combinado c(t) = DAX_c(t) + NQ_c(t) y peor punto
w(t) = DAX_w(t) + NQ_w(t) (los dos peores dentro de la misma vela: conservador). El freno, la quema y la meta se revisan sobre esa suma.
Colchón del freno = max(0.4% del capital actual, $60 por unidad abierta) (A5). El DAX escala con el tamaño del bot.
Variantes del DAX: 'm15b025' (candidata) y 'm30sin' (la que eligía la malla ORIGINAL del pre-registro, A4).
Guarda /tmp/daxc_<variante>_<era>.npz para portafolio9. Uso: python3 ftmo_dax2.py <carpeta de datos> [2019|2011]"""
import sys, os, numpy as np, pandas as pd
DATOS = sys.argv[1]; ERA = sys.argv[2] if len(sys.argv) > 2 else '2019'
R10 = os.path.dirname(os.path.abspath(__file__)); G = {}; argv0 = sys.argv; sys.argv = [argv0[0], DATOS]
exec(open(os.path.join(R10, 'multimercado.py')).read().split("if __name__ == '__main__':")[0], G); sys.argv = argv0
NB, T0 = 168, 120                     # 168 velas desde las 2:00 NY; minuto 120 = 2:00


def orb_trayecto(g, m, b, cost):
    """Flotante por vela (cierre de vela y peor punto de la vela), en fracción del precio; después de salir queda fijo."""
    o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values; n = m//5; F = len(c) - 1; k = cost/100
    C = np.zeros(len(c)); W = np.zeros(len(c))
    hi, lo = h[:n].max(), l[:n].min()
    for i in range(n, F + 1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            s = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1; e = max(hi, o[i]) if s == 1 else min(lo, o[i]); r = s*((lo if s == 1 else hi) - e)/e - k
            C[i:] = r; W[i:] = r; return C, W
        if up or dn:
            s = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            W[i] = min(s*((l[i] if s == 1 else h[i]) - e)/e, 0) - k
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): r = s*(st - e)/e - k; C[i:] = r; W[i] = min(W[i], r); W[i+1:] = r; return C, W
            if i > 0 and s*(c[i]/c[i-1]-1) < -0.006: r = s*(c[i] - e)/e - k; C[i:] = r; W[i+1:] = r; return C, W
            C[i] = s*(c[i] - e)/e - k; maxp = max(0.0, s*(c[i]-e)/e)
            for j in range(i+1, F + 1):
                piso = st
                if b and maxp >= b/100: piso = max(st, e) if s == 1 else min(st, e)
                W[j] = s*((l[j] if s == 1 else h[j]) - e)/e - k
                if (s == 1 and l[j] <= piso) or (s == -1 and h[j] >= piso):
                    x = min(piso, o[j]) if s == 1 else max(piso, o[j]); r = s*(x - e)/e - k; C[j:] = r; W[j] = min(W[j], r); W[j+1:] = r; return C, W
                maxp = max(maxp, s*((h[j] if s == 1 else l[j]) - e)/e); C[j] = s*(c[j] - e)/e - k
                if s*(c[j]/c[j-1]-1) < -0.006: r = s*(c[j] - e)/e - k; C[j:] = r; W[j+1:] = r; return C, W
            return C, W
    return C, W


x = G['leer']('grxeur'); dias, _ = G['sesiones'](x, 'NY', 'Europe/Berlin', '09:00', '17:30')
VARS = {'m15b025': (15, 0.25), 'm30sin': (30, None)}
DXT = {}
for nv, (m, b) in VARS.items():
    tab = {}
    for d, g in dias.items():
        cc, ww = orb_trayecto(g, m, b, 0.008)
        t_ny = g.index.tz_localize('Europe/Berlin').tz_convert('America/New_York')
        pos = ((t_ny.hour*60 + t_ny.minute - T0)//5).values
        ok = (pos >= 0) & (pos < NB)
        if not ok.any(): continue
        Cg = np.zeros(NB); Wg = np.zeros(NB); p = pos[ok]
        Cg[p] = cc[ok]; Wg[p] = ww[ok]
        last = p.max(); Cg[last+1:] = cc[ok][-1]; Wg[last+1:] = cc[ok][-1]
        tab[pd.Timestamp(d).normalize()] = (Cg, Wg)
    DXT[nv] = tab
    final = np.array([v[0][-1] for v in tab.values()]); print(f"DAX {nv}: {len(tab)} días · {final.mean()*1e4:+.2f} bp/día", flush=True)

sys.argv = [argv0[0], ERA]
os.chdir(os.environ.get('ESTUDIO', '/tmp/estudio')); sys.path.insert(0, os.getcwd())
exec(open(os.path.join(R10, '..', 'escala', 'verificar_fondeada.py'), encoding='utf-8').read().split("starts = np.arange(0, N - H3, 2)")[0])
P0 = 90                                                              # 9:30 NY en la rejilla de 2:00
for nv, tab in DXT.items():
    DC = np.zeros((N, NB)); DW = np.zeros((N, NB))
    for i, d in enumerate(fechas):
        v = tab.get(pd.Timestamp(d).normalize())
        if v is not None: DC[i], DW[i] = v
    np.savez(f'/tmp/daxc_{nv}_{ERA}.npz', c=DC, w=DW); DXT[nv] = (DC, DW)
if os.environ.get('SOLO_GUARDAR'): sys.exit()
DAXN = 0.0; DC = DW = None


def dia_comb(k, base, meta, room, pen, m=1.0, relleno=False, Ccap=None):
    if relleno: no, nr = (1 if MO[k] > 0 else 0), (1 if MR[k] > 0 else 0)
    else:
        no = int(np.round(base*MO[k])); nr = int(np.round(base*MR[k]))
        nr = int(min(nr, max(np.floor(0.85*C0*m*15/(2*PRECIOS[k])) - no, 0)))
    hay_nq = (no > 0 and np.any(Co[k] != 0)) or (nr > 0 and np.any(Cr[k] != 0))
    esc = (base/6.0) if not relleno else (1/6.0)
    dc = DAXN*esc*DC[k] if DAXN else np.zeros(NB); dw = DAXN*esc*DW[k] if DAXN else np.zeros(NB)
    hay_dx = DAXN and np.any(DC[k] != 0)
    if not (hay_nq or hay_dx): return 0.0, False, False
    c = dc.copy(); w = dw.copy()
    mm = no + nr + (DAXN*esc/40_000 if hay_dx else 0)                # unidades abiertas (el DAX en «MNQ equivalentes» de nocional)
    if hay_nq:
        q = pen*(base if not relleno else (no+nr)/2)*RAMPA
        c[P0:] += no*Co[k] + nr*Cr[k] - q; w[P0:] += no*Wo[k] + nr*Wr[k] - q
    cap = Ccap if Ccap else C0*m
    fr = room - max(0.004*cap, 60*mm)
    if fr <= 0: return 0.0, False, False
    for t in range(NB):
        if w[t] <= -room: return -room, True, True
        if w[t] <= -fr: return max(-fr - SLIP*2*mm, -room), False, True
        if meta is not None and c[t] >= meta: return c[t], False, True
    return c[-1], False, True


def tres(s, tf, escalar, pen):
    fin = min(s + H3, N); gasto = PRECIO; cob = 0.0; i = s
    etapa = 1; bal = 0.0; n = 0; pausa = 0; k = 0; reemb = False; m = 1.0; split = 0.8; ven = 0; gan = 0.0; ncob = 0; quemas = 0; fondeo = None
    while i < fin:
        if pausa: pausa -= 1; i += 1; continue
        C = C0*(m if etapa == 3 else 1.0)
        if etapa < 3:
            mf = (0.10 if etapa == 1 else 0.05)*C0; listo = bal >= mf
            r, quema, opero = dia_comb(i, 6, None if listo else max(mf-bal, 100), min(0.05*C0, bal+0.10*C0), pen, 1.0, listo, C0)
        else:
            r, quema, opero = dia_comb(i, tf*m, None, min(0.05*C, bal+0.10*C), pen, m, False, C)
        i += 1
        agot = 0.02 if etapa < 3 else 0.008
        if quema or bal + r + 0.10*C < agot*C:
            quemas += etapa == 3
            etapa, bal, n, k, reemb, m, split, ven, gan, ncob = 1, 0.0, 0, 0, False, 1.0, 0.8, 0, 0.0, 0
            if i < fin: gasto += PRECIO
            continue
        bal += r; n += opero
        if etapa < 3:
            if bal >= mf and n >= 4:
                etapa += 1; bal = 0.0; n = 0; pausa = 2 if etapa == 2 else 5
                if etapa == 3: k = 0; ven = 0; gan = 0.0; ncob = 0; fondeo = fondeo or (i - s)
        else:
            k += 1; ven += 1; gan += r
            if k >= 21 and bal > 0:
                cob += split*bal + (0 if reemb else PRECIO); reemb = True; bal = 0.0; k = 0; ncob += 1
            if escalar and ven >= 84 and gan >= 0.10*C and ncob >= 2 and bal >= 0 and m < 20:
                m += 0.25; split = 0.9; ven = 0; gan = 0.0; ncob = 0
    return cob - gasto, quemas, fondeo


starts = np.arange(0, N - H3, 2); h1 = starts < starts[len(starts)//2]
print(f"ERA {ERA} · {len(starts)} arranques · freno 0.4% del capital · DAX y Nasdaq sumados vela a vela")
print("escenario | DAX | nocional | neto 3 años medio · mediana · pierde | dif. vs sin DAX [IC90] · gana % | 1.ª · 2.ª mitad | fondea ≤6 m | quemas fondeada")
for nom, pen in (('realista', 14.0), ('mitad', 19.5), ('costos×2', 28.0)):
    DAXN = 0.0; DC, DW = DXT['m15b025']; base = np.array([tres(s, 6, True, pen)[0] for s in starts])
    qb = np.mean([tres(s, 6, True, pen)[1] for s in starts[::10]])
    print(f"{nom:9} | — | $0 | ${base.mean():8,.0f} · ${np.median(base):8,.0f} · {np.mean(base<0):4.0%} | — | — | — | {qb:.2f}", flush=True)
    for nv in ('m15b025', 'm30sin'):
        DC, DW = DXT[nv]
        for dn in (200_000, 300_000):
            DAXN = float(dn); Rr = [tres(s, 6, True, pen) for s in starts]
            v = np.array([r[0] for r in Rr]); q = np.array([r[1] for r in Rr]); fo = np.array([r[2] if r[2] is not None else 9999 for r in Rr])
            d = v - base; lo, hi = ic_bloques(d)
            print(f"{nom:9} | {nv} | ${dn/1e3:.0f}k | ${v.mean():8,.0f} · ${np.median(v):8,.0f} · {np.mean(v<0):4.0%} | {d.mean():+8,.0f} [{lo:+,.0f}, {hi:+,.0f}] · {np.mean(d>0):4.0%} | "
                  f"{d[h1].mean():+8,.0f} · {d[~h1].mean():+8,.0f} | {np.mean(fo<=126):4.0%} | {q.mean():.2f}", flush=True)
