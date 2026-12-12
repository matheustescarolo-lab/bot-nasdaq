"""Sombra de D4 (NO opera): qué habría hecho D4 con los precios y spreads reales de Tickmill (historia_ustec_m5.csv).
Regla (rescate/confirmar3.py, versión estricta, sin fin de semana): 3 cierres de las 15:50 bajistas seguidos → compra a la apertura
de la vela de 15:55; sale el primer día con cierre de las 15:50 alcista, o a los 5 días, o el viernes, a la apertura de las 15:55.
Precios de Tickmill = bid → costo de cada operación = spread real de la vela de entrada. Swap supuesto 6%/360 por noche calendario.
1 MNQ equivalente = $2 por punto. Sombra oficial desde el 2026-12-14; antes, historia de Tickmill (ya vista con Dukascopy)."""
import os, sys, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(AQ, '..', '..'))
USD, SWAP, INICIO = 2.0, 0.06/360, pd.Timestamp('2026-12-14')

def dias(arch):
    d = pd.read_csv(arch, parse_dates=['ny']); out = {}
    for f, g in d.groupby(d.ny.dt.date):
        g = g.sort_values('ny')
        if len(g) == 78 and g.ny.iloc[0].strftime('%H:%M') == '09:30' and g.ny.iloc[-1].strftime('%H:%M') == '15:55':
            out[pd.Timestamp(f)] = g
    return out

def sombra(D):
    f = sorted(D); idx = pd.DatetimeIndex(f); wd = idx.dayofweek
    sc = np.array([D[d].close.iloc[75] for d in f]); px = np.array([D[d].open.iloc[77] for d in f]); spr = np.array([D[d].spread.iloc[77]*0.01 for d in f])
    ops = []; i = 3
    while i < len(f)-1:
        if not (sc[i] < sc[i-1] < sc[i-2] < sc[i-3]) or wd[i] == 4: i += 1; continue
        j = i
        while j < len(f)-1:
            j += 1
            if sc[j] > sc[j-1] or j-i >= 5 or wd[j] == 4: break
        noches = (idx[j]-idx[i]).days
        pnl = (px[j]-px[i])*USD - spr[i]*USD - SWAP*px[i]*USD*noches
        ops.append(dict(entra=idx[i].date(), sale=idx[j].date(), precio_entrada=round(px[i], 2), precio_salida=round(px[j], 2),
                        spread_pts=round(spr[i], 2), noches=noches, pnl_usd_1mnq=round(pnl, 2)))
        i = j
    abierta = None
    if len(f) >= 4 and sc[-1] < sc[-2] < sc[-3] < sc[-4] and wd[-1] != 4 and (not ops or pd.Timestamp(ops[-1]['sale']) < idx[-1]):
        abierta = idx[-1].date()
    return pd.DataFrame(ops), abierta

if __name__ == '__main__':
    D = dias(os.path.join(R, 'historia_ustec_m5.csv')); O, abierta = sombra(D)
    O.to_csv(os.path.join(AQ, 'd4_operaciones.csv'), index=False)
    L = ['# Sombra de D4 (no opera)', '', f'Actualizado con datos de Tickmill hasta {max(D).date()}. Regla y supuestos en `d4_sombra.py`.', '']
    for nom, m in (('Sombra oficial (desde 2026-12-14)', pd.to_datetime(O.entra) >= INICIO if len(O) else []),
                   ('Historia Tickmill 2025-07 → 2026-12-13 (ya vista con Dukascopy: solo control de ejecución)', pd.to_datetime(O.entra) < INICIO if len(O) else [])):
        x = O[m] if len(O) else O
        if len(x):
            t = x.pnl_usd_1mnq.mean()/x.pnl_usd_1mnq.std(ddof=1)*np.sqrt(len(x)) if len(x) > 2 else float('nan')
            L.append(f'- **{nom}:** {len(x)} operaciones · suma ${x.pnl_usd_1mnq.sum():,.0f} · promedio ${x.pnl_usd_1mnq.mean():+.0f} · aciertos {np.mean(x.pnl_usd_1mnq > 0):.0%} · t {t:+.2f} · spread medio {x.spread_pts.mean():.2f} pts · peor ${x.pnl_usd_1mnq.min():,.0f}')
        else:
            L.append(f'- **{nom}:** sin operaciones todavía')
    if abierta: L.append(f'- Señal vigente: el {abierta} habría entrado a las 15:55 (posición abierta en sombra).')
    L += ['', 'Últimas operaciones:', '', O.tail(10).to_markdown(index=False) if len(O) else '(ninguna)']
    open(os.path.join(AQ, 'd4_resumen.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L[:8]))
