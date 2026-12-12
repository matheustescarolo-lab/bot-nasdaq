"""D4 estricta (confirmar3.c1_estricta), sin fin de semana: peor operación, peor racha, stop duro y correlación con el bot.
El stop se revisa vela a vela (5 min) desde la entrada (15:55) y se marca el hueco: si abre por debajo del stop, sale a la apertura.
Los niveles de stop se fijan aquí antes de correr (1.5%, 2%, 3%, 4%) como control de riesgo, no para elegir ventaja."""
import os, sys, numpy as np, pandas as pd, importlib.util as U
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda12'))
from ronda12 import dias, ts, R, X, USD, COSTO, SWAP, cargar, serie, here
def operaciones(D, stop=None):
    f = sorted(D); sc = np.array([D[d]['c'][75] for d in f]); idx = pd.DatetimeIndex(f); wd = idx.dayofweek
    dcal = np.r_[1, np.diff(idx.values).astype('timedelta64[D]').astype(int)]; n = len(f); pnl = np.zeros(n); ops = []; i = 3
    while i < n-1:
        if not (sc[i] < sc[i-1] < sc[i-2] < sc[i-3]) or wd[i] == 4: i += 1; continue
        e = D[f[i]]['o'][77]; nivel = e*(1-stop) if stop else -1; j = i; prev = e; sal = None
        while j < n-1:
            j += 1; g = D[f[j]]; dia = 0.0
            barras = list(range(0, 78))                     # día siguiente completo hasta la salida a las 15:55
            if stop:
                for u in barras:
                    if u == 77: break
                    if g['l'][u] <= nivel: sal = min(nivel, g['o'][u]); break
            if sal is not None:
                pnl[j] += (sal-prev)*USD - SWAP*prev*USD*dcal[j]; break
            px = g['o'][77]; pnl[j] += (px-prev)*USD - SWAP*prev*USD*dcal[j]; prev = px
            if sc[j] > sc[j-1] or j-i >= 5 or wd[j] == 4: break
        pnl[j] -= COSTO; ops.append((f[i], f[j], pnl[i+1:j+1].sum())); i = j
    return pd.Series(pnl, index=idx), pd.DataFrame(ops, columns=['entra', 'sale', 'pnl'])
if __name__ == '__main__':
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); B = dias(os.path.join(X, 'nsx_m5_2011_2018.csv'), 3.0)
    GA = cargar(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); oA, rA = serie(GA); os.chdir(here); bot = oA+rA
    print('| Stop duro | NQ 2019–26 $/día (t) | NQ 2011–18 $/día (t) | Peor operación 2019–26 | Peor racha (máx. caída) 2019–26 | Salidas por stop |\n|---|---|---|---|---|---|')
    for st in (None, 0.015, 0.02, 0.03, 0.04):
        s, o = operaciones(A, st); sb, _ = operaciones(B, st); cum = s.cumsum(); dd = (cum - cum.cummax()).min()
        print(f'| {"sin stop" if st is None else f"{st:.1%}"} | {s.mean():+.2f} ({ts(s):+.2f}) | {sb.mean():+.2f} ({ts(sb):+.2f}) | {o.pnl.min():,.0f} ({o.loc[o.pnl.idxmin(), "entra"]:%d-%b-%Y}) | {dd:,.0f} | {"—" if st is None else int((o.pnl < -st*15000*USD*0.8).sum())} |')
    s, o = operaciones(A)
    print('\nPeores 5 operaciones (sin stop, 2019–26, $ por MNQ):'); print(o.nsmallest(5, 'pnl').to_string(index=False))
    for per in ('2020-02-15', '2022-01-01'):
        m = (o.entra >= per) & (o.entra < pd.Timestamp(per) + pd.Timedelta(days=180))
        print(f'Semestre desde {per}: {m.sum()} operaciones, suma ${o[m].pnl.sum():,.0f}, peor ${o[m].pnl.min():,.0f}')
    df = pd.concat([s.rename('d4'), bot.rename('bot')], axis=1).fillna(0); amb = (df.d4 != 0) & (df.bot != 0)
    print(f'\nCorrelación diaria D4 (sin fin de semana) vs bot: todos los días {df.corr().iloc[0,1]:+.2f}; días en que ambos tienen P&L {df[amb].corr().iloc[0,1]:+.2f} (n={amb.sum()})')
    print(f'Sharpe bot {df.bot.mean()/df.bot.std()*np.sqrt(252):.2f} → bot + D4 (1 MNQ) {(df.bot+df.d4).mean()/(df.bot+df.d4).std()*np.sqrt(252):.2f}')
