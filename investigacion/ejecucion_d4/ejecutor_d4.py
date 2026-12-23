"""Ejecutor de D4 (3 cierres bajistas → compra a las 15:55; sale en el primer cierre alcista o a los 5 días).
Corre aparte del bot principal, con su propio número mágico. Una sola posición a la vez, siempre larga."""
import json
import math
import os
import time
import datetime as dt
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')
MAGIC = 26104
ESTADO = 'estado_d4.json'
INICIAL = 100_000.0
MAX_DIA = 0.05                     # FTMO: pérdida diaria máxima, 5% del saldo inicial
MAX_TOTAL = 0.10                   # FTMO: pérdida total máxima, 10% del saldo inicial
COLCHON = 0.8                      # nos detenemos al 80% de cada límite
RIESGO_USD = 500.0                 # riesgo por operación
STOP_PCT = 0.02                    # stop de emergencia en el servidor
APALANCAMIENTO = 15                # a propósito más bajo que el de la cuenta: margen prudente


def ahora():
    return dt.datetime.now(tz=NY)


def leer_estado():
    try:
        with open(ESTADO, encoding='utf-8') as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {'saldo_dia': None, 'fecha': None, 'detenido': False, 'dias': 0}


def guardar_estado(e):
    tmp = ESTADO + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump(e, fh)
    os.replace(tmp, ESTADO)


def saldo_del_dia(e, saldo):
    """Saldo con el que empezó el día: la base de la pérdida diaria de FTMO."""
    hoy = ahora().date().isoformat()
    if e['fecha'] != hoy:
        e['fecha'], e['saldo_dia'] = hoy, saldo
        guardar_estado(e)
    return e['saldo_dia']


def puede_operar(mt5, e):
    cta = mt5.account_info()
    if cta is None:
        return False, 'sin datos de la cuenta'
    base = saldo_del_dia(e, cta.balance)
    if e['detenido']:
        return False, 'detenido'
    if cta.equity <= base - INICIAL * MAX_DIA * COLCHON:
        return False, 'freno diario'
    if cta.equity <= INICIAL * (1 - MAX_TOTAL * COLCHON):
        e['detenido'] = True
        guardar_estado(e)
        return False, 'freno total'
    return True, ''


def mi_posicion(mt5, sym):
    for p in mt5.positions_get(symbol=sym) or []:
        if p.magic == MAGIC:
            return p
    return None


def calcular_lotes(info, precio, equity):
    """Lotes para arriesgar RIESGO_USD hasta el stop de emergencia, sin pasar del margen."""
    usd_punto = info.trade_tick_value / info.trade_tick_size
    lotes = RIESGO_USD / (precio * STOP_PCT * usd_punto)
    tope = equity * 0.85 * APALANCAMIENTO / (precio * usd_punto)
    lotes = min(lotes, tope)
    paso = info.volume_step
    return max(info.volume_min, min(info.volume_max, round(math.ceil(lotes / paso) * paso, 2)))


def comprar(mt5, sym, lotes, intentos=3):
    info = mt5.symbol_info(sym)
    for k in range(intentos):
        tick = mt5.symbol_info_tick(sym)
        sl = math.floor(tick.ask * (1 - STOP_PCT) / info.trade_tick_size) * info.trade_tick_size
        r = mt5.order_send({'action': mt5.TRADE_ACTION_DEAL, 'symbol': sym, 'volume': lotes, 'type': mt5.ORDER_TYPE_BUY,
                            'price': tick.ask, 'sl': sl, 'magic': MAGIC, 'deviation': 20,
                            'type_filling': mt5.ORDER_FILLING_IOC, 'comment': 'd4'})
        if r is not None and r.retcode == mt5.TRADE_RETCODE_DONE:
            print(f'compra {lotes} a {r.price}', flush=True)
            return True
        print(f'compra sin confirmar (intento {k + 1}); se reenvía', flush=True)
        time.sleep(2)
    return False


def cerrar(mt5, pos, motivo, e):
    tick = mt5.symbol_info_tick(pos.symbol)
    mt5.order_send({'action': mt5.TRADE_ACTION_DEAL, 'symbol': pos.symbol, 'volume': pos.volume, 'position': pos.ticket,
                    'type': mt5.ORDER_TYPE_SELL, 'price': tick.bid, 'magic': MAGIC, 'deviation': 20,
                    'type_filling': mt5.ORDER_FILLING_IOC, 'comment': motivo[:20]})
    print(f'cerrada {pos.ticket}: {motivo}', flush=True)
    e['dias'] = 0
    guardar_estado(e)


def paso(mt5, sym, cierres):
    """Se llama una vez al día a las 15:55 NY. cierres = cierres de las 15:50 de los últimos días, el de hoy al final."""
    e = leer_estado()
    pos = mi_posicion(mt5, sym)
    ok, motivo = puede_operar(mt5, e)
    if pos is not None:
        if not ok:
            return cerrar(mt5, pos, motivo, e)
        e['dias'] += 1
        guardar_estado(e)
        if cierres[-1] > cierres[-2] or e['dias'] >= 5 or ahora().weekday() == 4:   # viernes: no se queda el fin de semana
            return cerrar(mt5, pos, 'salida', e)
        return None
    if not ok or ahora().weekday() == 4:
        return print(f'no opera: {motivo or "viernes"}', flush=True)
    if cierres[-1] < cierres[-2] < cierres[-3] < cierres[-4]:
        cta, info = mt5.account_info(), mt5.symbol_info(sym)
        return comprar(mt5, sym, calcular_lotes(info, mt5.symbol_info_tick(sym).ask, cta.equity))
    return None
