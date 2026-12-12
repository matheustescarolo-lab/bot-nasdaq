"""Rescate 3 (PREREGISTRO_3.md): C1 estricta con una vela de rezago; D1, D4 y R1–R7 con barras de contado."""
import os, sys, numpy as np, pandas as pd, importlib.util as U
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', 'ronda12')); sys.path.insert(0, AQ)
from ronda12 import dias, ts, R, X, USD, COSTO, SWAP
import rescate as RS
sp = U.spec_from_file_location('conf', os.path.join(AQ, 'confirmar.py')); cf = U.module_from_spec(sp); sp.loader.exec_module(cf)

def c1_estricta(D, escala=1.0, sin_finde=False):
    f = sorted(D); sc = np.array([D[d]['c'][75] for d in f]); px = np.array([D[d]['o'][77] for d in f])*escala
    idx = pd.DatetimeIndex(f); wd = idx.dayofweek; dcal = np.r_[1, np.diff(idx.values).astype('timedelta64[D]').astype(int)]
    n = len(f); pnl = np.zeros(n); i = 3
    while i < n-1:
        if not (sc[i] < sc[i-1] < sc[i-2] < sc[i-3]) or (sin_finde and wd[i] == 4): i += 1; continue
        i0 = j = i
        while j < n-1:
            j += 1; pnl[j] += (px[j]-px[j-1])*USD - SWAP*px[j-1]*USD*dcal[j]
            if sc[j] > sc[j-1] or j-i0 >= 5 or (sin_finde and wd[j] == 4): break
        pnl[j] -= COSTO; i = j
    return pd.Series(pnl, index=idx)

if __name__ == '__main__':
    A = dias(os.path.join(R, 'historia_nas_dukascopy.csv'), 1.0); B = dias(os.path.join(X, 'nsx_m5_2011_2018.csv'), 3.0)
    S = dias(os.path.join(X, 'm5_usa500idxusd.csv'), 1.0); W = dias(os.path.join(X, 'm5_usa30idxusd.csv'), 1.0); S0 = cf.sesiones_spx_ny()
    print('## C1 estricta: señal con cierres de las 15:50, compra a la apertura de la vela de 15:55\n| Muestra | $/día (t) | Sin fin de semana (t) |\n|---|---|---|')
    zs = []
    for nom, D, nueva in (('NQ 2019–26 (original)', A, False), ('NQ 2011–18', B, True), ('S&P 2019–26', S, True), ('Dow 2019–26', W, True), ('S&P 2011–18 (HistData)', S0, True)):
        m = 1.0 if 'NQ' in nom else 13000/np.mean([D[d]['c'][-1] for d in D])
        s = c1_estricta(D, m); f = c1_estricta(D, m, True)
        if nueva: zs.append(ts(s))
        print(f'| {nom} | {s.mean():+.2f} ({ts(s):+.2f}) | {f.mean():+.2f} ({ts(f):+.2f}) |')
    z = sum(zs)/np.sqrt(len(zs)); print(f'Stouffer de las 4 nuevas: {z:+.2f} → {"✅ PASA" if all(v > 0 for v in zs) and z >= 2 else "❌ NO PASA"}')
    # barras de contado
    DD = {}
    for k in RS.SES:
        Ds, n = RS.sesiones(k); f = sorted(Ds)
        DD[RS.DIARIOS[k]] = pd.DataFrame({'o': [Ds[d]['o'][0] for d in f], 'h': [Ds[d]['h'].max() for d in f], 'l': [Ds[d]['l'].min() for d in f], 'c': [Ds[d]['c'][-1] for d in f]}, index=pd.DatetimeIndex(f))
    def d1d4(DF):
        c, h, l = DF.c.values, DF.h.values, DF.l.values; ibs = (c-l)/np.where(h > l, h-l, np.nan)
        return {'D1 IBS<0.2': RS.maquina(DF, lambda i: ibs[i] < 0.2, lambda j, i0: True, 1),
                'D4 3 bajistas': RS.maquina(DF, lambda i: i >= 3 and c[i] < c[i-1] < c[i-2] < c[i-3], lambda j, i0: c[j] > c[j-1], 5)}
    Rr = {m: {**d1d4(DD[m]), **RS.diarias(DD[m])} for m in DD}; ok = []
    for nom in Rr['S&P 500']:
        if RS.resumen(f'{nom} (barra de contado)', pd.DataFrame({m: Rr[m][nom] for m in Rr}), 4): ok.append(nom)
    print(f'\nPasan con barras de contado: {ok}')
