"""¿Suman las cosas chicas? (9-dic-2026) · El bot FTMO (6/6/6, realista) + P8 «reversión de las últimas 3 h» (papers_2.py,
el casi-aprobado: +$8.3/día t 1.83 en 2019–26, +$1.6 en 2011–18, corr. 0.10) con su trayectoria intradía real
(entra 12:55 al cierre, sale 15:55, $3 ida y vuelta), dentro del simulador ftmo_plan_intradia.py (mismo freno, metas,
quema, agotado, cobros). P8 con su ventaja histórica completa, a la mitad, y en cero (solo ruido: resta su media).
Las capas en sombra NO se reactivan aquí: se apagaron por decisión del 24-nov (AUDIT_014, t 0.22 en la 1.ª mitad).
Corre en la carpeta del mercado (rg_base.pkl, todo_pesos.pkl, historia_nas_dukascopy.csv)."""
import numpy as np, pandas as pd
src = open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]
exec(src)

d = pd.read_csv('historia_nas_dukascopy.csv', parse_dates=['ny']); g5 = {pd.Timestamp(k): v for k, v in d.groupby(d.ny.dt.date)}
C8 = np.zeros((N, 78)); W8 = np.zeros((N, 78)); ACT = np.zeros(N, bool)
for k in range(1, N):
    a, b = g5.get(fechas[k-1]), g5.get(fechas[k])
    if a is None or b is None or len(a) != 78 or len(b) != 78: continue
    ca, c, h, l = a.close.values, b.close.values, b.high.values, b.low.values
    s = -np.sign(ca[76] - ca[40]); e = c[40]
    if not s: continue
    ACT[k] = True
    for t in range(41, 78):
        tt = min(t, 76)
        C8[k, t] = s*(c[tt]-e)*2 - 1.5 - (1.5 if t >= 76 else 0)
        peor = (l[tt]-e) if s > 0 else (e-h[tt])
        W8[k, t] = min(C8[k, t], peor*2 - 1.5) if t < 76 else C8[k, t]
M8 = C8[ACT, -1].mean(); RAMP8 = np.clip((np.arange(78)-40)/36, 0, 1)
print(f'P8 dentro del simulador: {ACT.sum()} días, ${M8:.2f}/día operado por MNQ')

N8 = 0; QUITA = 0.0
_dia = dia
def dia(k, base, meta, room, pen, relleno=False):
    if N8 == 0 or not ACT[k]: return _dia(k, base, meta, room, pen, relleno)
    no, nr = tam(k, base, relleno); n8 = N8 if not relleno else 1
    ops = (no > 0 and np.any(Co[k] != 0)) or (nr > 0 and np.any(Cr[k] != 0))
    m = no + nr + n8; q = pen*(base if not relleno else (no+nr)/2)*RAMPA*ops
    x8 = n8*(C8[k] - QUITA*M8*RAMP8); y8 = n8*(W8[k] - QUITA*M8*RAMP8)
    c = no*Co[k] + nr*Cr[k] - q + x8; w = no*Wo[k] + nr*Wr[k] - q + y8
    fr = room - max(400.0, 30*2*m)
    if fr <= 0: return 0.0, False, False
    for t in range(78):
        if w[t] <= -room: return -room, True, True
        if w[t] <= -fr: return max(-fr - SLIP*2*m, -room), False, True
        if meta is not None and c[t] >= meta: return c[t], False, True
    return c[-1], False, True

starts = np.arange(0, N - H, 2); mid = fechas[N//2]; h1 = np.array([fechas[s] < mid for s in starts])
print('| Variante | Neto 12 m promedio | Mediana | Pierde dinero | Fondeado ≤6 m | Mediana 1.ª / 2.ª mitad |')
print('|---|---|---|---|---|---|')
import sys
FILAS = (('Bot solo (hoy)', 0, 0), ('+ P8 1 MNQ, ventaja completa', 1, 0), ('+ P8 1 MNQ, media ventaja', 1, 0.5),
         ('+ P8 1 MNQ, ventaja cero', 1, 1), ('+ P8 1 MNQ, pierde los costos ($3/día)', 1, (M8+3)/M8),
         ('+ P8 2 MNQ, ventaja completa', 2, 0), ('+ P8 2 MNQ, ventaja cero', 2, 1))
for nom, n8, quita in (FILAS if len(sys.argv) < 2 else [FILAS[int(i)] for i in sys.argv[1:]]):
    N8, QUITA = n8, quita
    Rr = [anio(s, 6, 6, 6, 14.0) for s in starts]
    v = np.array([r[0] for r in Rr]); fd = np.array([r[1] if r[1] is not None else 9999 for r in Rr])
    print(f'| {nom} | ${v.mean():,.0f} | ${np.median(v):,.0f} | {np.mean(v < 0):.0%} | {np.mean(fd <= 126):.0%} | ${np.median(v[h1]):,.0f} / ${np.median(v[~h1]):,.0f} |', flush=True)
