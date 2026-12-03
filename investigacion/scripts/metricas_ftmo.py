"""Métricas completas del plan FTMO 100K 6/6/6 (2-dic-2026). Misma simulación intradía que ftmo_plan_intradia.py (anio), con
seguimiento de tiempos y cobros. Arranques cada 2 días en 2019–2026, horizonte 12 meses (252 días hábiles). Sin modo rescate."""
import numpy as np
src = open('ftmo_plan_intradia.py', encoding='utf-8').read()
exec(src.split('def anio(')[0])

def anio2(s, t1, t2, tf, pen):
    fin = min(s + H, N); gasto = PRECIO; cobros = []; i = s; retos = 1
    etapa = 1; bal = 0.0; n = 0; pausa = 0; k = 0; reemb = False
    t_f1 = t_f2 = t_fond = None; quema1 = None; fond_bal_max = 0.0; fond_bal_min = 0.0; perdio_fondeada = False
    while i < fin:
        if pausa: pausa -= 1; i += 1; continue
        base = {1: t1, 2: t2, 3: tf}[etapa]
        if etapa < 3:
            mf = (0.10 if etapa == 1 else 0.05)*C0; listo = bal >= mf
            r, quema, opero = dia(i, base, None if listo else max(mf-bal, 100), min(0.05*C0, bal+0.10*C0), pen, relleno=listo)
        else:
            r, quema, opero = dia(i, base, None, min(0.05*C0, bal+0.10*C0), pen)
        i += 1
        agot = 0.02 if etapa < 3 else 0.008
        if quema or bal + r + 0.10*C0 < agot*C0:
            if quema1 is None: quema1 = (etapa == 1 and retos == 1)
            if etapa == 3: perdio_fondeada = True
            etapa, bal, n, k, reemb = 1, 0.0, 0, 0, False
            if i < fin: gasto += PRECIO; retos += 1
            continue
        bal += r; n += opero
        if etapa == 3: fond_bal_max = max(fond_bal_max, bal); fond_bal_min = min(fond_bal_min, bal)
        if etapa < 3:
            if bal >= mf and n >= 4:
                if etapa == 1 and t_f1 is None: t_f1 = i - s
                if etapa == 2 and t_f2 is None: t_f2 = i - s
                etapa += 1; bal = 0.0; n = 0; pausa = 2 if etapa == 2 else 5
                if etapa == 3: t_fond = t_fond or (i - s + 5); k = 0
        else:
            k += 1
            if k >= 21 and bal > 0:
                cobros.append((i - s, 0.8*bal + (0 if reemb else PRECIO))); reemb = True; bal = 0.0; k = 0
            elif k >= 21: k = 0
    if quema1 is None: quema1 = False
    total = sum(c for _, c in cobros)
    return dict(neto=total - gasto, gasto=gasto, retos=retos, t_f1=t_f1, t_f2=t_f2, t_fond=t_fond,
                t_cobro1=cobros[0][0] if cobros else None, cobro1=cobros[0][1] if cobros else None, n_cobros=len(cobros),
                total_cobros=total, quema1=quema1, perdio_fond=perdio_fondeada)

starts = np.arange(0, N - H, 2)
def pct(a, q): a = [x for x in a if x is not None]; return np.percentile(a, q) if a else float('nan')
for nom, pen in (('REALISTA (~$25/día/MNQ)', 14.0), ('MITAD DE LA VENTAJA (~$20)', 19.5)):
    R = [anio2(s, 6, 6, 6, pen) for s in starts]
    g = lambda key: [r[key] for r in R]
    m = lambda d: d/21  # días hábiles → meses
    print(f'\n=== {nom} · plan 6/6/6 · {len(R)} arranques ===')
    neto = np.array(g('neto'))
    print(f'Neto 12 meses: promedio ${neto.mean():,.0f} · mediana ${np.median(neto):,.0f} · p10 ${np.percentile(neto,10):,.0f} · p90 ${np.percentile(neto,90):,.0f} · pierde dinero {np.mean(neto<0):.0%}')
    gasto = np.array(g('gasto')); retos = np.array(g('retos'))
    print(f'Retos comprados: promedio {retos.mean():.2f} · mediana {np.median(retos):.0f} · 1 {np.mean(retos==1):.0%} · 2 {np.mean(retos==2):.0%} · 3 {np.mean(retos==3):.0%} · 4+ {np.mean(retos>=4):.0%} · gasto medio ${gasto.mean():,.0f}')
    print(f'Primer reto se quema: {np.mean(g("quema1")):.0%}')
    for key, lab in (('t_f1','aprobar fase 1'), ('t_f2','aprobar fase 2'), ('t_fond','cuenta fondeada'), ('t_cobro1','primer cobro')):
        v = g(key); p = np.mean([x is not None for x in v])
        print(f'{lab:16}: lo logra {p:.0%} en 12m · mediana {m(pct(v,50)):.1f} m · p25 {m(pct(v,25)):.1f} m · p75 {m(pct(v,75)):.1f} m')
    c1 = g('cobro1'); print(f'Primer cobro (incl. reembolso del reto): mediana ${pct(c1,50):,.0f} · p25 ${pct(c1,25):,.0f} · p75 ${pct(c1,75):,.0f}')
    nc = np.array(g('n_cobros')); tc = np.array(g('total_cobros'))
    print(f'Cobros en 12m: promedio {nc.mean():.1f} · con ≥1 cobro {np.mean(nc>0):.0%} · total cobrado mediana ${np.median(tc):,.0f} · p90 ${np.percentile(tc,90):,.0f}')
    fond = [r for r in R if r['t_fond'] is not None]
    print(f'Pierde la fondeada (dentro de los 12m, si llegó): {np.mean([r["perdio_fond"] for r in fond]):.0%}')
