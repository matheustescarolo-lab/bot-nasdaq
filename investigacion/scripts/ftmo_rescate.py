"""Modo rescate «salvar o morir»: cuenta FTMO 100K en fase 1 (faltan $18,000) o fase 2 (faltan $13,000) que quedó agotada
con $2,000 antes de la pérdida máxima. Sigue operando con n MNQ por estrategia (mismas capas, 4 en sombra), SIN freno ni colchón
abajo (tocar el límite = muere), hasta revivir, morir o cumplir T días hábiles. Trayectoria intradía real (rg_base.pkl),
costos «realista» ($14/día/MNQ), arranques cada 2 días en 2019–2026. Requiere rg_base.pkl, todo_pesos.pkl y ftmo_plan_intradia.py.
Resultado (1-dic-2026), fase 1, 60 días: 2 MNQ revive 0.2% · 4 MNQ 9.2% · 6 MNQ 11.5% (muere 85%, vence 4%, decide en 6 días) ·
12 MNQ 8.5% · 18 MNQ 7.3%. Con el freno normal la cuenta se queda tiesa (~$400 del límite, sin poder abrir): por eso se quita."""
import numpy as np
src = open('ftmo_plan_intradia.py', encoding='utf-8').read()
exec(src.split('def anio(')[0])
PEN = 14.0


def dia_r(k, base, meta, room, pen):
    no, nr = tam(k, base)
    if not ((no > 0 and np.any(Co[k] != 0)) or (nr > 0 and np.any(Cr[k] != 0))):
        return 0.0, False
    q = pen*base*RAMPA
    c = no*Co[k] + nr*Cr[k] - q; w = no*Wo[k] + nr*Wr[k] - q
    for t in range(78):
        if w[t] <= -room: return -room, True
        if c[t] >= meta: return c[t], False
    return c[-1], False


def rescate(s, n, T, falta, room0=2000.0):
    bal = 0.0
    for d in range(T):
        if s + d >= N: return None
        r, quema = dia_r(s + d, n, falta - bal, min(5000.0, room0 + bal), PEN)
        bal += r
        if quema: return 'muere', d + 1
        if bal >= falta: return 'revive', d + 1
    return 'plazo', T


for et, falta in (('FASE 1', 18000.0), ('FASE 2', 13000.0)):
    print(f'\n== {et} · faltan ${falta:,.0f} · colchón $2,000 ==\nMNQ  plazo  revive  muere  vence  días med.')
    for T in (20, 40, 60):
        for n in (2, 3, 4, 6, 9, 12, 18):
            res = [r for r in (rescate(s, n, T, falta) for s in range(0, N - T, 2)) if r]
            rv = np.mean([r[0] == 'revive' for r in res]); mu = np.mean([r[0] == 'muere' for r in res])
            print(f'{n:>3}  {T:>4}d  {rv:6.1%}  {mu:6.1%}  {1-rv-mu:6.1%}  {np.median([r[1] for r in res]):4.0f}')
