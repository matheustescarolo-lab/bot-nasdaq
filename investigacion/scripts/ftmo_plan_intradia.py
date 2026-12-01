"""AUDIT_017 A1 · Re-simulación del plan FTMO 2-Step 100K con el bot ACTUAL y sus reglas de riesgo reales (intradía).
Corrige lo que señaló Neon en ftmo_plan_tamanos.py / ftmo_hasta_fondeo.py:
- serie del bot actual: 4 capas en sombra (cot, r9=VIX9D, nfp, pay=cierre de ayer) → R.pesos(('cot', 'r9', 'nfp', 'pay')), no las 8 capas;
- trayectoria intradía de cada día (rg_base.pkl: c = P&L al cierre de cada vela de 5 min, w = peor punto de la vela);
- pérdida diaria 5% y máxima 10% medidas intradía; freno del bot: cierra a max($400, 30 pts × $2 × MNQ abiertos) del límite, con
  2 pts de deslizamiento por MNQ; si el espacio no alcanza para el colchón, ese día no opera;
- AGOTADO del bot: reto (fase 1/2) se abandona con < 2% antes de la pérdida máxima; fondeada con < 0.8%;
- guardia de margen 85% a 1:15 (reglas.diario margen=True); meta del día: el bot cierra al alcanzar la meta de la fase;
- relleno: meta lograda antes de 4 días de trading → 1 MNQ por estrategia hasta completar 4 días;
- pausas entre etapas: 2 días hábiles tras fase 1 (cuenta nueva) y 5 tras fase 2 (KYC + contrato);
- fondeada: cobro cada 21 días hábiles si hay ganancia, 80%; el precio del reto se reembolsa con el 1.er cobro de CADA fondeada;
- al quemar o agotar: se compra otro reto ($590) salvo que sea el último día del año simulado;
- arranques cada 2 días en todo el rango con 12 meses completos por delante (incluye 2024–2025).
Costos: «realista» resta $14/día por MNQ base en días con operaciones (rampa lineal a lo largo del día); «mitad», $19.5.
Se reporta todo, inicio en 2019–22 (1.ª mitad) e inicio en 2023+ (2.ª mitad). Requiere rg_base.pkl y todo_pesos.pkl (reglas.py, todo.py)."""
import pickle, numpy as np
import reglas as R

C0 = 100_000; PRECIO = 590; H = 252; SLIP = 2.0
Co, Wo, Cr, Wr = pickle.load(open('rg_base.pkl', 'rb'))
MO, MR = R.pesos(('cot', 'r9', 'nfp', 'pay'))
N = len(MO); fechas = R.fechas
mx_margen = np.floor(0.85*C0*15/(2*R.precio))                   # MNQ que caben en el 85% del margen a 1:15
RAMPA = np.arange(1, 79)/78


def tam(k, base, relleno=False):
    if relleno:
        return (1 if MO[k] > 0 else 0), (1 if MR[k] > 0 else 0)
    no = np.round(base*MO[k]); nr = np.round(base*MR[k])
    nr = min(nr, max(mx_margen[k]-no, 0))
    return int(no), int(nr)


def dia(k, base, meta, room, pen, relleno=False):
    """(resultado, quema, operó). room = pérdida que queda hasta el límite (min de diario y total)."""
    no, nr = tam(k, base, relleno)
    ops_o = no > 0 and np.any(Co[k] != 0); ops_r = nr > 0 and np.any(Cr[k] != 0)
    if not (ops_o or ops_r):
        return 0.0, False, False
    m = no + nr
    q = pen*(base if not relleno else m/2)*RAMPA                     # costo extra realista, repartido en el día
    c = no*Co[k] + nr*Cr[k] - q; w = no*Wo[k] + nr*Wr[k] - q
    fr = room - max(400.0, 30*2*m)
    if fr <= 0:
        return 0.0, False, False                                     # sin espacio para el colchón del freno: no opera
    for t in range(78):
        if w[t] <= -room: return -room, True, True                   # tocó el límite de FTMO antes que el freno (hueco)
        if w[t] <= -fr: return max(-fr - SLIP*2*m, -room), False, True
        if meta is not None and c[t] >= meta: return c[t], False, True
    return c[-1], False, True


def anio(s, t1, t2, tf, pen):
    fin = min(s + H, N); gasto = PRECIO; cobro = 0.0; i = s
    etapa = 1; bal = 0.0; n = 0; pausa = 0; k = 0; reemb = False; fondeado = None
    while i < fin:
        if pausa: pausa -= 1; i += 1; continue
        base = {1: t1, 2: t2, 3: tf}[etapa]
        if etapa < 3:
            mf = (0.10 if etapa == 1 else 0.05)*C0
            listo = bal >= mf
            r, quema, opero = dia(i, base, None if listo else max(mf-bal, 100), min(0.05*C0, bal+0.10*C0), pen, relleno=listo)
        else:
            r, quema, opero = dia(i, base, None, min(0.05*C0, bal+0.10*C0), pen)
        i += 1
        agot = 0.02 if etapa < 3 else 0.008
        if quema or bal + r + 0.10*C0 < agot*C0:                     # perdida (FTMO) o agotada (regla del bot) → reto nuevo
            etapa, bal, n, k, reemb = 1, 0.0, 0, 0, False
            if i < fin: gasto += PRECIO
            continue
        bal += r; n += opero
        if etapa < 3:
            if bal >= mf and n >= 4:
                etapa += 1; bal = 0.0; n = 0; pausa = 2 if etapa == 2 else 5
                if etapa == 3: fondeado = fondeado or (i - s); k = 0
        else:
            k += 1
            if k >= 21 and bal > 0:
                cobro += 0.8*bal + (0 if reemb else PRECIO); reemb = True; bal = 0.0; k = 0
    return cobro - gasto, fondeado


if __name__ == '__main__':
    starts = np.arange(0, N - H, 2); mid = fechas[N//2]; h1 = np.array([fechas[s] < mid for s in starts])
    print(f"días {N} ({fechas[0].date()} → {fechas[-1].date()}) · arranques {len(starts)} · 1.ª mitad arranca antes de {mid.date()}")
    print("escenario · fase1/fase2/fondeada MNQ | neto 12m promedio | mediana | pierde dinero | fondeado ≤3m / ≤6m / ≤12m | mediana 1.ª mitad · 2.ª mitad | pierde 1.ª · 2.ª")
    for nom, pen in (('realista', 14.0), ('mitad', 19.5)):
        for t1, t2, tf in ((6, 6, 6), (6, 6, 4), (6, 4, 4), (4, 4, 4), (3, 3, 3)):
            Rr = [anio(s, t1, t2, tf, pen) for s in starts]
            v = np.array([r[0] for r in Rr]); fd = np.array([r[1] if r[1] is not None else 9999 for r in Rr])
            print(f"{nom:8} {t1}/{t2}/{tf} | ${v.mean():8,.0f} | ${np.median(v):8,.0f} | {np.mean(v < 0):4.0%} | "
                  f"{np.mean(fd <= 63):4.0%} / {np.mean(fd <= 126):4.0%} / {np.mean(fd <= 252):4.0%} | "
                  f"${np.median(v[h1]):7,.0f} · ${np.median(v[~h1]):7,.0f} | {np.mean(v[h1] < 0):4.0%} · {np.mean(v[~h1] < 0):4.0%}", flush=True)
