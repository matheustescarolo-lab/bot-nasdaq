"""Módulo DAX (ronda 10) — ORB de 15 min en el DAX, SIN conexión a MetaTrader. NO está activado en el bot.
Reglas (las mismas del backtest de investigacion/ronda10, que dio +3.4 bp/día en 2019–26 y +2.8 en 2011–18):
  - Rango: velas de 5 min de 9:00 a 9:10 de Fráncfort (15 min).
  - Entrada: primera ruptura del alto o del bajo desde las 9:15, al precio max(alto, apertura de la vela) (mín. para ventas).
    Si una vela rompe los dos lados, se toma el lado más cercano a su apertura y sale en el stop (cuenta como pérdida).
  - Stop: el otro lado del rango. Break even: cuando la ganancia máxima llega a +0.25% del precio, el stop sube a la entrada.
  - Sacudida: si una vela de 5 min cierra 0.6% en contra de la anterior, sale al cierre de esa vela.
  - Salida: cierre de la sesión (17:30 de Fráncfort; la última vela empieza a las 17:25).
Cada día es un DataFrame de velas de 5 min en hora de Fráncfort con columnas o, h, l, c (índice = apertura de la vela)."""
import datetime as dt
import numpy as np

APERTURA, FIN_RANGO, CIERRE = dt.time(9, 0), dt.time(9, 15), dt.time(17, 30)
BE, SACUDIDA = 0.0025, 0.006
NOCIONAL_POR_6_MNQ = 200_000.0          # dólares de nocional del DAX por cada 6 MNQ base del bot (propuesta, no aprobado)


def sesion(dia):
    return dia[(dia.index.time >= APERTURA) & (dia.index.time < CIERRE)]


def niveles(dia):
    """Alto y bajo de las 3 velas de 9:00 a 9:10. None si faltan."""
    r = dia[(dia.index.time >= APERTURA) & (dia.index.time < FIN_RANGO)]
    return (float(r.h.max()), float(r.l.min())) if len(r) == 3 else None


def simular(dia, costo=0.00008):
    """Resultado del día en fracción del precio (con costo) y detalle. Para backtest y para comparar con lo que hizo el bot."""
    s = sesion(dia); nv = niveles(dia)
    if nv is None or len(s) < 4: return 0.0, {'estado': 'sin datos'}
    hi, lo = nv; o, h, l, c = s.o.values, s.h.values, s.l.values, s.c.values; F = len(c) - 1
    for i in range(3, F + 1):
        up, dn = h[i] > hi, l[i] < lo
        if up and dn:
            lado = 1 if abs(o[i]-hi) <= abs(o[i]-lo) else -1; e = max(hi, o[i]) if lado == 1 else min(lo, o[i])
            return lado*((lo if lado == 1 else hi) - e)/e - costo, {'estado': 'ambos', 'lado': lado, 'entrada': e, 'vela': i}
        if up or dn:
            lado = 1 if up else -1; st = lo if up else hi; e = max(hi, o[i]) if up else min(lo, o[i])
            if (lado == 1 and c[i] <= st) or (lado == -1 and c[i] >= st):
                return lado*(st - e)/e - costo, {'estado': 'stop', 'lado': lado, 'entrada': e, 'vela': i}
            if i > 0 and lado*(c[i]/c[i-1] - 1) < -SACUDIDA:
                return lado*(c[i] - e)/e - costo, {'estado': 'sacudida', 'lado': lado, 'entrada': e, 'vela': i}
            maxp = max(0.0, lado*(c[i] - e)/e)
            for j in range(i + 1, F + 1):
                piso = st
                if maxp >= BE: piso = max(st, e) if lado == 1 else min(st, e)
                if (lado == 1 and l[j] <= piso) or (lado == -1 and h[j] >= piso):
                    x = min(piso, o[j]) if lado == 1 else max(piso, o[j])
                    return lado*(x - e)/e - costo, {'estado': 'be' if piso == e else 'stop', 'lado': lado, 'entrada': e, 'vela': j}
                maxp = max(maxp, lado*((h[j] if lado == 1 else l[j]) - e)/e)
                if lado*(c[j]/c[j-1] - 1) < -SACUDIDA:
                    return lado*(c[j] - e)/e - costo, {'estado': 'sacudida', 'lado': lado, 'entrada': e, 'vela': j}
            return lado*(c[F] - e)/e - costo, {'estado': 'cierre', 'lado': lado, 'entrada': e, 'vela': F, 'vela_entrada': i}
    return 0.0, {'estado': 'sin ruptura'}


def ordenes(dia):
    """Para el bot en vivo, con las velas YA CERRADAS de hoy: qué órdenes pendientes poner o qué stop tener.
    Devuelve dict con 'accion' en: 'esperar_rango', 'pendientes' (compra stop en alto, venta stop en bajo, con su stop),
    'posicion' (lado, stop actual), 'fuera' (ya salió hoy: no volver a entrar)."""
    nv = niveles(dia)
    if nv is None: return {'accion': 'esperar_rango'}
    hi, lo = nv; s = sesion(dia); d = s[s.index.time >= FIN_RANGO]
    if d.empty: return {'accion': 'pendientes', 'compra': hi, 'stop_compra': lo, 'venta': lo, 'stop_venta': hi}
    r, det = simular(dia, 0.0)
    if det['estado'] == 'sin ruptura': return {'accion': 'pendientes', 'compra': hi, 'stop_compra': lo, 'venta': lo, 'stop_venta': hi}
    if det['estado'] == 'cierre' and d.index[-1].time() < dt.time(17, 25):
        lado, e = det['lado'], det['entrada']; i = det['vela_entrada']          # AUDIT_002 A1: desde la vela de ENTRADA (no la última)
        h, l, c = s.h.values, s.l.values, s.c.values
        maxp = max(0.0, lado*(c[i] - e)/e)
        for j in range(i + 1, len(s)): maxp = max(maxp, lado*((h[j] if lado == 1 else l[j]) - e)/e)
        stop = (max(lo, e) if maxp >= BE else lo) if lado == 1 else (min(hi, e) if maxp >= BE else hi)
        return {'accion': 'posicion', 'lado': lado, 'entrada': e, 'stop': stop, 'be': bool(maxp >= BE)}
    return {'accion': 'fuera', 'estado': det['estado']}


def lotes(nocional_usd, precio_dax, eur_usd, valor_punto_lote_eur=1.0, paso=0.01):
    """Lotes de GER40 para un nocional en dólares (FTMO GER40.cash: 1 lote = 1 € por punto, verificar en la plataforma)."""
    x = nocional_usd/(precio_dax*valor_punto_lote_eur*eur_usd)
    return float(np.floor(x/paso)*paso)
