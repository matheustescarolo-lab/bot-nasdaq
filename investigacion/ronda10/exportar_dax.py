"""Ronda 10 — segunda fuente del DAX: baja toda la historia de 5 min de DE40/GER40 que dé el servidor de Tickmill (24 h, hora NY)
a extra/de40_m5_tickmill.csv, con el spread de cada vela. No opera. Lo usa el flujo «Exportar DAX» (exportar_dax.yml)."""
import os, sys, datetime as dt
sys.path.insert(0, os.getcwd())
import pandas as pd
import MetaTrader5 as mt5
import bot_nasdaq as b

if not b.iniciar() or mt5.account_info() is None:
    print(f'No pude conectar ({mt5.last_error()})'); sys.exit(1)
b.calcular_desfase(b.buscar_simbolo())                       # el desfase del servidor se mide con el Nasdaq, como en el bot
sym = None
for n in ('DE40', 'GER40', 'DE40.cash', 'GER40.cash', 'DAX40', 'GER30', 'DE30'):
    if mt5.symbol_info(n) is not None and mt5.symbol_select(n, True): sym = n; break
if sym is None:
    nombres = [s.name for s in (mt5.symbols_get() or []) if any(k in s.name.upper() for k in ('DE', 'GER', 'DAX'))]
    print(f'::warning::No encontré el DAX. Parecidos: {nombres[:30]}'); mt5.shutdown(); sys.exit(1)
fin = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=1)
partes, desde = [], dt.datetime(2015, 1, 1, tzinfo=dt.timezone.utc)
while desde < fin:
    hasta = min(desde + dt.timedelta(days=90), fin)
    r = mt5.copy_rates_range(sym, mt5.TIMEFRAME_M5, desde, hasta)
    if r is not None and len(r): partes.append(pd.DataFrame(r))
    desde = hasta
if not partes:
    print('::warning::El servidor no devolvió velas del DAX'); mt5.shutdown(); sys.exit(1)
df = pd.concat(partes).drop_duplicates('time').sort_values('time')
df['ny'] = [b.a_ny(t) for t in df['time']]
info = mt5.symbol_info(sym)
out = df[['ny', 'open', 'high', 'low', 'close', 'tick_volume', 'spread']]
os.makedirs('extra', exist_ok=True); out.to_csv('extra/de40_m5_tickmill.csv', index=False)
print(f'::warning::{sym}: {len(out)} velas · {out.ny.iloc[0]} → {out.ny.iloc[-1]} · punto {info.point} · dígitos {info.digits} · contrato {info.trade_contract_size}')
mt5.shutdown()
