import datetime as dt, pandas as pd, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import dax

def dia(precios, inicio='2026-03-02 09:00'):
    idx = pd.date_range(inicio, periods=len(precios), freq='5min')
    o, h, l, c = zip(*precios)
    return pd.DataFrame({'o': o, 'h': h, 'l': l, 'c': c}, index=idx)

def plano(n, p=100.0):
    return [(p, p + 0.05, p - 0.05, p)]*n

def test_rango_y_sin_ruptura():
    d = dia([(100, 101, 99, 100)]*3 + plano(99))
    assert dax.niveles(d) == (101, 99)
    r, det = dax.simular(d, 0.0); assert r == 0.0 and det['estado'] == 'sin ruptura'
    assert dax.ordenes(d)['accion'] == 'pendientes'

def test_compra_al_cierre():
    v = [(100, 101, 99, 100)]*3 + [(100.5, 101.5, 100.4, 101.4)] + [(101.4, 101.8, 101.3, 101.7)]*98
    r, det = dax.simular(dia(v), 0.0)
    assert det['lado'] == 1 and det['estado'] == 'cierre' and abs(r - (101.7 - 101)/101) < 1e-12

def test_break_even():
    v = [(100, 101, 99, 100)]*3 + [(100.9, 101.4, 100.9, 101.3)] + [(101.3, 101.4, 100.8, 100.9)] + plano(97)
    r, det = dax.simular(dia(v), 0.0)
    assert det['estado'] == 'be' and abs(r) < 1e-12           # tocó +0.25% (101.2525) y regresó a la entrada

def test_stop_y_ambos():
    v = [(100, 101, 99, 100)]*3 + [(100.9, 101.2, 100.9, 101.1)] + [(101.1, 101.1, 98.8, 99.0)] + plano(97)
    r, det = dax.simular(dia(v), 0.0); assert det['estado'] == 'stop' and abs(r - (99 - 101)/101) < 1e-12
    v2 = [(100, 101, 99, 100)]*3 + [(100.8, 101.5, 98.5, 100.0)] + plano(98)
    r2, det2 = dax.simular(dia(v2), 0.0); assert det2['estado'] == 'ambos' and r2 < 0

def test_sacudida():
    v = [(100, 101, 99, 100)]*3 + [(100.9, 101.3, 100.9, 101.2)] + [(101.2, 101.2, 100.5, 100.55)] + plano(97)
    r, det = dax.simular(dia(v), 0.0); assert det['estado'] == 'sacudida'

def test_lotes():
    assert dax.lotes(200_000, 24_000, 1.08) == round(np.floor(200_000/(24_000*1.08)/0.01)*0.01, 2)

def test_ordenes_be_no_cuenta_mechas_antes_de_entrar():
    # AUDIT_001 A1: una mecha de +0.4% ANTES de la ruptura no debe activar el BE de la posición
    v = [(100, 101, 99, 100)]*3 + [(100, 100.9, 99.2, 100.5)] + [(100.5, 101.05, 100.4, 101.02)] + [(101.02, 101.1, 101.0, 101.05)]*3
    o = dax.ordenes(dia(v))
    assert o['accion'] == 'posicion' and o['lado'] == 1 and o['be'] is False and o['stop'] == 99
    v2 = v + [(101.05, 101.4, 101.0, 101.3)]                        # ahora sí sube +0.25% desde la entrada (101)
    o2 = dax.ordenes(dia(v2)); assert o2['be'] is True and o2['stop'] == 101

def test_ordenes_be_se_mantiene_si_el_precio_regresa():
    # AUDIT_002 A1: la vela i+2 alcanza +0.25% y la i+4 regresa por debajo: el stop debe quedarse en la entrada
    v = [(100, 101, 99, 100)]*3 + [(100.9, 101.1, 100.9, 101.05)] + [(101.05, 101.1, 101.0, 101.08)] \
        + [(101.08, 101.4, 101.05, 101.3)] + [(101.3, 101.32, 101.1, 101.15)] + [(101.15, 101.2, 101.02, 101.05)]
    o = dax.ordenes(dia(v)); assert o['accion'] == 'posicion' and o['be'] is True and o['stop'] == 101
