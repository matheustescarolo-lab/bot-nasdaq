import numpy as np, pandas as pd, math
exec(open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0])
pen = 0.0
d = []
for k in range(N):
    no, nr = tam(k, 1.0, False)
    d.append(no*Co[k, -1] + nr*Cr[k, -1])
d = pd.Series(d, index=pd.DatetimeIndex(fechas))
def st(x, nom):
    x = x.values; n = len(x); m = x.mean(); s = x.std(ddof=1); sh = m/s*np.sqrt(252)
    sk = pd.Series(x).skew(); ku = pd.Series(x).kurt()+3
    act = x[x != 0]; w = act[act > 0]; l = act[act < 0]
    r20 = pd.Series(x).rolling(20).sum().min()
    print(f'{nom}: días {n} · media ${m:.2f} · desv ${s:.1f} · Sharpe {sh:.2f} · sesgo {sk:+.2f} · curtosis {ku:.1f} · días con operación {len(act)} · ganan {len(w)/len(act):.0%} · ganancia media ${w.mean():.0f} · pérdida media ${l.mean():.0f} · profit factor {w.sum()/-l.sum():.2f} · peor día ${x.min():,.0f} · peor 20 días ${r20:,.0f}')
    return m, s, sh, sk, ku, n
r = st(d, 'Bot como lo simula FTMO (1 MNQ base, con capas de tamaño, antes del ajuste realista)')
st(d - 14.0*(d != 0), 'Igual, escenario realista (−$14 por día con operación)')
# Deflated Sharpe (Bailey-López de Prado 2014)
m, s, sh, sk, ku, n = r; srd = sh/np.sqrt(252)
from statistics import NormalDist; Z = NormalDist()
for Ntr, V in ((50, 0.5), (145, 0.5), (250, 0.5), (250, 1.0)):
    v = V/252                                             # varianza del Sharpe diario entre pruebas (supuesto)
    g = 0.5772156649
    sr0 = math.sqrt(v)*((1-g)*Z.inv_cdf(1-1/Ntr) + g*Z.inv_cdf(1-1/(Ntr*math.e)))
    dsr = Z.cdf((srd-sr0)*math.sqrt(n-1)/math.sqrt(1 - sk*srd + (ku-1)/4*srd**2))
    print(f'DSR con {Ntr} pruebas (varianza anual del Sharpe entre pruebas {V}): umbral Sharpe {sr0*np.sqrt(252):.2f} → DSR {dsr:.3f}')
