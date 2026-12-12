"""D4 (estricta, sin fin de semana) dentro del simulador FTMO (ver PREREGISTRO_FTMO_D4.md). Correr en la carpeta del estudio
(rg_base.pkl, todo_pesos.pkl, reglas.py, ftmo_plan_intradia.py, historia_nas_dukascopy.csv)."""
import sys, numpy as np, pandas as pd
src = open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]
exec(src)
SW = 0.06/360
d = pd.read_csv('historia_nas_dukascopy.csv', parse_dates=['ny']); g5 = {pd.Timestamp(k): v for k, v in d.groupby(d.ny.dt.date) if len(v) == 78}
# operaciones de D4 sobre los días completos (misma lógica que rescate/confirmar3.c1_estricta)
f = sorted(g5); idx = pd.DatetimeIndex(f); wd = idx.dayofweek
sc = np.array([g5[x].close.values[75] for x in f]); px = np.array([g5[x].open.values[77] for x in f])
TID = {}; ENTRA = {}; SALE = set(); i = 3; tid = 0
while i < len(f)-1:
    if not (sc[i] < sc[i-1] < sc[i-2] < sc[i-3]) or wd[i] == 4: i += 1; continue
    j = i
    while j < len(f)-1:
        j += 1; TID[f[j]] = tid
        if sc[j] > sc[j-1] or j-i >= 5 or wd[j] == 4: break
    ENTRA[f[i]] = tid; SALE.add(f[j]); tid += 1; i = j
pos = {x: k for k, x in enumerate(f)}
C4 = np.zeros((N, 78)); W4 = np.zeros((N, 78)); HOLD = np.full(N, -1); ENT = np.full(N, -1); FIN = np.zeros(N, bool)
for k, fe in enumerate(fechas):
    fe = pd.Timestamp(fe)
    if fe in ENTRA: ENT[k] = ENTRA[fe]
    if fe in TID and fe in pos and pos[fe] > 0:
        b = g5[fe]; pref = px[pos[fe]-1]; noches = (fe - f[pos[fe]-1]).days
        c, l = b.close.values, b.low.values; ex = b.open.values[77]
        primero = f[pos[fe]-1] in ENTRA and ENTRA[f[pos[fe]-1]] == TID[fe]
        base = -SW*pref*2*noches - (1.5 if primero else 0.0)
        for t in range(78):
            if t < 76: C4[k, t] = (c[t]-pref)*2 + base; W4[k, t] = min(C4[k, t], (l[t]-pref)*2 + base)
            else: C4[k, t] = W4[k, t] = (ex-pref)*2 + base - (1.5 if fe in SALE else 0.0)
        HOLD[k] = TID[fe]; FIN[k] = fe in SALE
ACT = HOLD >= 0; M4 = C4[ACT, -1].mean(); RAMP4 = np.clip(np.arange(78)/77, 0, 1)
print(f'D4 en el simulador: {len(ENTRA)} operaciones, {ACT.sum()} días con posición, ${M4:.2f} por día con posición por MNQ', flush=True)

N4 = 0; QUITA = 0.0; CUR = [-1]
_dia = dia
def dia(k, base, meta, room, pen, relleno=False):
    tiene = N4 > 0 and HOLD[k] >= 0 and HOLD[k] == CUR[0]
    if not tiene:
        r = _dia(k, base, meta, room, pen, relleno)
        if N4 > 0 and ENT[k] >= 0 and not r[1]: CUR[0] = ENT[k]
        elif N4 > 0 and r[1]: CUR[0] = -1
        return r
    no, nr = tam(k, base, relleno); n4 = N4
    ops = (no > 0 and np.any(Co[k] != 0)) or (nr > 0 and np.any(Cr[k] != 0))
    m = no + nr + n4; q = pen*(base if not relleno else (no+nr)/2)*RAMPA*ops
    x4 = n4*(C4[k] - QUITA*M4*RAMP4); y4 = n4*(W4[k] - QUITA*M4*RAMP4)
    c = no*Co[k] + nr*Cr[k] - q + x4; w = no*Wo[k] + nr*Wr[k] - q + y4
    fr = room - max(400.0, 30*2*m); CUR[0] = -1 if FIN[k] else CUR[0]
    if fr <= 0: CUR[0] = -1; return c[0], False, True                  # sin espacio: se cierra D4 a la apertura
    for t in range(78):
        if w[t] <= -room: CUR[0] = -1; return -room, True, True
        if w[t] <= -fr: CUR[0] = -1; return max(-fr - SLIP*2*m, -room), False, True
        if meta is not None and c[t] >= meta: CUR[0] = -1; return c[t], False, True
    if ENT[k] >= 0 and CUR[0] == -1: CUR[0] = ENT[k]                    # sale y vuelve a entrar el mismo día
    return c[-1], False, True

_anio = anio
def anio(s, t1, t2, tf, pen):
    CUR[0] = -1; return _anio(s, t1, t2, tf, pen)

starts = np.arange(0, N - H, 2); mid = fechas[N//2]; h1 = np.array([fechas[s] < mid for s in starts])
print('| Escenario | Variante | Neto 12 m promedio | Mediana | Pierde dinero | Fondeado ≤6 m | Mediana 1.ª / 2.ª mitad |\n|---|---|---|---|---|---|---|')
FILAS = (('Bot solo', 0, 0), ('+ D4 1 MNQ', 1, 0), ('+ D4 1 MNQ, mitad de ventaja', 1, 0.5), ('+ D4 1 MNQ, ventaja cero', 1, 1), ('+ D4 2 MNQ', 2, 0))
for esc, pen in (('realista', 14.0), ('mitad', 19.5)):
    for nom, n4, quita in FILAS:
        N4, QUITA = n4, quita
        Rr = [anio(s, 6, 6, 6, pen) for s in starts]
        v = np.array([r[0] for r in Rr]); fd = np.array([r[1] if r[1] is not None else 9999 for r in Rr])
        print(f'| {esc} | {nom} | ${v.mean():,.0f} | ${np.median(v):,.0f} | {np.mean(v < 0):.0%} | {np.mean(fd <= 126):.0%} | ${np.median(v[h1]):,.0f} / ${np.median(v[~h1]):,.0f} |', flush=True)
