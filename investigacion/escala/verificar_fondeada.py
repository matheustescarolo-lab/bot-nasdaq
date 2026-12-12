"""Verificación de la propuesta del 12-dic: menos MNQ en la cuenta fondeada + Scaling Plan de FTMO.
Simulador SECUENCIAL (historia en orden, sin bootstrap) = ftmo_plan_intradia.py (freno, metas, quema, agotado, cobros cada 21 días,
reembolso) + Scaling Plan oficial (≥84 días hábiles desde fondeo/último escalado, ≥10% del capital actual, ≥2 cobros, balance ≥0
→ +25% del capital inicial y reparto 90%; tope 20×, es decir $2M). Tamaño de la fondeada = TAMF × m, y los límites (5%/10%) y el margen
(85% a 1:15) escalan con el capital (corrige el tope artificial de $150k de escala_ftmo.py). Fases 1 y 2 siempre a 6 MNQ.
Una cuenta 100K, 3 años desde cada arranque (cada 2 días). Al quemar: reto nuevo de $590 a 100K.
Eras: 2019–26 (rg_base.pkl, capas actuales) y 2011–18 (rg_2011.pkl de reglas_2011.py: NSX ×3, solo filtro de caída y «cierre de ayer»,
sin día Fed porque el calendario empieza en 2019).
Criterios PRE-REGISTRADOS (12-dic, antes de correr): la propuesta (3 MNQ + escalado) suma si, contra hoy (6 MNQ sin escalado):
 (1) neto medio a 3 años mayor en 2019–26 realista con IC90 por bloques de la diferencia > 0;
 (2) mayor también en las dos mitades de arranques;
 (3) mayor con costos ×2 (pen 28) y con mitad de ventaja (19.5);
 (4) no peor en 2011–18 (diferencia media ≥ 0);
 (5) meseta: 3, 4 y 5 MNQ todos mejores que 6.
Uso: python3 verificar_fondeada.py [2019|2011]"""
import sys, pickle, numpy as np
ERA = sys.argv[1] if len(sys.argv) > 1 else '2019'
src = open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]; exec(src)
if ERA == '2011':
    Co, Wo, Cr, Wr = pickle.load(open('rg_2011.pkl', 'rb')); P = pickle.load(open('pesos_2011.pkl', 'rb'))
    MO, MR, PRECIOS, fechas = P['MO'], P['MR'], P['precio'], P['fechas']; N = len(MO)
else:
    PRECIOS = np.array(R.precio, float)
H3 = 756


def dia2(k, base, meta, room, pen, m=1.0, relleno=False):
    if relleno: no, nr = (1 if MO[k] > 0 else 0), (1 if MR[k] > 0 else 0)
    else:
        no = int(np.round(base*MO[k])); nr = int(np.round(base*MR[k]))
        nr = int(min(nr, max(np.floor(0.85*C0*m*15/(2*PRECIOS[k])) - no, 0)))
    if not ((no > 0 and np.any(Co[k] != 0)) or (nr > 0 and np.any(Cr[k] != 0))): return 0.0, False, False
    mm = no + nr; q = pen*(base if not relleno else mm/2)*RAMPA
    c = no*Co[k] + nr*Cr[k] - q; w = no*Wo[k] + nr*Wr[k] - q
    fr = room - max(0.004*C0*m, 60*mm)                                   # AUDIT_002 A3: colchón 0.4% del capital actual
    if fr <= 0: return 0.0, False, False
    for t in range(78):
        if w[t] <= -room: return -room, True, True
        if w[t] <= -fr: return max(-fr - SLIP*2*mm, -room), False, True
        if meta is not None and c[t] >= meta: return c[t], False, True
    return c[-1], False, True


def tres(s, tf, escalar, pen):
    fin = min(s + H3, N); gasto = PRECIO; cob = 0.0; i = s
    etapa = 1; bal = 0.0; n = 0; pausa = 0; k = 0; reemb = False; m = 1.0; split = 0.8; ven = 0; gan = 0.0; ncob = 0; quemas = 0
    while i < fin:
        if pausa: pausa -= 1; i += 1; continue
        C = C0*(m if etapa == 3 else 1.0)
        if etapa < 3:
            mf = (0.10 if etapa == 1 else 0.05)*C0; listo = bal >= mf
            r, quema, opero = dia2(i, 6, None if listo else max(mf-bal, 100), min(0.05*C0, bal+0.10*C0), pen, 1.0, listo)
        else:
            r, quema, opero = dia2(i, tf*m, None, min(0.05*C, bal+0.10*C), pen, m)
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
                if etapa == 3: k = 0; ven = 0; gan = 0.0; ncob = 0
        else:
            k += 1; ven += 1; gan += r
            if k >= 21 and bal > 0:
                cob += split*bal + (0 if reemb else PRECIO); reemb = True; bal = 0.0; k = 0; ncob += 1
            if escalar and ven >= 84 and gan >= 0.10*C and ncob >= 2 and bal >= 0 and m < 20:
                m += 0.25; split = 0.9; ven = 0; gan = 0.0; ncob = 0
    return cob - gasto, quemas, m


def ic_bloques(x, B=2000, L=63, seed=1):
    rng = np.random.default_rng(seed); n = len(x); nb = int(np.ceil(n/L)); out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n - L + 1, nb); out[b] = np.concatenate([x[j:j+L] for j in st])[:n].mean()
    return np.percentile(out, [5, 95])


starts = np.arange(0, N - H3, 2); h1 = starts < starts[len(starts)//2]
print(f"ERA {ERA} · {fechas[0].date()} → {fechas[-1].date()} · {len(starts)} arranques de 3 años · 1 cuenta FTMO 100K, fases a 6 MNQ")
print("escenario | fondeada | neto 3 años: medio · mediana · pierde | dif. media vs hoy [IC90] · gana en % de arranques | dif. 1.ª · 2.ª mitad | quemas en fondeada (prom.) · capital final mediano")
for nom, pen in (('realista', 14.0), ('mitad', 19.5), ('costos×2', 28.0)):
    base = np.array([tres(s, 6, False, pen)[0] for s in starts])
    for tf, esc in ((6, False), (6, True), (5, True), (4, True), (3, True), (2, True), (3, False)):
        Rr = [tres(s, tf, esc, pen) for s in starts]; v = np.array([r[0] for r in Rr]); q = np.array([r[1] for r in Rr]); mm = np.array([r[2] for r in Rr])
        d = v - base; lo, hi = ic_bloques(d) if (tf, esc) != (6, False) else (0, 0)
        print(f"{nom:9} | {tf} MNQ {'+esc' if esc else '    '} | ${v.mean():8,.0f} · ${np.median(v):8,.0f} · {np.mean(v<0):4.0%} | "
              f"{d.mean():+8,.0f} [{lo:+,.0f}, {hi:+,.0f}] · {np.mean(d>0):4.0%} | {d[h1].mean():+8,.0f} · {d[~h1].mean():+8,.0f} | {q.mean():.2f} · ${np.median(mm)*100:.0f}k", flush=True)
