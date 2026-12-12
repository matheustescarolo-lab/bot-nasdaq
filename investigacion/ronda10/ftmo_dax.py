"""¿Cuánto suma el ORB del DAX (15 min, BE 0.25%) en las MISMAS cuentas FTMO del bot del Nasdaq? (12-dic-2026)
Simulador secuencial de verificar_fondeada.py (1 cuenta, 3 años desde cada arranque, freno, metas, quema, cobros, escalado proporcional).
El DAX opera 9:00–17:30 Fráncfort (3:00–11:30 NY), antes y encima del Nasdaq: el día combinado se aproxima con el peor punto del DAX
y luego el camino del Nasdaq desplazado por el resultado del DAX (conservador). Tamaño del DAX como nocional en dólares (DAXN).
También: chequeo 3 del pre-registro (sin sacudida). Uso: python3 ftmo_dax.py <carpeta de datos> [2019|2011]"""
import sys, os, pickle, numpy as np, pandas as pd
DATOS = sys.argv[1]; ERA = sys.argv[2] if len(sys.argv) > 2 else '2019'
R10 = os.path.dirname(os.path.abspath(__file__))
G = {}; sys_argv = sys.argv; sys.argv = [sys.argv[0], DATOS]
exec(open(os.path.join(R10, 'multimercado.py')).read().split("if __name__ == '__main__':")[0], G); sys.argv = sys_argv


