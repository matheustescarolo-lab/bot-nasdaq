"""Ronda 10b — ORB + ruido del bot en 34 acciones del Nasdaq-100 (Dukascopy 2019–26, sesión NY), mismo método del pre-registro:
parámetros elegidos en 2019–2022 sobre el PROMEDIO de las 34 (cartera igual ponderada), prueba en 2023–2026. Costo 0.03% por operación.
Uso: python3 acciones_r10.py <carpeta de acciones>"""
import sys, os, glob, numpy as np, pandas as pd
sys.argv = [sys.argv[0], '.'] + sys.argv[1:]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'multimercado.py')).read().split("if __name__ == '__main__':")[0])
carpeta = sys.argv[2]; COST = 0.03
tabla = {}
for f in sorted(glob.glob(os.path.join(carpeta, '*.csv.gz'))):
    tk = os.path.basename(f).split('ususd')[0]
    x = pd.read_csv(f, parse_dates=['ny']).set_index('ny')[['open', 'high', 'low', 'close']]
    for cm in (1, 2):
        dias, n_esp = sesiones(x, 'NY', 'America/New_York', '09:30', '16:00')
        fch, orbs, rui = series(dias, n_esp, COST*cm)
        for p, v in {**{('orb',) + k: v for k, v in orbs.items()}, **{('ruido', k): v for k, v in rui.items()}}.items():
            tabla.setdefault((cm,) + p, []).append(pd.Series(v, index=fch, name=tk))
    print(tk, len(dias), flush=True)
P = {k: pd.concat(v, axis=1).mean(axis=1) for k, v in tabla.items()}
try: bot = pd.read_csv(os.environ.get('BOT', 'bot_diario_2019_2026.csv'), parse_dates=['fecha']).set_index('fecha').sum(1)
except Exception: bot = None
print('| Estrategia (cartera de 34) | Elegida en 2019–22 | Train bp/día (t) | **Test 2023–26 bp/día (t) · Sharpe** | Costos ×2 | Mediana malla test | Mitades test | Corr. bot | Veredicto |')
print('|---|---|---|---|---|---|---|---|---|')
for fam in ('orb', 'ruido'):
    claves = [k for k in P if k[0] == 1 and k[1] == fam]
    f = P[claves[0]].index; tr = f.year < 2023; te = ~tr; ti = np.where(te)[0]; h1 = np.zeros(len(f), bool); h1[ti[:len(ti)//2]] = True; h2 = te & ~h1
    mejor = max(claves, key=lambda k: st(P[k].values[tr])[2]); a = P[mejor].values
    mtr, ttr, _ = st(a[tr]); mte, tte, sh = st(a[te]); m2 = P[(2,) + mejor[1:]].values[te].mean(); med = np.median([P[k].values[te].mean() for k in claves])
    s = P[mejor][te]; j = s.index.intersection(bot.index) if bot is not None else []
    cb = f'{np.corrcoef(s[j], bot[j])[0,1]:+.2f}' if len(j) > 50 else '—'
    pasa = tte >= 2 and m2 > 0 and med > 0 and a[h1].mean() > 0 and a[h2].mean() > 0
    print(f'| {fam} | {mejor[2:]} | {mtr*1e4:+.2f} ({ttr:+.1f}) | **{mte*1e4:+.2f} ({tte:+.1f}) · {sh:.2f}** | {m2*1e4:+.2f} | {med*1e4:+.2f} | {a[h1].mean()*1e4:+.2f} / {a[h2].mean()*1e4:+.2f} | {cb} | {"✅" if pasa else "❌"} |', flush=True)
