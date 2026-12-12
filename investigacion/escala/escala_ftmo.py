"""¿Cuánto suma el Scaling Plan de FTMO? (12-dic-2026). Una cuenta 100K, 3 años, mismo simulador intradía (ftmo_plan_intradia.py).
Reglas oficiales (ftmo.com/es/reward-growth-and-scaling-plan): ≥4 meses desde fondeo/último escalado, ≥10% de ganancia neta en esos
4 meses, ≥2 cobros en ese periodo, balance positivo → +25% del capital inicial y reparto 90%. Tamaño del bot proporcional al capital.
Si la cuenta se quema, se pierde el escalado (reto nuevo de 100K)."""
import numpy as np, os
src = open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]; exec(src)
H3 = 756; PEN = float(os.environ.get('PEN', '14'))

def tres(s, escalar, t=6):
    fin = min(s + H3, N); gasto = PRECIO; cob = np.zeros(3); i = s
    etapa = 1; bal = 0.0; n = 0; pausa = 0; k = 0; reemb = False; m = 1.0; split = 0.8; ven = 0; gan = 0.0; ncob = 0; mmax = 1.0
    while i < fin:
        if pausa: pausa -= 1; i += 1; continue
        C = C0*m
        if etapa < 3:
            mf = (0.10 if etapa == 1 else 0.05)*C0; listo = bal >= mf
            r, quema, opero = dia(i, t, None if listo else max(mf-bal, 100), min(0.05*C0, bal+0.10*C0), PEN, relleno=listo)
        else:
            r, quema, opero = dia(i, t*m, None, min(0.05*C, bal+0.10*C), PEN)
        y = min((i - s)//252, 2); i += 1
        agot = 0.02 if etapa < 3 else 0.008
        if quema or bal + r + 0.10*(C if etapa == 3 else C0) < agot*(C if etapa == 3 else C0):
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
                cob[y] += split*bal + (0 if reemb else PRECIO); reemb = True; bal = 0.0; k = 0; ncob += 1
            if escalar and ven >= 84 and gan >= 0.10*C and ncob >= 2 and bal >= 0 and m < 5.0:
                m += 0.25; split = 0.9; ven = 0; gan = 0.0; ncob = 0; mmax = max(mmax, m)
    return cob.sum() - gasto, cob, mmax

starts = np.arange(0, N - H3, 2)
print(f'escenario PEN={PEN} · {len(starts)} arranques (3 años) · 1 cuenta 100K, 6 MNQ por cada $100k')
for nom, esc in (('Sin Scaling Plan', False), ('Con Scaling Plan', True)):
    R = [tres(s, esc) for s in starts]; v = np.array([r[0] for r in R]); c = np.array([r[1] for r in R]); mm = np.array([r[2] for r in R])
    print(f'{nom}: neto 3 años prom ${v.mean():,.0f} mediana ${np.median(v):,.0f} · cobros año 3 prom ${c[:,2].mean():,.0f} mediana ${np.median(c[:,2]):,.0f} p90 ${np.percentile(c[:,2],90):,.0f} · '
          f'escaló al menos 1 vez {np.mean(mm>1):.0%} · capital máx. mediana ${np.median(mm)*100:.0f}k p90 ${np.percentile(mm,90)*100:.0f}k')
