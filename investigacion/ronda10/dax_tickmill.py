"""Segunda fuente del DAX: Tickmill DE40 (jul-2025 → dic-2026) contra HistData en las fechas en común, y spread real en la apertura."""
import sys, os, numpy as np, pandas as pd
aqui = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]
sys.argv = [sys.argv[0], D]; G = {}
exec(open(os.path.join(aqui, 'multimercado.py')).read().split("if __name__ == '__main__':")[0], G)
tk = pd.read_csv(os.path.join(aqui, '..', '..', 'extra', 'de40_m5_tickmill.csv'), parse_dates=['ny']).set_index('ny')
loc = tk.copy(); loc.index = loc.index.tz_localize('America/New_York', ambiguous='NaT', nonexistent='NaT').tz_convert('Europe/Berlin').tz_localize(None); loc = loc[loc.index.notna()]
hm = loc.index.strftime('%H:%M')
pico = (loc.close/loc.open - 1).abs().groupby(hm).mean(); cerca = pico[(pico.index >= '08:00') & (pico.index <= '10:00')]
print('Pico de volatilidad (hora de Fráncfort, 8–10 h):', cerca.idxmax())
sp = loc.spread*0.01                                             # spread en puntos del índice
tab = sp.groupby(hm).median()
print('Spread mediano (puntos): ' + ' · '.join(f'{h} {tab.get(h, np.nan):.2f}' for h in ('08:55', '09:00', '09:05', '09:10', '09:15', '09:20', '09:30', '12:00', '17:25')))
print(f"Spread mediano 9:15–17:25: {sp[(hm >= '09:15') & (hm < '17:30')].median():.2f} pts = {(sp/loc.close)[(hm >= '09:15') & (hm < '17:30')].median()*100:.4f}% del precio (el backtest supone 0.008% ida y vuelta)")
cols = {'open': 'open', 'high': 'high', 'low': 'low', 'close': 'close'}
dt_, _ = G['sesiones'](tk[['open', 'high', 'low', 'close']], 'NY', 'Europe/Berlin', '09:00', '17:30')
x = G['leer']('grxeur'); dh, _ = G['sesiones'](x, 'NY', 'Europe/Berlin', '09:00', '17:30')
rt = pd.Series({d: G['orb'](g, 15, 0.25, 0.008) for d, g in dt_.items()}); rh = pd.Series({d: G['orb'](g, 15, 0.25, 0.008) for d, g in dh.items()})
com = rt.index.intersection(rh.index)
print(f'Días Tickmill {len(rt)} ({rt.index.min().date()} → {rt.index.max().date()}) · en común con HistData {len(com)}')
print(f'Correlación diaria Tickmill vs HistData: {np.corrcoef(rt[com], rh[com])[0,1]:.3f} · mismo signo {np.mean(np.sign(rt[com]) == np.sign(rh[com])):.0%}')
print(f'Fechas en común: Tickmill {rt[com].mean()*1e4:+.2f} bp/día (t {G["st"](rt[com])[1]:+.1f}) · HistData {rh[com].mean()*1e4:+.2f} (t {G["st"](rh[com])[1]:+.1f})')
nuevo = rt[rt.index > rh.index.max()]
print(f'Días solo en Tickmill (después de HistData): {len(nuevo)} · {nuevo.mean()*1e4 if len(nuevo) else 0:+.2f} bp/día')
for y, v in rt.groupby(rt.index.year).mean().items(): print(f'  Tickmill {y}: {v*1e4:+.2f} bp/día')