def orb_camino(g, m=15, b=0.25, cost=0.008, sac=True):
    """(resultado %, peor punto % durante la operación). Mismas reglas que multimercado.orb."""
    o, h, l, c = g.open.values, g.high.values, g.low.values, g.close.values; n = m//5; F = len(c) - 1
    hi, lo = h[:n].max(), l[:n].min(); k = cost/100
    for i in range(n, F + 1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            s = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1; e = max(hi, o[i]) if s == 1 else min(lo, o[i]); r = s*((lo if s == 1 else hi) - e)/e - k
            return r, r
        if up or dn:
            s = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            peor = min(0.0, s*((l[i] if s == 1 else h[i]) - e)/e) - k
            if (s == 1 and c[i] <= st) or (s == -1 and c[i] >= st): r = s*(st - e)/e - k; return r, min(peor, r)
            if sac and i > 0 and s*(c[i]/c[i-1]-1) < -0.006: r = s*(c[i] - e)/e - k; return r, min(peor, r)
            maxp = max(0.0, s*(c[i]-e)/e)
            for j in range(i+1, F + 1):
                piso = st
                if b and maxp >= b/100: piso = max(st, e) if s == 1 else min(st, e)
                if (s == 1 and l[j] <= piso) or (s == -1 and h[j] >= piso):
                    x = min(piso, o[j]) if s == 1 else max(piso, o[j]); r = s*(x - e)/e - k; return r, min(peor, r)
                peor = min(peor, s*((l[j] if s == 1 else h[j]) - e)/e - k)
                maxp = max(maxp, s*((h[j] if s == 1 else l[j]) - e)/e)
                if sac and s*(c[j]/c[j-1]-1) < -0.006: r = s*(c[j] - e)/e - k; return r, min(peor, r)
            r = s*(c[F] - e)/e - k; return r, min(peor, r)
    return 0.0, 0.0


x = G['leer']('grxeur'); dias, _ = G['sesiones'](x, 'NY', 'Europe/Berlin', '09:00', '17:30'); fd = sorted(dias)
DX = {d: orb_camino(dias[d]) for d in fd}
sin_sac = pd.Series([orb_camino(dias[d], sac=False)[0] for d in fd], index=pd.DatetimeIndex(fd))
print(f"Chequeo 3 (sin sacudida): 2011–18 {sin_sac[sin_sac.index.year < 2019].mean()*1e4:+.2f} bp/día (t {G['st'](sin_sac[sin_sac.index.year < 2019])[1]:+.1f}) · "
      f"2019–26 {sin_sac[sin_sac.index.year >= 2019].mean()*1e4:+.2f} (t {G['st'](sin_sac[sin_sac.index.year >= 2019])[1]:+.1f})")

sys.argv = [sys.argv[0], ERA]
os.chdir(os.environ.get('ESTUDIO', '/tmp/estudio')); sys.path.insert(0, os.getcwd())
src = open(os.path.join(R10, '..', 'escala', 'verificar_fondeada.py'), encoding='utf-8').read().split("starts = np.arange(0, N - H3, 2)")[0]
exec(src)
DXr = np.zeros(N); DXw = np.zeros(N)
for i, d in enumerate(fechas):
    v = DX.get(pd.Timestamp(d).normalize())
    if v: DXr[i], DXw[i] = v
np.savez(f"/tmp/dax_{ERA}.npz", r=DXr, w=DXw)
if os.environ.get("SOLO_GUARDAR"): sys.exit()
print(f"ERA {ERA}: días del Nasdaq con DAX {np.mean(DXr != 0):.0%} · DAX ORB {DXr.mean()*1e4:+.2f} bp/día")
DAXN = 0.0

def dia3(k, base, meta, room, pen, m=1.0, relleno=False):
    escala = (base/6.0) if not relleno else (1/6.0)                   # el DAX escala con el tamaño del bot (fases, escalado, relleno)
    rd = DAXN*escala*DXr[k]; wd = DAXN*escala*DXw[k]
    if rd == 0 and wd == 0: return dia2(k, base, meta, room, pen, m, relleno)
    if wd <= -room: return -room, True, True
    fr0 = room - 400.0
    if wd <= -fr0: return max(-fr0 - 50, -room), False, True          # el freno corta en el DAX
    if meta is not None and rd >= meta: return rd, False, True
    r, q, op = dia2(k, base, None if meta is None else max(meta - rd, 100), room + rd, pen, m, relleno)
    return rd + r, q, True


def tres(s, tf, escalar, pen):
    fin = min(s + H3, N); gasto = PRECIO; cob = 0.0; i = s
    etapa = 1; bal = 0.0; n = 0; pausa = 0; k = 0; reemb = False; m = 1.0; split = 0.8; ven = 0; gan = 0.0; ncob = 0; quemas = 0; fondeo = None
    while i < fin:
        if pausa: pausa -= 1; i += 1; continue
        C = C0*(m if etapa == 3 else 1.0)
        if etapa < 3:
            mf = (0.10 if etapa == 1 else 0.05)*C0; listo = bal >= mf
            r, quema, opero = dia3(i, 6, None if listo else max(mf-bal, 100), min(0.05*C0, bal+0.10*C0), pen, 1.0, listo)
        else:
            r, quema, opero = dia3(i, tf*m, None, min(0.05*C, bal+0.10*C), pen, m)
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
print("escenario | DAX nocional (con 6 MNQ) | neto 3 años medio · mediana · pierde | dif. vs sin DAX [IC90] · gana % | 1.ª · 2.ª mitad | fondea en ≤6 meses | quemas en fondeada")
for nom, pen in (('realista', 14.0), ('mitad', 19.5), ('costos×2', 28.0)):
    DAXN = 0.0; base = np.array([tres(s, 6, True, pen)[0] for s in starts])
    for dn in (0, 100_000, 200_000, 300_000):
        DAXN = float(dn); Rr = [tres(s, 6, True, pen) for s in starts]
        v = np.array([r[0] for r in Rr]); q = np.array([r[1] for r in Rr]); fo = np.array([r[2] if r[2] is not None else 9999 for r in Rr])
        d = v - base; lo, hi = ic_bloques(d) if dn else (0, 0)
        print(f"{nom:9} | ${dn/1e3:.0f}k | ${v.mean():8,.0f} · ${np.median(v):8,.0f} · {np.mean(v<0):4.0%} | {d.mean():+8,.0f} [{lo:+,.0f}, {hi:+,.0f}] · {np.mean(d>0):4.0%} | "
              f"{d[h1].mean():+8,.0f} · {d[~h1].mean():+8,.0f} | {np.mean(fo<=126):4.0%} | {q.mean():.2f}", flush=True)
