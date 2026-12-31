"""Pruebas unitarias sin necesidad de MetaTrader 5 (corren en Linux/Windows en cada push)."""
import datetime as dt
import json
import os
import re
import sys
import csv, types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd

# Mock de MetaTrader5 para poder importar bot_nasdaq en Linux/CI sin terminal instalado
if 'MetaTrader5' not in sys.modules:
    mt5_mock = types.ModuleType('MetaTrader5')
    mt5_mock.ORDER_FILLING_FOK = 0
    mt5_mock.ORDER_FILLING_IOC = 1
    mt5_mock.ORDER_FILLING_RETURN = 2
    mt5_mock.ORDER_TYPE_BUY = 0
    mt5_mock.ORDER_TYPE_SELL = 1
    mt5_mock.ORDER_TYPE_BUY_STOP = 4
    mt5_mock.ORDER_TYPE_SELL_STOP = 5
    mt5_mock.ORDER_TIME_GTC = 0
    mt5_mock.ORDER_TIME_DAY = 1
    mt5_mock.TRADE_ACTION_DEAL = 1
    mt5_mock.TRADE_ACTION_PENDING = 5
    mt5_mock.TRADE_ACTION_SLTP = 6
    mt5_mock.TRADE_ACTION_REMOVE = 8
    mt5_mock.TRADE_ACTION_MODIFY = 7
    mt5_mock.TRADE_RETCODE_DONE = 10009
    mt5_mock.POSITION_TYPE_BUY = 0
    mt5_mock.POSITION_TYPE_SELL = 1
    mt5_mock.DEAL_ENTRY_IN = 0
    mt5_mock.DEAL_ENTRY_OUT = 1
    mt5_mock.DEAL_REASON_SL = 4
    mt5_mock.DEAL_REASON_TP = 5
    mt5_mock.DEAL_REASON_SO = 6
    mt5_mock.DEAL_TYPE_BUY = 0
    mt5_mock.DEAL_TYPE_SELL = 1
    mt5_mock.ACCOUNT_TRADE_MODE_DEMO = 0
    sys.modules['MetaTrader5'] = mt5_mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import estrategias
import contexto
import bot_nasdaq


class TestEstrategias(unittest.TestCase):
    def _dia(self, fecha, precios, vol=100):
        idx = pd.date_range(f'{fecha} 09:30', periods=len(precios), freq='5min')
        return pd.DataFrame({
            'o': [p[0] for p in precios],
            'h': [p[1] for p in precios],
            'l': [p[2] for p in precios],
            'c': [p[3] for p in precios],
            'v': [vol] * len(precios),
        }, index=idx)

    def test_piso_usd(self):
        self.assertIsNone(estrategias.piso_usd('orb', 149.9))
        self.assertEqual(estrategias.piso_usd('orb', 150.0), 0.0)
        self.assertIsNone(estrategias.piso_usd('ruido', 199.9))
        self.assertEqual(estrategias.piso_usd('ruido', 200.0), 100.0)
        self.assertEqual(estrategias.piso_usd('ruido', 299.0), 100.0)
        self.assertEqual(estrategias.piso_usd('ruido', 300.0), 200.0)
        self.assertEqual(estrategias.piso_usd('ruido', 407.0), 300.0)

    def test_modelo_orb_breakout_y_stop(self):
        # 6 velas ORB: hi=110, lo=100
        velas = [(105, 110, 100, 105)] * 6
        # Vela 10:00 rompe arriba (112) sin tocar stop
        velas.append((105, 112, 104, 111))
        df = self._dia('2026-11-20', velas)
        hi, lo = estrategias.niveles_orb(df)
        self.assertEqual((hi, lo), (110.0, 100.0))
        self.assertEqual(estrategias.modelo_orb(df, hi, lo), (1, 'activo'))
        # Siguiente vela toca stop (99)
        velas.append((111, 111, 99, 100))
        df2 = self._dia('2026-11-20', velas)
        self.assertEqual(estrategias.modelo_orb(df2, hi, lo), (1, 'stop'))

    def test_modelo_ruido_volumen_cero_no_rompe_vwap(self):
        previos = [self._dia(f'2026-11-{d:02d}', [(100, 101, 99, 100)] * 78) for d in range(1, 16)]
        hoy = self._dia('2026-11-20', [(100, 100.5, 99.5, 100)] * 12, vol=0)
        pos, info, _ = estrategias.modelo_ruido(hoy, previos, 100.0, dt.datetime(2026, 11, 20, 10, 35))
        self.assertEqual(pos, 0)
        self.assertIn('VWAP 100.00', info)


class TestContexto(unittest.TestCase):
    def test_palabras_mercado_sin_falsos_positivos(self):
        post_deportes = "Congratulations to Anderson University! She was awarded Tournament MVP."
        self.assertIsNone(contexto.PALABRAS_MERCADO.search(post_deportes))
        post_aranceles = "New tariffs on China semiconductors announced today."
        self.assertIsNotNone(contexto.PALABRAS_MERCADO.search(post_aranceles))
        post_fed = "Powell and the Fed keep interest rates steady."
        self.assertIsNotNone(contexto.PALABRAS_MERCADO.search(post_fed))
        post_palabra_parcial = "Great corporate strategy and ideal software syntax!"
        self.assertIsNone(contexto.PALABRAS_MERCADO.search(post_palabra_parcial))


class TestBotLogica(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path('/tmp/test_bot_nasdaq_unit')
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self._orig_estado = bot_nasdaq.ESTADO
        self._orig_bit = bot_nasdaq.BITACORA
        bot_nasdaq._AVISO_MARGEN.clear(); bot_nasdaq._SALIDA_PROT.clear(); bot_nasdaq._SACUDIDA_VISTA.clear()
        for f in ('positions_get', 'orders_get', 'history_deals_get'):          # AUDIT_011 A2: cada prueba parte de MT5 vacío
            setattr(bot_nasdaq.mt5, f, MagicMock(return_value=[]))
        bot_nasdaq.ESTADO = str(self.tmp_dir / 'estado_test.json')
        bot_nasdaq.BITACORA = str(self.tmp_dir / 'bitacora_test.csv')
        for p in (bot_nasdaq.ESTADO, bot_nasdaq.BITACORA):
            if Path(p).exists():
                Path(p).unlink()

    def tearDown(self):
        bot_nasdaq.ESTADO = self._orig_estado
        bot_nasdaq.BITACORA = self._orig_bit

    def test_guardar_estado_atomico(self):
        bot_nasdaq.guardar_estado({'ok': 123})
        self.assertEqual(bot_nasdaq.leer_estado(), {'ok': 123})
        self.assertFalse(Path(bot_nasdaq.ESTADO + '.tmp').exists())

    def test_ftmo_cierre_no_suma_dia_sin_operaciones(self):
        bot_nasdaq.guardar_estado({
            'ftmo': {'fase': 1, 'inicio': '2026-11-19', 'base': 100000.0, 'cierre_prev': 100000.0,
                     'dias': 1, 'listo': False, 'login': 999, 'etapa': 'reto'},
            'dia': {'fecha': '2026-11-20', 'quemado': False}
        })
        bot_nasdaq.FTMO_INICIAL = 100000.0
        bot_nasdaq.ETAPA = 'reto'
        bot_nasdaq.ftmo_cierre(100000.0, dt.date(2026, 11, 20), opero=False)
        est = bot_nasdaq.leer_estado()
        self.assertEqual(est['ftmo']['dias'], 1)
        bot_nasdaq.ftmo_cierre(101000.0, dt.date(2026, 11, 21), opero=True)
        est2 = bot_nasdaq.leer_estado()
        self.assertEqual(est2['ftmo']['dias'], 2)

    def test_hubo_operaciones_error_devuelve_false(self):
        bot_nasdaq.mt5.history_deals_get = MagicMock(side_effect=RuntimeError('desconectado'))
        # Sin entradas en bitacora -> debe devolver False (antes devolvia True!)
        self.assertFalse(bot_nasdaq.hubo_operaciones(dt.date(2026, 11, 20)))

    def test_sincronizar_repone_orden_pendiente_faltante(self):
        # Si ya existe BUY_STOP pero falta SELL_STOP, debe poner SOLO la SELL_STOP
        bot_nasdaq.DESFASE = 7 * 3600
        bot_nasdaq.CONTEXTO = {}
        idx = pd.date_range('2026-11-20 09:30', periods=7, freq='5min')
        df = pd.DataFrame({'o': [105]*7, 'h': [110]*6 + [107], 'l': [100]*6 + [103], 'c': [105]*7, 'v': [100]*7}, index=idx)
        prev = pd.DataFrame({'o': [105]*78, 'h': [110]*78, 'l': [100]*78, 'c': [105]*78, 'v': [100]*78},
                            index=pd.date_range('2026-11-19 09:30', periods=78, freq='5min'))
        full_df = pd.concat([prev, df])

        buy_order = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_BUY_STOP, ticket=1)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[buy_order])
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=types.SimpleNamespace(point=0.01, digits=2, trade_stops_level=10))
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(ask=105.5, bid=105.0))
        enviadas = []
        orig_poner = bot_nasdaq.poner_pendiente
        bot_nasdaq.poner_pendiente = lambda sym, clave, lado, *a, **kw: enviadas.append(lado) or True
        try:
            bot_nasdaq.sincronizar('USTEC', full_df, dt.date(2026, 11, 20), dt.datetime(2026, 11, 20, 10, 5), {'orb': 2.0, 'ruido': 2.0})
        finally:
            bot_nasdaq.poner_pendiente = orig_poner
        self.assertEqual(enviadas, [-1])

    def test_sin_aperturas_solo_ftmo_en_visperas(self):
        orig = bot_nasdaq.CUENTA; self.addCleanup(setattr, bot_nasdaq, 'CUENTA', orig)
        f, h = bot_nasdaq.sin_aperturas, dt.time
        bot_nasdaq.CUENTA = 'ftmo'
        self.assertTrue(f(dt.date(2027, 1, 8), h(14, 0))); self.assertTrue(f(dt.date(2027, 1, 8), h(15, 30)))      # viernes
        self.assertFalse(f(dt.date(2027, 1, 8), h(13, 59, 59)))                                                    # antes del corte
        self.assertFalse(f(dt.date(2027, 1, 4), h(15, 30)))                                                        # lunes normal
        self.assertTrue(f(dt.date(2027, 3, 25), h(14, 30)))                                                        # jueves, víspera de Viernes Santo
        bot_nasdaq.CUENTA = 'tickmill'
        self.assertFalse(f(dt.date(2027, 1, 8), h(15, 30)))                                                        # el clon sigue igual

    def _viernes_tarde(self, cuenta, hora, posicion=None):
        """Corre sincronizar un viernes con el precio rompiendo arriba el rango y la zona de ruido. Devuelve (abiertas, puestas, canceladas, cerradas)."""
        orig = {k: getattr(bot_nasdaq, k) for k in ('CUENTA', 'DESFASE', 'CONTEXTO', 'abrir', 'poner_pendiente', 'cancelar_pendientes', 'cerrar', 'modelo_ruido', '_terminal_ok')}
        self.addCleanup(lambda: [setattr(bot_nasdaq, k, v) for k, v in orig.items()])
        n = int((dt.datetime(2027, 1, 8, *hora) - dt.datetime(2027, 1, 8, 9, 30)).total_seconds() // 300) + 1
        def dia(f, k): return pd.DataFrame({'o': [105.0]*k, 'h': [110.0]*k, 'l': [100.0]*k, 'c': [105.0]*k, 'v': [100]*k},
                                           index=pd.date_range(f'{f} 09:30', periods=k, freq='5min'))
        df = pd.concat([dia('2027-01-06', 78), dia('2027-01-07', 78), dia('2027-01-08', n)])          # rango intacto: «esperando»
        bot_nasdaq.CUENTA, bot_nasdaq.DESFASE, bot_nasdaq.CONTEXTO, bot_nasdaq._terminal_ok = cuenta, 7*3600, {}, lambda: True
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[posicion] if posicion else [])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=types.SimpleNamespace(point=0.01, digits=2, trade_stops_level=0))
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(ask=105.5, bid=105.0))
        ab, pu, ca, ce = [], [], [], []
        bot_nasdaq.abrir = lambda sym, clave, *a, **k: ab.append(clave)
        bot_nasdaq.poner_pendiente = lambda sym, clave, lado, *a, **k: pu.append(lado) or True
        bot_nasdaq.cancelar_pendientes = lambda sym, clave, motivo: ca.append(clave)
        bot_nasdaq.cerrar = lambda sym, clave, motivo: ce.append(clave) or True
        bot_nasdaq.modelo_ruido = lambda *a: (1, 'x', dt.datetime(2027, 1, 8, *hora))
        bot_nasdaq.sincronizar('X', df, dt.date(2027, 1, 8), dt.datetime(2027, 1, 8, *hora), {'orb': 6.0, 'ruido': 6.0})
        return ab, pu, ca, ce

    def test_viernes_tarde_no_abre_pero_administra(self):
        self.assertEqual(self._viernes_tarde('ftmo', (13, 55))[:2], (['ruido'], [1, -1]))                # antes del corte: igual que siempre
        ab, pu, ca, ce = self._viernes_tarde('ftmo', (15, 30))
        self.assertEqual((ab, pu, ca, ce), ([], [], ['orb', 'ruido'], []))                              # no abre y cancela pendientes
        self.assertEqual(self._viernes_tarde('tickmill', (15, 30))[0], ['ruido'])                        # el clon no cambia
        corta = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=bot_nasdaq.mt5.POSITION_TYPE_SELL, ticket=9, volume=6.0,
                                      price_open=104.0, sl=120.0, tp=0.0, time=0)
        ab, pu, ca, ce = self._viernes_tarde('ftmo', (15, 30), corta)
        self.assertEqual((ab, ce), ([], ['ruido']))                                                      # cierra la contraria y no voltea

    def test_activo_no_duplica_si_la_pendiente_se_lleno_al_cancelar(self):
        # El precio rompió el rango (modelo «activo») con una BUY STOP todavía viva: el bot la cancela, pero si en ese
        # instante se llenó (ya hay posición), NO debe entrar otra vez a mercado.
        bot_nasdaq.DESFASE = 7 * 3600
        bot_nasdaq.CONTEXTO = {}
        idx = pd.date_range('2026-11-20 09:30', periods=7, freq='5min')
        df = pd.DataFrame({'o': [105]*7, 'h': [110]*6 + [111], 'l': [100]*6 + [104], 'c': [105]*6 + [110.5], 'v': [100]*7}, index=idx)
        prev = pd.DataFrame({'o': [105]*78, 'h': [110]*78, 'l': [100]*78, 'c': [105]*78, 'v': [100]*78},
                            index=pd.date_range('2026-11-19 09:30', periods=78, freq='5min'))
        full_df = pd.concat([prev, df])
        buy_order = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_BUY_STOP, ticket=1,
                                          volume_current=2.0, price_open=110.01)
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.POSITION_TYPE_BUY, ticket=9, volume=2.0,
                                    price_open=110.01, sl=100.0, tp=0.0, time=0)
        llamadas = {'n': 0}
        def posiciones(**kw):
            llamadas['n'] += 1
            return [] if llamadas['n'] <= 2 else [pos]       # vacío al principio (guardia de MT5 y posicion); lleno después de cancelar
        bot_nasdaq.mt5.positions_get = MagicMock(side_effect=posiciones)
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[buy_order])
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[])
        abiertas = []
        orig = (bot_nasdaq.cancelar_pendientes, bot_nasdaq.abrir)
        canceladas = []
        bot_nasdaq.cancelar_pendientes = lambda *a, **k: canceladas.append(a[2] if len(a) > 2 else '')
        bot_nasdaq.abrir = lambda *a, **k: abiertas.append(a)
        try:
            bot_nasdaq.sincronizar('USTEC', full_df, dt.date(2026, 11, 20), dt.datetime(2026, 11, 20, 10, 6), {'orb': 2.0, 'ruido': 2.0})
        finally:
            bot_nasdaq.cancelar_pendientes, bot_nasdaq.abrir = orig
        self.assertEqual(abiertas, [])
        self.assertTrue(canceladas and "entra a mercado" in canceladas[0])   # sí pasó por la rama «activo»

    def test_ftmo_listo_revierte_si_baja_de_meta(self):
        bot_nasdaq.FTMO_INICIAL = 100000.0
        orig_etapa = bot_nasdaq.ETAPA
        bot_nasdaq.ETAPA = 'fase1'
        try:
            bot_nasdaq.guardar_estado({'ftmo': {'fase': 1, 'inicio': '2026-11-19', 'base': 100000.0, 'cierre_prev': 100000.0,
                                                'dias': 1, 'listo': False, 'login': 999, 'etapa': 'fase1'}})
            bot_nasdaq.ftmo_cierre(110050.0, dt.date(2026, 11, 23), opero=True)
            f = bot_nasdaq.leer_estado()['ftmo']
            self.assertTrue(f['listo']); self.assertEqual(f['dias'], 2); self.assertFalse(f.get('aprobada'))
            bot_nasdaq.ftmo_cierre(109650.0, dt.date(2026, 11, 24), opero=True)
            f = bot_nasdaq.leer_estado()['ftmo']
            self.assertFalse(f['listo']); self.assertEqual(f['dias'], 3)
            bot_nasdaq.ftmo_cierre(109750.0, dt.date(2026, 11, 25), opero=True)
            f = bot_nasdaq.leer_estado()['ftmo']
            self.assertEqual(f['dias'], 4); self.assertFalse(f['listo']); self.assertFalse(f.get('aprobada'))
            bot_nasdaq.ftmo_cierre(110050.0, dt.date(2026, 11, 27), opero=True)
            f = bot_nasdaq.leer_estado()['ftmo']
            self.assertTrue(f['listo']); self.assertEqual(f['dias'], 5); self.assertTrue(f.get('aprobada'))
        finally:
            bot_nasdaq.ETAPA = orig_etapa

    def _margen(self, margin_free, m1, equity=100000.0, ordenes=(), posiciones=(), modo='lucid'):
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(margin_free=margin_free, equity=equity))
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=types.SimpleNamespace(
            volume_step=0.01, volume_min=0.01, trade_tick_value=0.01, trade_tick_size=0.01))   # 1 lote = US$1 por punto
        bot_nasdaq.mt5.order_calc_margin = MagicMock(return_value=m1)
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=list(ordenes))
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=list(posiciones))
        self._modo = bot_nasdaq.MODO
        bot_nasdaq.MODO = modo
        self.addCleanup(setattr, bot_nasdaq, 'MODO', self._modo)

    def test_lotes_por_margen_sobrado_no_recorta(self):
        self._margen(100000, 1800)
        self.assertEqual(bot_nasdaq.lotes_por_margen('USTEC', 1, 24.0, 27000.0, 'orb'), 24.0)

    def test_lotes_por_margen_recorta_en_drawdown(self):
        self._margen(47800, 1800)
        self.assertAlmostEqual(bot_nasdaq.lotes_por_margen('USTEC', 1, 24.0, 27000.0, 'orb'), 22.57)

    def test_lotes_por_margen_insuficiente_devuelve_cero(self):
        self._margen(10, 1800)
        self.assertEqual(bot_nasdaq.lotes_por_margen('USTEC', -1, 12.0, 27000.0, 'ruido'), 0.0)

    def test_lotes_por_margen_emula_ftmo_swing_en_tickmill(self):
        # Tickmill (1:100) sí tendría margen, pero FTMO Swing (1:15) sobre la cuenta virtual de 100K en −2,000 no:
        # 27,000 × $1 / 15 = $1,800 por lote; (98,000 × 0.85) / 1,800 = 46.27 lotes
        bot_nasdaq.guardar_estado({'ftmo': {'fase': 1, 'base': 48491.10}})
        self._margen(40000, 270, equity=46491.10, modo='ftmo')
        self.assertAlmostEqual(bot_nasdaq.lotes_por_margen('USTEC', 1, 48.0, 27000.0, 'ruido'), 46.27)
        self.assertEqual(bot_nasdaq.lotes_por_margen('USTEC', 1, 24.0, 27000.0, 'ruido'), 24.0)

    def test_lotes_por_margen_aparta_pendientes_de_la_otra_estrategia(self):
        # Pendientes del rango (24 lotes por lado; solo una se llena) apartan 24 × 1,800 = 43,200 del margen de la zona de ruido
        orb = [types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], volume_current=24.0) for _ in range(2)]
        self._margen(100000, 1800, ordenes=orb)
        self.assertAlmostEqual(bot_nasdaq.lotes_por_margen('USTEC', 1, 30.0, 27000.0, 'ruido'), 26.82)
        self.assertEqual(bot_nasdaq.lotes_por_margen('USTEC', 1, 24.0, 27000.0, 'ruido'), 24.0)

    def test_tope_stop_acerca_el_stop_si_pasa_de_4500(self):
        # 12 lotes de $1/punto (6 MNQ): $4,500 = 375 puntos. Rango de 600 pts -> el stop sube a entrada − 375
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=types.SimpleNamespace(
            trade_tick_value=0.01, trade_tick_size=0.01, digits=2))
        orig = bot_nasdaq.TOPE_POSICION_USD
        bot_nasdaq.TOPE_POSICION_USD = 4500.0
        try:
            self.assertEqual(bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26400.0), (26625.0, True))
            self.assertEqual(bot_nasdaq.tope_stop('USTEC', -1, 12.0, 27000.0, 27600.0), (27375.0, True))
            # stop ya más cerca que el tope: no se toca
            self.assertEqual(bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26800.0), (26800.0, False))
            # modo sin tope (Lucid): no se toca
            bot_nasdaq.TOPE_POSICION_USD = None
            self.assertEqual(bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26400.0), (26400.0, False))
        finally:
            bot_nasdaq.TOPE_POSICION_USD = orig

    def test_pendiente_sale_con_stop_de_seguridad(self):
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=types.SimpleNamespace(
            trade_tick_value=0.01, trade_tick_size=0.01, digits=2, point=0.01, volume_step=0.01, volume_min=0.01, trade_stops_level=0))
        bot_nasdaq.mt5.account_info = MagicMock(return_value=None)       # sin datos de margen: no recorta
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        orig = bot_nasdaq.TOPE_POSICION_USD
        bot_nasdaq.TOPE_POSICION_USD = 4500.0
        try:
            self.assertTrue(bot_nasdaq.poner_pendiente('USTEC', 'orb', -1, 12.0, 26999.99, 27600.0, 'prueba'))
        finally:
            bot_nasdaq.TOPE_POSICION_USD = orig
        self.assertEqual(enviadas[0]['sl'], 27374.99)

    # ===== AUDIT_005 =====
    def _info(self, **kw):
        base = dict(trade_tick_value=0.01, trade_tick_size=0.01, digits=2, point=0.01, volume_step=0.01, volume_min=0.01,
                    trade_stops_level=0)
        base.update(kw)
        return types.SimpleNamespace(**base)

    def _con_tope(self, usd=4500.0):
        orig = bot_nasdaq.TOPE_POSICION_USD
        bot_nasdaq.TOPE_POSICION_USD = usd
        self.addCleanup(setattr, bot_nasdaq, 'TOPE_POSICION_USD', orig)

    def test_enviar_no_abre_sin_stop_valido(self):
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info(trade_stops_level=100))   # 1 punto mínimo
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=100.0, ask=100.5))
        bot_nasdaq.mt5.order_send = MagicMock(return_value=types.SimpleNamespace(retcode=10009, price=100.5))
        self.assertIsNone(bot_nasdaq.enviar('USTEC', 1, 2.0, 'ruido', sl=None))
        self.assertIsNone(bot_nasdaq.enviar('USTEC', 1, 2.0, 'ruido', sl=99.5))     # a 0.5 del bid: menos que el mínimo
        self.assertIsNone(bot_nasdaq.enviar('USTEC', -1, 2.0, 'ruido', sl=101.0))   # a 0.5 del ask
        bot_nasdaq.mt5.order_send.assert_not_called()
        self.assertEqual(bot_nasdaq.enviar('USTEC', 1, 2.0, 'ruido', sl=98.0), 100.5)
        self.assertEqual(bot_nasdaq.mt5.order_send.call_args[0][0]['sl'], 98.0)

    def test_abrir_sin_tick_no_envia(self):
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=None)
        bot_nasdaq.mt5.last_error = MagicMock(return_value=(0, ''))
        bot_nasdaq.mt5.order_send = MagicMock()
        bot_nasdaq.abrir('USTEC', 'ruido', 1, 2.0, 99.0, 'prueba')
        bot_nasdaq.mt5.order_send.assert_not_called()

    def test_tope_stop_alinea_al_tick_y_no_arriesga_de_mas(self):
        self._con_tope()
        # tick de 0.25 que vale $0.25 por lote (=$1/punto/lote); 7 lotes → $4,500 = 642.857 pts
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info(trade_tick_value=0.25, trade_tick_size=0.25))
        sl, top = bot_nasdaq.tope_stop('USTEC', 1, 7.0, 27000.0, 26000.0)
        self.assertTrue(top); self.assertEqual(sl % 0.25, 0); self.assertLessEqual((27000.0 - sl) * 7, 4500)
        sl, top = bot_nasdaq.tope_stop('USTEC', -1, 7.0, 27000.0, 28000.0)
        self.assertTrue(top); self.assertEqual(sl % 0.25, 0); self.assertLessEqual((sl - 27000.0) * 7, 4500)

    def test_tope_stop_datos_invalidos_deja_el_stop(self):
        self._con_tope()
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info(trade_tick_value=0.0))
        self.assertEqual(bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26400.0), (26400.0, False))
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        self.assertEqual(bot_nasdaq.tope_stop('USTEC', 0, 12.0, 27000.0, 26400.0), (26400.0, False))
        self.assertEqual(bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, None), (None, False))
        self.assertEqual(bot_nasdaq.tope_stop('USTEC', 1, 0, 27000.0, 26400.0), (26400.0, False))

    def test_tope_stop_usa_el_margen_que_queda_antes_del_freno(self):
        self._con_tope()
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        modo = bot_nasdaq.MODO; bot_nasdaq.MODO = 'ftmo'; self.addCleanup(setattr, bot_nasdaq, 'MODO', modo)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
        bot_nasdaq.guardar_estado({'dia': {'piso': 95000.0}})            # freno en 95,400
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])            # sin pendientes de la otra estrategia
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=97400.0, balance=97400.0, margin_free=1e6))
        sl, top = bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26000.0)   # margen $2,000 → 166.67 pts
        self.assertTrue(top); self.assertAlmostEqual(sl, 26833.34, places=2)
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=95700.0, balance=95700.0, margin_free=1e6))
        self.assertEqual(bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26000.0), (None, True))   # $300 < mínimo: no abre

    def test_asegurar_tope_corrige_el_deslizamiento(self):
        self._con_tope()
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=26990.0, ask=26990.5))
        # pidió 27,000 con stop 26,625 ($4,500), pero se llenó a 27,040: el stop real arriesga $4,980
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.POSITION_TYPE_BUY, ticket=7, volume=12.0,
                                    price_open=27040.0, sl=26625.0, tp=0.0, time=0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        bot_nasdaq.asegurar_tope('USTEC')
        self.assertEqual(len(enviadas), 1)
        self.assertEqual(enviadas[0]['action'], bot_nasdaq.mt5.TRADE_ACTION_SLTP)
        self.assertEqual(enviadas[0]['sl'], 26665.0)
        enviadas.clear(); pos.sl = 26665.0
        bot_nasdaq.asegurar_tope('USTEC')
        self.assertEqual(enviadas, [])                                   # ya cumple: no gasta solicitudes

    def test_cerrar_todo_no_confirma_si_queda_abierta(self):
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=bot_nasdaq.mt5.POSITION_TYPE_BUY, ticket=9, volume=2.0,
                                    price_open=100.0, sl=99.0, tp=0.0, time=0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=100.0, ask=100.5))
        bot_nasdaq.mt5.order_send = MagicMock(return_value=types.SimpleNamespace(retcode=10004, comment='requote'))
        self.assertFalse(bot_nasdaq.cerrar_todo('USTEC', 'prueba'))
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
        self.assertTrue(bot_nasdaq.cerrar_todo('USTEC', 'prueba'))

    def test_colchon_del_freno_crece_con_el_tamano(self):
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=0, ticket=1, volume=24.0, price_open=1, sl=0, tp=0, time=0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        self.assertEqual(bot_nasdaq.colchon_freno('USTEC'), 30 * 24)       # 24 lotes de $1/pt → $720 (> $400)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
        self.assertEqual(bot_nasdaq.colchon_freno('USTEC'), bot_nasdaq.FTMO_FRENO * bot_nasdaq.FTMO_INICIAL)

    def test_limite_diario_desde_el_balance_de_medianoche(self):
        bot_nasdaq.FTMO_INICIAL = 100000.0
        e = {'ftmo': {'fase': 1, 'base': 100000.0, 'listo': False}}
        d = bot_nasdaq.ftmo_dia(e, 98000.0, dt.date(2026, 11, 23), ref=100000.0)   # flotante −2,000 al arrancar
        self.assertEqual(d['piso'], 95000.0)

    def test_balance_medianoche_resta_lo_realizado_hoy(self):
        bot_nasdaq.DESFASE = 7 * 3600
        ahora_srv = (dt.datetime.now(bot_nasdaq.NY).replace(tzinfo=None) - dt.datetime(1970, 1, 1)).total_seconds() + 7 * 3600
        hoy = types.SimpleNamespace(time=ahora_srv - 60, type=0, profit=-1500.0, commission=-10.0, swap=0.0, fee=0.0)
        viejo = types.SimpleNamespace(time=ahora_srv - 3 * 86400, type=0, profit=800.0, commission=0.0, swap=0.0, fee=0.0)
        retiro = types.SimpleNamespace(time=ahora_srv - 60, type=2, profit=-5000.0, commission=0.0, swap=0.0, fee=0.0)
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[hoy, viejo, retiro])
        acc = types.SimpleNamespace(balance=98490.0, equity=98490.0)
        self.assertAlmostEqual(bot_nasdaq.balance_medianoche(acc), 100000.0)
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=None)
        orig_sleep = bot_nasdaq.time.sleep; bot_nasdaq.time.sleep = lambda *_: None
        self.addCleanup(setattr, bot_nasdaq.time, 'sleep', orig_sleep)
        # sin historial: lo MÁS ALTO (piso más estricto), también contra el cierre de ayer
        self.assertEqual(bot_nasdaq.balance_medianoche(types.SimpleNamespace(balance=100000.0, equity=98000.0)), 100000.0)
        self.assertEqual(bot_nasdaq.balance_medianoche(types.SimpleNamespace(balance=99000.0, equity=98000.0), 100500.0), 100500.0)

    def test_fondeada_agotada_deja_de_operar(self):
        bot_nasdaq.FTMO_INICIAL = 100000.0
        orig = bot_nasdaq.ETAPA; bot_nasdaq.ETAPA = 'fondeada'; self.addCleanup(setattr, bot_nasdaq, 'ETAPA', orig)
        bot_nasdaq.guardar_estado({'ftmo': {'fase': 1, 'inicio': '2026-11-01', 'base': 100000.0, 'cierre_prev': 91000.0, 'dias': 9,
                                            'listo': False, 'login': 1, 'etapa': 'fondeada'}, 'dia': {}})
        bot_nasdaq.ftmo_cierre(90500.0, dt.date(2026, 11, 23), opero=True)
        self.assertEqual(bot_nasdaq.leer_estado()['ftmo'].get('aprobada'), 'agotado')

    def test_agotado_al_2_por_ciento(self):
        bot_nasdaq.FTMO_INICIAL = 100000.0
        orig = bot_nasdaq.ETAPA; self.addCleanup(setattr, bot_nasdaq, 'ETAPA', orig)
        r0 = bot_nasdaq.RESCATE; bot_nasdaq.RESCATE = False; self.addCleanup(setattr, bot_nasdaq, 'RESCATE', r0)   # sin modo rescate
        # fase1: 2% (quedan $1,500 → agotada); fondeada: 0.8% (AUDIT_011: sin meta, sigue con $1,500 y se agota con $500)
        for etapa, equity, agotada in (('fase1', 92100.0, False), ('fase1', 91500.0, True), ('fondeada', 91500.0, False), ('fondeada', 90500.0, True)):
            bot_nasdaq.ETAPA = etapa
            bot_nasdaq.guardar_estado({'ftmo': {'fase': 1, 'inicio': '2026-11-01', 'base': 100000.0, 'cierre_prev': 93000.0, 'dias': 9,
                                                'listo': False, 'login': 1, 'etapa': etapa}, 'dia': {}})
            L = bot_nasdaq.ftmo_cierre(equity, dt.date(2026, 11, 23), opero=False)
            e = bot_nasdaq.leer_estado()
            self.assertEqual(e['ftmo'].get('aprobada') == 'agotado', agotada, (etapa, equity))
            if agotada:                                                       # A3: días solo con operaciones, etapa y texto
                self.assertEqual((e['historial_ftmo'][-1]['dias'], e['historial_ftmo'][-1]['etapa']), (9, etapa))
                self.assertIn('fondeada' if etapa == 'fondeada' else 'fase 1', ' '.join(L))

    def test_modo_rescate_salvar_o_morir(self):
        bot_nasdaq.FTMO_INICIAL = 100000.0
        orig = bot_nasdaq.ETAPA; bot_nasdaq.ETAPA = 'fase1'; self.addCleanup(setattr, bot_nasdaq, 'ETAPA', orig)
        r0 = bot_nasdaq.RESCATE; bot_nasdaq.RESCATE = True; self.addCleanup(setattr, bot_nasdaq, 'RESCATE', r0)
        m0 = bot_nasdaq.MODO; bot_nasdaq.MODO = 'ftmo'; self.addCleanup(setattr, bot_nasdaq, 'MODO', m0)
        ai0 = getattr(bot_nasdaq.mt5, 'account_info', None); self.addCleanup(setattr, bot_nasdaq.mt5, 'account_info', ai0)
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=91500.0, balance=91500.0))
        bot_nasdaq.guardar_estado({'ftmo': {'fase': 1, 'inicio': '2026-11-01', 'base': 100000.0, 'cierre_prev': 93000.0, 'dias': 9,
                                            'listo': False, 'login': 1, 'etapa': 'fase1'}, 'dia': {'piso': 90000.0}})
        self.assertFalse(bot_nasdaq.en_rescate())
        L = bot_nasdaq.ftmo_cierre(91500.0, dt.date(2026, 11, 23), opero=True)       # agotada → rescate, no se para
        e = bot_nasdaq.leer_estado(); f = e['ftmo']
        self.assertIsNone(f.get('aprobada')); self.assertEqual((f['rescate'], f['rescate_dias'], f['dias']), ('2026-11-23', 1, 10))
        self.assertIn('MODO RESCATE', ' '.join(L))
        e['dia'] = {'piso': 90000.0}; bot_nasdaq.guardar_estado(e)                     # día siguiente: manda la pérdida máxima
        self.assertTrue(bot_nasdaq.en_rescate())
        self.assertEqual(bot_nasdaq.colchon_freno('US100.cash'), 0.0)                  # sin freno abajo
        self.assertIsNone(bot_nasdaq.margen_ftmo('US100.cash', 2.0))                   # AUDIT_020 A2: sin recorte por margen
        # AUDIT_020 A1: se recuperó y arrancó el día en 96,500 → manda el límite diario (91,500): freno normal aunque caiga
        e['dia'] = {'piso': 91500.0, 'eq_inicio': 96500.0}; bot_nasdaq.guardar_estado(e)
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=91900.0, balance=91900.0))
        self.assertFalse(bot_nasdaq.en_rescate())
        self.assertGreater(bot_nasdaq.colchon_freno('US100.cash'), 0.0)
        e['dia'] = {'piso': 90000.0}; bot_nasdaq.guardar_estado(e)
        for etapa, resc in (('fondeada', True), ('fase1', False)):                     # defensa: otra etapa o rescate apagado
            with patch.object(bot_nasdaq, 'ETAPA', etapa), patch.object(bot_nasdaq, 'RESCATE', resc):
                self.assertFalse(bot_nasdaq.en_rescate())
        e = bot_nasdaq.leer_estado(); e['ftmo']['rescate_dias'] = bot_nasdaq.RESCATE_DIAS - 1; bot_nasdaq.guardar_estado(e)
        L = bot_nasdaq.ftmo_cierre(91000.0, dt.date(2027, 2, 17), opero=True)        # cierre agotado #60: se abandona
        self.assertEqual(bot_nasdaq.leer_estado()['ftmo'].get('aprobada'), 'agotado')
        self.assertIn('60 días', ' '.join(L))
        # si revive y llega a la meta, se aprueba como siempre
        bot_nasdaq.guardar_estado({'ftmo': {'fase': 1, 'inicio': '2026-11-01', 'base': 100000.0, 'cierre_prev': 109000.0, 'dias': 12,
                                            'listo': False, 'login': 1, 'etapa': 'fase1', 'rescate': '2026-11-23', 'rescate_dias': 5}, 'dia': {}})
        bot_nasdaq.ftmo_cierre(110200.0, dt.date(2026, 12, 1), opero=True)
        self.assertIs(bot_nasdaq.leer_estado()['ftmo'].get('aprobada'), True)
        # en la fondeada no hay rescate
        bot_nasdaq.ETAPA = 'fondeada'
        bot_nasdaq.guardar_estado({'ftmo': {'fase': 1, 'inicio': '2026-11-01', 'base': 100000.0, 'cierre_prev': 91000.0, 'dias': 9,
                                            'listo': False, 'login': 1, 'etapa': 'fondeada'}, 'dia': {}})
        bot_nasdaq.ftmo_cierre(90500.0, dt.date(2026, 11, 23), opero=True)
        self.assertEqual(bot_nasdaq.leer_estado()['ftmo'].get('aprobada'), 'agotado')

    def test_cerrar_todo_no_manda_ordenes_en_la_ventana_de_noticia(self):
        llamadas = []
        with patch.object(bot_nasdaq, 'NOTICIA_HOY', bot_nasdaq.T('13:50')), \
                patch.object(bot_nasdaq, 'cerrar', side_effect=lambda *a, **k: llamadas.append(a) or True), \
                patch.object(bot_nasdaq, 'log_cada'):
            with patch.object(bot_nasdaq, 'ahora_ny', return_value=dt.datetime(2026, 12, 9, 13, 57, 40)):
                self.assertFalse(bot_nasdaq.cerrar_todo('US100.cash', 'cierre', intentos=5))
                self.assertEqual(llamadas, [])                                       # nada dentro de 13:57:30–14:02:15
            with patch.object(bot_nasdaq, 'ahora_ny', return_value=dt.datetime(2026, 12, 9, 14, 2, 20)):
                self.assertTrue(bot_nasdaq.cerrar_todo('US100.cash', 'cierre', intentos=5))
        self.assertEqual(len(llamadas), len(bot_nasdaq.MAGIC))
        # AUDIT_021 A2: el reloj cruza 13:57:30 entre intentos → se detiene sin mandar más
        llamadas.clear()
        horas = iter([dt.datetime(2026, 12, 9, 13, 57, 29), dt.datetime(2026, 12, 9, 13, 57, 29),
                      dt.datetime(2026, 12, 9, 13, 57, 31)] + [dt.datetime(2026, 12, 9, 13, 57, 31)]*20)
        with patch.object(bot_nasdaq, 'NOTICIA_HOY', bot_nasdaq.T('13:50')), \
                patch.object(bot_nasdaq, 'cerrar', side_effect=lambda *a, **k: llamadas.append(a) or False), \
                patch.object(bot_nasdaq, 'ahora_ny', side_effect=lambda: next(horas)), \
                patch.object(bot_nasdaq, 'log_cada'), patch.object(bot_nasdaq.time, 'sleep'):
            self.assertFalse(bot_nasdaq.cerrar_todo('US100.cash', 'cierre', intentos=5))
        self.assertEqual(len(llamadas), 2)                                   # solo el primer intento, antes de 13:57:30

    def test_reto_agotado_al_2_por_ciento_arranca_uno_nuevo(self):
        bot_nasdaq.FTMO_INICIAL = 100000.0
        orig = bot_nasdaq.ETAPA; bot_nasdaq.ETAPA = 'reto'; self.addCleanup(setattr, bot_nasdaq, 'ETAPA', orig)
        bot_nasdaq.guardar_estado({'ftmo': {'fase': 2, 'inicio': '2026-11-01', 'base': 48491.10, 'cierre_prev': 41000.0, 'dias': 5,
                                            'listo': False, 'login': 1, 'etapa': 'reto'}, 'dia': {}})
        L = bot_nasdaq.ftmo_cierre(40000.0, dt.date(2026, 11, 23), opero=True)   # base − $8,491 → quedan $1,509 < $2,000
        f = bot_nasdaq.leer_estado()['ftmo']
        self.assertEqual((f['fase'], f['base']), (1, 40000.0))
        self.assertIn('2.0%', ' '.join(L))

    # ===== AUDIT_006 =====
    def _ftmo(self, piso=95000.0):
        modo = bot_nasdaq.MODO; bot_nasdaq.MODO = 'ftmo'; self.addCleanup(setattr, bot_nasdaq, 'MODO', modo)
        bot_nasdaq.guardar_estado({'dia': {'piso': piso}})

    def test_mt5_none_no_es_plano(self):
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=None)
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        self.assertFalse(bot_nasdaq.plano('USTEC'))
        self.assertFalse(bot_nasdaq.cerrar_todo('USTEC', 'prueba'))
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=())
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=None)
        self.assertFalse(bot_nasdaq.plano('USTEC'))
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=())
        self.assertTrue(bot_nasdaq.plano('USTEC'))

    def test_asegurar_tope_cierra_y_cancela_sin_margen(self):
        self._con_tope(); self._ftmo()
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.5))
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=95700.0, balance=95700.0))  # $300 de margen
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=0, ticket=3, volume=12.0, price_open=27000.0, sl=26730.0, tp=0.0, time=0)
        orden = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_BUY_STOP, ticket=4, volume_current=12.0,
                                      price_open=27100.0, sl=26800.0, tp=0.0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[orden])
        cerradas, enviadas = [], []
        orig = bot_nasdaq.cerrar; bot_nasdaq.cerrar = lambda sym, clave, motivo: cerradas.append(clave) or True
        self.addCleanup(setattr, bot_nasdaq, 'cerrar', orig)
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        bot_nasdaq.asegurar_tope('USTEC')
        self.assertEqual(cerradas, ['ruido'])
        self.assertEqual([r['action'] for r in enviadas], [bot_nasdaq.mt5.TRADE_ACTION_REMOVE])

    def test_asegurar_tope_acerca_el_stop_de_la_pendiente(self):
        self._con_tope(); self._ftmo()
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.5))
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=97400.0, balance=97400.0))  # $2,000 realizados de margen
        orden = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_SELL_STOP, ticket=5, volume_current=12.0,
                                      price_open=26900.0, sl=27300.0, tp=0.0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[orden])
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        bot_nasdaq.asegurar_tope('USTEC')
        self.assertEqual(enviadas[0]['action'], bot_nasdaq.mt5.TRADE_ACTION_MODIFY)
        self.assertAlmostEqual(enviadas[0]['sl'], 27066.66, places=2)       # 26,900 + 2,000/12

    def test_margen_ftmo_cuenta_el_colchon_con_lo_que_se_va_a_abrir(self):
        self._ftmo()
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=0, ticket=1, volume=24.0, price_open=1, sl=0, tp=0, time=0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=96200.0, balance=96200.0))
        # colchón con 24 + 24 lotes = 30 × 48 = $1,440 → margen 96,200 − 96,440 = −240: no deja abrir
        self.assertAlmostEqual(bot_nasdaq.margen_ftmo('USTEC', 24.0), -240.0)
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=96000.0, balance=97000.0))
        self.assertAlmostEqual(bot_nasdaq.margen_ftmo('USTEC'), 96000.0 - 95720.0)                       # lo menor (equity)
        self.assertAlmostEqual(bot_nasdaq.margen_ftmo('USTEC', solo_realizado=True), 97000.0 - 95720.0)  # solo lo cerrado

    def test_poner_pendiente_rechaza_stop_invalido_o_sin_margen(self):
        self._con_tope()
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info(trade_stops_level=500))         # 5 pts mínimo
        bot_nasdaq.mt5.account_info = MagicMock(return_value=None)
        bot_nasdaq.mt5.order_send = MagicMock()
        self.assertFalse(bot_nasdaq.poner_pendiente('USTEC', 'orb', 1, 2.0, 100.0, None, 'x'))
        self.assertFalse(bot_nasdaq.poner_pendiente('USTEC', 'orb', 1, 2.0, 100.0, 97.0, 'x'))          # a 3 pts < 5
        orig = bot_nasdaq.tope_stop; bot_nasdaq.tope_stop = lambda *a, **k: (None, True)
        self.addCleanup(setattr, bot_nasdaq, 'tope_stop', orig)
        self.assertFalse(bot_nasdaq.poner_pendiente('USTEC', 'orb', 1, 2.0, 100.0, 90.0, 'x'))          # sin margen
        bot_nasdaq.mt5.order_send.assert_not_called()

    def test_precios_en_la_rejilla_de_ticks(self):
        info = self._info(trade_tick_size=0.25, trade_tick_value=0.25, bid=27000.0)
        self.assertEqual(bot_nasdaq.alinear(info, 27000.10, True), 27000.25)
        self.assertEqual(bot_nasdaq.alinear(self._info(trade_tick_size=1.0, trade_tick_value=1.0, bid=27000.37), 27000.10, True), 27000.10)
        self.assertEqual(bot_nasdaq.alinear(info, 27000.10, False), 27000.0)
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=info)
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.25))
        bot_nasdaq.mt5.order_send = MagicMock(return_value=types.SimpleNamespace(retcode=10009, price=27000.25, order=11))
        bot_nasdaq.enviar('USTEC', 1, 2.0, 'ruido', sl=26730.10)
        self.assertEqual(bot_nasdaq.mt5.order_send.call_args[0][0]['sl'], 26730.25)   # hacia el precio

    def test_guardia_ip_falla_cerrado(self):
        cuenta = bot_nasdaq.CUENTA; bot_nasdaq.CUENTA = 'ftmo'; self.addCleanup(setattr, bot_nasdaq, 'CUENTA', cuenta)
        orig = bot_nasdaq.pais_ip; self.addCleanup(setattr, bot_nasdaq, 'pais_ip', orig)
        for pais in ('US', None):
            bot_nasdaq.pais_ip = lambda p=pais: p
            with self.assertRaises(SystemExit):
                bot_nasdaq.guardia_ip()
        bot_nasdaq.pais_ip = lambda: 'MX'
        bot_nasdaq.guardia_ip()

    # ===== AUDIT_007 =====
    def test_pendiente_se_cancela_con_perdida_flotante_o_colchon_proyectado(self):
        self._con_tope(); self._ftmo(piso=95000.0)
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.5))
        ruido = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=0, ticket=2, volume=24.0, price_open=27100.0, sl=26830.0, tp=0.0, time=0)
        orden = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_BUY_STOP, ticket=6, volume_current=24.0,
                                      price_open=27150.0, sl=26900.0, tp=0.0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[ruido])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[orden])
        # ruido −$3,800 flotante: balance 100,000, equity 96,200; con 48 lotes el colchón es $1,440 → no hay margen para llenar la pendiente
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=96200.0, balance=100000.0))
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        bot_nasdaq.asegurar_tope('USTEC')
        self.assertIn(bot_nasdaq.mt5.TRADE_ACTION_REMOVE, [r['action'] for r in enviadas])
        self.assertEqual([r.get('order') for r in enviadas if r['action'] == bot_nasdaq.mt5.TRADE_ACTION_REMOVE], [6])

    def test_pendiente_se_cancela_si_el_stop_no_cabe(self):
        self._con_tope(); self._ftmo(piso=95000.0)
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info(trade_stops_level=10000))     # 100 pts mínimo
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.5))
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=96600.0, balance=96600.0))  # margen $1,200 → 50 pts con 24 lotes
        orden = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_SELL_STOP, ticket=8, volume_current=24.0,
                                      price_open=26900.0, sl=27300.0, tp=0.0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[orden])
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        bot_nasdaq.asegurar_tope('USTEC')
        self.assertEqual([r['action'] for r in enviadas], [bot_nasdaq.mt5.TRADE_ACTION_REMOVE])

    def test_sincronizar_no_hace_nada_si_mt5_no_responde(self):
        bot_nasdaq.DESFASE = 7 * 3600
        bot_nasdaq.CONTEXTO = {}
        idx = pd.date_range('2026-11-20 09:30', periods=7, freq='5min')
        df = pd.DataFrame({'o': [105]*7, 'h': [110]*6 + [111], 'l': [100]*6 + [104], 'c': [105]*6 + [110.5], 'v': [100]*7}, index=idx)
        prev = pd.DataFrame({'o': [105]*78, 'h': [110]*78, 'l': [100]*78, 'c': [105]*78, 'v': [100]*78},
                            index=pd.date_range('2026-11-19 09:30', periods=78, freq='5min'))
        full_df = pd.concat([prev, df])
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(ask=110.05, bid=110.0))   # aislado (AUDIT_010 A10)
        hechos = []
        orig = (bot_nasdaq.abrir, bot_nasdaq.poner_pendiente)
        bot_nasdaq.abrir = lambda *a, **k: hechos.append('abrir')
        bot_nasdaq.poner_pendiente = lambda *a, **k: hechos.append('pendiente')
        try:
            for pg, og in ((None, []), ([], None)):
                bot_nasdaq.mt5.positions_get = MagicMock(return_value=pg)
                bot_nasdaq.mt5.orders_get = MagicMock(return_value=og)
                bot_nasdaq.sincronizar('USTEC', full_df, dt.date(2026, 11, 20), dt.datetime(2026, 11, 20, 10, 6), {'orb': 2.0, 'ruido': 2.0})
            # con MT5 respondiendo vacío sí entra (control)
            bot_nasdaq.mt5.positions_get = MagicMock(return_value=())
            bot_nasdaq.mt5.orders_get = MagicMock(return_value=())
            bot_nasdaq.sincronizar('USTEC', full_df, dt.date(2026, 11, 20), dt.datetime(2026, 11, 20, 10, 6), {'orb': 2.0, 'ruido': 2.0})
        finally:
            bot_nasdaq.abrir, bot_nasdaq.poner_pendiente = orig
        self.assertEqual(hechos, ['abrir'])

    def test_ruido_no_gira_si_no_pudo_cerrar(self):
        bot_nasdaq.DESFASE = 7 * 3600
        bot_nasdaq.CONTEXTO = {}
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=bot_nasdaq.mt5.POSITION_TYPE_BUY, ticket=5, volume=2.0,
                                    price_open=100.0, sl=99.0, tp=0.0, time=0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[])
        orig = (bot_nasdaq.modelo_ruido, bot_nasdaq.cerrar, bot_nasdaq.abrir, bot_nasdaq.niveles_orb)
        abiertas = []
        bot_nasdaq.modelo_ruido = lambda *a, **k: (-1, 'gira a venta', dt.datetime(2026, 11, 20, 11, 0))
        cerradas = []
        bot_nasdaq.cerrar = lambda *a, **k: cerradas.append(a[1]) or False   # el cierre falla (requote)
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=100.0, ask=100.5))
        bot_nasdaq.abrir = lambda *a, **k: abiertas.append(a)
        bot_nasdaq.niveles_orb = lambda *a, **k: None
        idx = pd.date_range('2026-11-20 09:30', periods=19, freq='5min')
        df = pd.DataFrame({'o': [100]*19, 'h': [101]*19, 'l': [99]*19, 'c': [100]*19, 'v': [100]*19}, index=idx)
        prev = pd.DataFrame({'o': [100]*78, 'h': [101]*78, 'l': [99]*78, 'c': [100]*78, 'v': [100]*78},
                            index=pd.date_range('2026-11-19 09:30', periods=78, freq='5min'))
        try:
            bot_nasdaq.sincronizar('USTEC', pd.concat([prev, df]), dt.date(2026, 11, 20), dt.datetime(2026, 11, 20, 11, 1), {'orb': 2.0, 'ruido': 2.0})
        finally:
            bot_nasdaq.modelo_ruido, bot_nasdaq.cerrar, bot_nasdaq.abrir, bot_nasdaq.niveles_orb = orig
        self.assertEqual(abiertas, [])
        self.assertEqual(cerradas, ['ruido'])                          # intentó cerrar y, al fallar, no abrió el lado contrario

    # ===== Auditoría del proyecto (23-nov) =====
    def test_c1_la_segunda_posicion_recibe_lo_que_deja_la_primera(self):
        self._con_tope(); self._ftmo(piso=95000.0)
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=100000.0, balance=100000.0))
        orb = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=0, ticket=1, volume=12.0, price_open=27000.0, sl=26750.0, tp=0.0, time=100)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[orb])        # ORB arriesga 250 pts × 12 = $3,000
        # margen 100,000 − 95,000 − colchón (30 × 24 lotes = 720) = 4,280 → ruido recibe 4,280 − 3,000 = $1,280
        sl, top = bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26730.0)
        self.assertTrue(top); self.assertAlmostEqual((27000.0 - sl) * 12, 1280.0, delta=12)
        orb.sl = 27000.0                                                    # ORB en break even: ya no arriesga
        sl, top = bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26730.0)
        self.assertAlmostEqual((27000.0 - sl) * 12, 3240.0, delta=12)       # vuelve a su stop de 1% ($3,240)
        orb.sl = 26630.0                                                    # ORB arriesga $4,440: la segunda nunca baja de $500
        sl, top = bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26730.0)
        self.assertAlmostEqual((27000.0 - sl) * 12, 500.0, delta=12)

    def test_c1_la_primera_no_se_aprieta_por_la_segunda(self):
        self._con_tope(); self._ftmo(piso=95000.0)
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.5))
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=100000.0, balance=100000.0))
        orb = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=0, ticket=1, volume=12.0, price_open=27000.0, sl=26750.0, tp=0.0, time=100)
        ruido = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=0, ticket=2, volume=12.0, price_open=27000.0, sl=26730.0, tp=0.0, time=200)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[orb, ruido])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        bot_nasdaq.asegurar_tope('USTEC')
        self.assertEqual([r['position'] for r in enviadas], [2])            # solo se acerca el stop de la que entró después

    def test_sacudida_revisa_las_velas_que_se_salto(self):
        bot_nasdaq.DESFASE = 7 * 3600
        hoy = dt.date(2026, 11, 20)
        idx = pd.date_range('2026-11-20 10:00', periods=8, freq='5min')
        c = [100, 100.1, 100.2, 99.3, 99.4, 99.5, 99.6, 99.7]                  # la vela de las 10:15 cayó 0.9% (venta en contra de una compra)
        df = pd.DataFrame({'o': c, 'h': c, 'l': c, 'c': c, 'v': [1] * 8}, index=idx)
        entrada = (dt.datetime(2026, 11, 20, 10, 2) - dt.datetime(1970, 1, 1)).total_seconds() + 7 * 3600
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=0, ticket=9, volume=2.0, price_open=100.0, sl=99.0, tp=0.0, time=entrada)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        cerradas = []
        orig = bot_nasdaq.cerrar; bot_nasdaq.cerrar = lambda sym, clave, motivo: cerradas.append(motivo) or True
        self.addCleanup(setattr, bot_nasdaq, 'cerrar', orig)
        bot_nasdaq.sacudida('USTEC', df, hoy)                                  # el bot «despierta» a las 10:40: la de 10:15 sí cuenta
        self.assertEqual(len(cerradas), 1); self.assertIn('10:15', cerradas[0])

    def test_salida_por_proteccion_espera_al_siguiente_chequeo(self):
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[])
        desde = dt.datetime(2026, 11, 20, 11, 0)
        self.assertFalse(bot_nasdaq.salio_por_stop('ruido', desde))
        bot_nasdaq._SALIDA_PROT['ruido'] = dt.datetime(2026, 11, 20, 11, 7)
        self.assertTrue(bot_nasdaq.salio_por_stop('ruido', desde))
        self.assertFalse(bot_nasdaq.salio_por_stop('ruido', dt.datetime(2026, 11, 20, 11, 30)))   # el siguiente chequeo ya no espera

    def test_dias_en_la_rejilla_de_78_velas(self):
        idx = pd.date_range('2026-11-19 09:30', periods=78, freq='5min').delete([10, 11])   # faltan 10:20 y 10:25
        dia = pd.DataFrame({'o': np.arange(76.0), 'h': np.arange(76.0) + 1, 'l': np.arange(76.0) - 1, 'c': np.arange(76.0), 'v': [5] * 76}, index=idx)
        _, previos = bot_nasdaq.partir_dias(dia, dt.date(2026, 11, 20))
        self.assertEqual(len(previos[0]), 78)
        self.assertEqual(previos[0].c.iloc[10], 9.0); self.assertEqual(previos[0].v.iloc[10], 0)     # rellena con el último cierre
        self.assertEqual(previos[0].index[12], pd.Timestamp('2026-11-19 10:30'))

    def test_estado_danado_no_se_lee_como_vacio_en_modo_estricto(self):
        Path(bot_nasdaq.ESTADO).write_text('{roto', encoding='utf-8')
        self.assertEqual(bot_nasdaq.leer_estado(), {})
        with self.assertRaises(bot_nasdaq.EstadoDanado):
            bot_nasdaq.leer_estado(estricto=True)

    def test_login_no_queda_a_la_vista(self):
        self.assertNotIn('12345678', bot_nasdaq.id_cuenta(12345678))
        self.assertEqual(bot_nasdaq.id_cuenta(12345678), bot_nasdaq.id_cuenta('12345678'))
        self.assertEqual(bot_nasdaq.cuenta_txt(12345678), '…678')

    def test_cerrar_viejas_cancela_pendientes_de_ayer(self):
        bot_nasdaq.DESFASE = 7 * 3600
        ayer = (dt.datetime(2026, 11, 19, 15, 0) - dt.datetime(1970, 1, 1)).total_seconds() + 7 * 3600
        o = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=4, ticket=3, volume_current=2.0, price_open=1.0, sl=0.5, time_setup=ayer)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[o])
        canceladas = []
        orig = bot_nasdaq.cancelar_pendientes; bot_nasdaq.cancelar_pendientes = lambda sym, clave, motivo: canceladas.append(clave)
        self.addCleanup(setattr, bot_nasdaq, 'cancelar_pendientes', orig)
        bot_nasdaq.cerrar_viejas('USTEC', dt.date(2026, 11, 20))
        self.assertEqual(canceladas, ['orb'])

    def test_subida_en_vivo_apagada_fuera_de_github(self):
        self.assertFalse(bot_nasdaq.SUBIR_EN_VIVO)
        bot_nasdaq.marcar_subida()
        self.assertIsNone(bot_nasdaq._SUBIDA['hilo'])

    def test_vigia_decide(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import vigia
        NY = vigia.NY
        lun = dt.datetime(2026, 11, 23, 14, 40, tzinfo=NY)
        c = lambda st, con, ini, fin, t='Bot Nasdaq (demo)': dict(status=st, conclusion=con, created_at=ini, updated_at=fin, display_title=t)
        murio = c('completed', 'failure', '2026-11-23T17:40:09Z', '2026-11-23T19:36:02Z')
        self.assertTrue(vigia.decidir(lun, [murio], set(), set())[0])                                   # runner caído → relanza
        self.assertFalse(vigia.decidir(lun, [c('in_progress', None, '2026-11-23T17:40:09Z', '2026-11-23T19:36:02Z')], set(), set())[0])
        self.assertFalse(vigia.decidir(lun, [c('pending', None, '2026-11-23T17:40:09Z', '2026-11-23T17:40:09Z'), murio], set(), set())[0])
        self.assertFalse(vigia.decidir(dt.datetime(2026, 11, 23, 16, 10, tzinfo=NY), [murio], set(), set())[0])   # ya cerró
        self.assertFalse(vigia.decidir(dt.datetime(2026, 11, 26, 11, 0, tzinfo=NY), [], {'2026-11-26'}, set())[0])  # feriado
        self.assertFalse(vigia.decidir(dt.datetime(2026, 11, 27, 12, 50, tzinfo=NY), [], set(), {'2026-11-27'})[0])  # medio día ya cerró
        self.assertTrue(vigia.decidir(dt.datetime(2026, 11, 24, 10, 5, tzinfo=NY), [], set(), set())[0])            # cron-job no disparó
        v = [c('completed', 'failure', f'2026-11-23T1{k}:00:00Z', f'2026-11-23T1{k}:30:00Z', 'Bot Nasdaq (relanzado por el vigia)') for k in range(4)]
        self.assertFalse(vigia.decidir(lun, v, set(), set())[0])                                                   # tope de 4 por día
        rapida = c('completed', 'success', '2026-11-23T19:00:00Z', '2026-11-23T19:02:00Z')
        self.assertFalse(vigia.decidir(lun, [rapida], set(), set())[0])                                          # prueba o el bot decidió no operar

    def test_cero_mnq_no_abre_pero_administra(self):
        bot_nasdaq.DESFASE = 7 * 3600
        bot_nasdaq.CONTEXTO = {}
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=bot_nasdaq.mt5.POSITION_TYPE_BUY, ticket=5, volume=2.0,
                                    price_open=100.0, sl=99.0, tp=0.0, time=0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=[])
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[])
        orig = (bot_nasdaq.modelo_ruido, bot_nasdaq.cerrar, bot_nasdaq.abrir, bot_nasdaq.niveles_orb)
        hechos = []
        bot_nasdaq.modelo_ruido = lambda *a, **k: (0, 'volvió a la zona', dt.datetime(2026, 11, 20, 13, 0))
        bot_nasdaq.cerrar = lambda *a, **k: hechos.append(('cerrar', a[1])) or True
        bot_nasdaq.abrir = lambda *a, **k: hechos.append(('abrir', a[1]))
        bot_nasdaq.niveles_orb = lambda *a, **k: None
        idx = pd.date_range('2026-11-20 09:30', periods=43, freq='5min')
        df = pd.DataFrame({'o': [100]*43, 'h': [101]*43, 'l': [99]*43, 'c': [100]*43, 'v': [100]*43}, index=idx)
        prev = pd.DataFrame({'o': [100]*78, 'h': [101]*78, 'l': [99]*78, 'c': [100]*78, 'v': [100]*78},
                            index=pd.date_range('2026-11-19 09:30', periods=78, freq='5min'))
        try:
            bot_nasdaq.sincronizar('USTEC', pd.concat([prev, df]), dt.date(2026, 11, 20), dt.datetime(2026, 11, 20, 13, 1), {'orb': 0, 'ruido': 0})
            self.assertEqual(hechos, [('cerrar', 'ruido')])          # con 0 MNQ sigue cerrando lo abierto
            hechos.clear(); bot_nasdaq.mt5.positions_get = MagicMock(return_value=[])
            bot_nasdaq.modelo_ruido = lambda *a, **k: (1, 'arriba de la zona', dt.datetime(2026, 11, 20, 13, 0))
            bot_nasdaq.sincronizar('USTEC', pd.concat([prev, df]), dt.date(2026, 11, 20), dt.datetime(2026, 11, 20, 13, 1), {'orb': 0, 'ruido': 0})
            self.assertEqual(hechos, [])                             # pero no abre
        finally:
            bot_nasdaq.modelo_ruido, bot_nasdaq.cerrar, bot_nasdaq.abrir, bot_nasdaq.niveles_orb = orig

    def test_estado_ftmo_sin_datos_mock(self):
        # Valida que los archivos JSON de estado del repo no tengan login=1 de prueba
        p = ROOT / 'estado_nasdaq_ftmo.json'
        if p.exists():
            data = json.loads(p.read_text(encoding='utf-8'))
            self.assertNotEqual((data.get('ftmo') or {}).get('login'), 1)

    # ===== AUDIT_010 =====
    def _dos_posiciones(self, sl_orb, sl_ruido, pend=()):
        self._con_tope(); self._ftmo(piso=95000.0)
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.5))
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=100000.0, balance=100000.0))
        ps = []
        if sl_orb is not None:
            ps.append(types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=0, ticket=1, volume=12.0, price_open=27000.0, sl=sl_orb, tp=0.0, time=100))
        if sl_ruido is not None:
            ps.append(types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=0, ticket=2, volume=12.0, price_open=27000.0, sl=sl_ruido, tp=0.0, time=200))
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=ps)
        bot_nasdaq.mt5.orders_get = MagicMock(return_value=list(pend))
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        return enviadas

    def test_a1_la_primera_cede_la_reserva_si_la_segunda_entro_con_el_piso(self):
        # margen 100,000 − 95,000 − colchón 720 = 4,280. ORB arriesga $4,500 y ruido entró con el piso de $500:
        # ORB baja a 4,280 − 500 = $3,780 → las dos juntas = margen (antes sumaban $5,000 = el límite diario)
        enviadas = self._dos_posiciones(sl_orb=27000.0 - 375.0, sl_ruido=27000.0 - 500 / 12)
        bot_nasdaq.asegurar_tope('USTEC')
        orb = [r for r in enviadas if r.get('position') == 1]
        self.assertEqual(len(orb), 1)
        self.assertAlmostEqual((27000.0 - orb[0]['sl']) * 12, 3780.0, delta=12)
        self.assertFalse([r for r in enviadas if r.get('position') == 2])

    def test_a1_con_perdida_realizada_las_dos_juntas_no_pasan_del_margen(self):
        enviadas = self._dos_posiciones(sl_orb=27000.0 - 375.0, sl_ruido=27000.0 - 500 / 12)
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=99000.0, balance=99000.0))   # −$1,000 cerrados
        bot_nasdaq.asegurar_tope('USTEC')
        orb = [r for r in enviadas if r.get('position') == 1]
        riesgo = (27000.0 - orb[0]['sl']) * 12 + 500
        self.assertLessEqual(riesgo, 99000.0 - 95000.0 - 720 + 1)          # ≤ margen antes del freno (antes: $5,100 = piso − $100)

    def test_a1_la_de_antes_reserva_para_la_pendiente_de_la_otra(self):
        pend = [types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_BUY_STOP, ticket=7, volume_current=12.0,
                                      price_open=27100.0, sl=26900.0, tp=0.0, type_time=0, time_expiration=0)]
        enviadas = self._dos_posiciones(sl_orb=None, sl_ruido=27000.0 - 375.0, pend=pend)
        bot_nasdaq.asegurar_tope('USTEC')
        ruido = [r for r in enviadas if r.get('position') == 2]
        # margen proyectado con los 12 lotes de la pendiente (AUDIT_011 A1): 100,000 − 95,000 − 30 × 24 = 4,280; deja $500 → $3,780
        self.assertAlmostEqual((27000.0 - ruido[0]['sl']) * 12, 3780.0, delta=12)

    def test_a1_pendiente_con_el_colchon_de_cuando_se_llene(self):
        # AUDIT_011 A1: ruido 24 lotes abierto + pendiente ORB 24 lotes → colchón 30 × 48 = $1,440 → margen 3,560; ruido cede $500 → $3,060
        self._con_tope(); self._ftmo(piso=95000.0)
        bot_nasdaq.mt5.symbol_info = MagicMock(return_value=self._info())
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(bid=27000.0, ask=27000.5))
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=100000.0, balance=100000.0))
        ruido = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['ruido'], type=0, ticket=2, volume=24.0, price_open=27000.0, sl=27000.0 - 4500 / 24, tp=0.0, time=200)
        pend = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=bot_nasdaq.mt5.ORDER_TYPE_BUY_STOP, ticket=7, volume_current=24.0,
                                     price_open=27100.0, sl=27100.0 - 500 / 24, tp=0.0, type_time=0, time_expiration=0)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[ruido]); bot_nasdaq.mt5.orders_get = MagicMock(return_value=[pend])
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r) or types.SimpleNamespace(retcode=10009))
        bot_nasdaq.asegurar_tope('USTEC')
        r = [x for x in enviadas if x.get('position') == 2]
        self.assertAlmostEqual((27000.0 - r[0]['sl']) * 24, 3060.0, delta=24)      # + $500 de la pendiente = $3,560 = margen proyectado

    def test_a1_reparto_sin_doble_conteo_del_flotante(self):
        self._dos_posiciones(sl_orb=27000.0 - 250.0, sl_ruido=None)          # ORB arriesga $3,000 y va perdiendo $2,000
        bot_nasdaq.mt5.account_info = MagicMock(return_value=types.SimpleNamespace(equity=98000.0, balance=100000.0))
        sl, top = bot_nasdaq.tope_stop('USTEC', 1, 12.0, 27000.0, 26730.0, clave='ruido')
        self.assertAlmostEqual((27000.0 - sl) * 12, 1280.0, delta=12)        # 4,280 − 3,000 (antes: piso de $500)

    def test_a2_sin_la_apertura_no_inventa_la_manana(self):
        idx = pd.date_range('2026-11-20 10:15', periods=4, freq='5min')
        df = pd.DataFrame({'o': [100.0] * 4, 'h': [101.0] * 4, 'l': [99.0] * 4, 'c': [100.0] * 4, 'v': [1] * 4}, index=idx)
        h, _ = bot_nasdaq.partir_dias(df, dt.date(2026, 11, 20))
        self.assertEqual(h.index[0].time(), dt.time(10, 15))                # sincronizar() ve que falta la apertura y no opera

    def test_a3_subida_fallida_se_reintenta(self):
        bot_nasdaq.guardar_estado({'x': 1})
        orig = (bot_nasdaq._subir_archivo, bot_nasdaq.time.sleep, dict(bot_nasdaq._SUBIDA))
        vueltas = []
        def dormir(_):
            vueltas.append(1)
            if len(vueltas) > 1:
                raise KeyboardInterrupt
        bot_nasdaq._subir_archivo = lambda f: False
        bot_nasdaq.time.sleep = dormir
        bot_nasdaq._SUBIDA.update(pend=True, ult=0)
        try:
            with self.assertRaises(KeyboardInterrupt):
                bot_nasdaq._hilo_subida()
            self.assertTrue(bot_nasdaq._SUBIDA['pend'])
        finally:
            bot_nasdaq._subir_archivo, bot_nasdaq.time.sleep = orig[0], orig[1]
            bot_nasdaq._SUBIDA.clear(); bot_nasdaq._SUBIDA.update(orig[2])

    def test_a4_vigia_ignora_pruebas_y_respeta_cancelaciones(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import vigia
        lun = dt.datetime(2026, 11, 23, 10, 5, tzinfo=vigia.NY)
        c = lambda st, con, ini, fin, t='Bot Nasdaq (demo)': dict(status=st, conclusion=con, created_at=ini, updated_at=fin, display_title=t)
        prueba = c('completed', 'success', '2026-11-23T14:20:00Z', '2026-11-23T14:23:00Z', 'Bot Nasdaq (prueba)')
        self.assertTrue(vigia.decidir(lun, [prueba], set(), set())[0])           # prueba temprano + cron-job falló → sí relanza
        cancelada = c('completed', 'cancelled', '2026-11-23T14:45:00Z', '2026-11-23T15:00:00Z')
        self.assertFalse(vigia.decidir(lun, [cancelada], set(), set())[0])       # paro manual: no lo deshace

    def test_a5_salida_por_proteccion_sobrevive_al_relevo(self):
        hoy = bot_nasdaq.ahora_ny().date()
        bot_nasdaq.log('salida', bot_nasdaq.NOMBRE['ruido'], 'venta', 2.0, '100.00', 'stop de seguridad: sin margen antes del límite FTMO · entró a 101')
        bot_nasdaq.log('salida', bot_nasdaq.NOMBRE['orb'], 'venta', 2.0, '100.00', 'cierre del día · entró a 101')
        bot_nasdaq._SALIDA_PROT.clear()                                      # proceso nuevo
        bot_nasdaq.cargar_salidas_prot(hoy)
        self.assertIn('ruido', bot_nasdaq._SALIDA_PROT); self.assertNotIn('orb', bot_nasdaq._SALIDA_PROT)
        bot_nasdaq.mt5.history_deals_get = MagicMock(return_value=[])
        self.assertTrue(bot_nasdaq.salio_por_stop('ruido', bot_nasdaq._SALIDA_PROT['ruido'] - dt.timedelta(minutes=5)))

    def test_a6_sacudida_reintenta_si_no_pudo_cerrar(self):
        bot_nasdaq.DESFASE = 7 * 3600
        idx = pd.date_range('2026-11-20 10:00', periods=5, freq='5min')
        c = [100, 100.1, 99.2, 99.3, 99.4]
        df = pd.DataFrame({'o': c, 'h': c, 'l': c, 'c': c, 'v': [1] * 5}, index=idx)
        entrada = (dt.datetime(2026, 11, 20, 10, 2) - dt.datetime(1970, 1, 1)).total_seconds() + 7 * 3600
        pos = types.SimpleNamespace(magic=bot_nasdaq.MAGIC['orb'], type=0, ticket=9, volume=2.0, price_open=100.0, sl=99.0, tp=0.0, time=entrada)
        bot_nasdaq.mt5.positions_get = MagicMock(return_value=[pos])
        intentos = []
        orig = bot_nasdaq.cerrar; bot_nasdaq.cerrar = lambda sym, clave, motivo: intentos.append(motivo) and False
        self.addCleanup(setattr, bot_nasdaq, 'cerrar', orig)
        bot_nasdaq.sacudida('USTEC', df, dt.date(2026, 11, 20))
        bot_nasdaq.sacudida('USTEC', df, dt.date(2026, 11, 20))
        self.assertEqual(len(intentos), 2)                                   # el requote no la deja abierta para siempre

    def test_a8_desfase_ignora_tick_viejo(self):
        orig = bot_nasdaq.ahora_ny
        bot_nasdaq.ahora_ny = lambda: dt.datetime(2026, 11, 26, 11, 0)       # feriado (Thanksgiving)
        self.addCleanup(setattr, bot_nasdaq, 'ahora_ny', orig)
        bot_nasdaq.mt5.symbol_info_tick = MagicMock(return_value=types.SimpleNamespace(time=bot_nasdaq.time.time() - 86400, bid=1.0, ask=1.0))
        bot_nasdaq.calcular_desfase('USTEC')
        self.assertEqual(bot_nasdaq.DESFASE, 7 * 3600)
        bot_nasdaq.ahora_ny = lambda: dt.datetime(2026, 11, 24, 11, 0)       # día normal, tick de hace un día: también se ignora
        bot_nasdaq.calcular_desfase('USTEC')
        self.assertEqual(bot_nasdaq.DESFASE, 7 * 3600)

    # ===== Sombra FTMO 50K y soporte real 50K =====
    def _resumen(self, fecha, total, orb='1 operación(es) · +1.00 USD', ruido='sin operaciones', extra=''):
        nuevo = not Path(bot_nasdaq.BITACORA).exists()
        with open(bot_nasdaq.BITACORA, 'a', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh)
            if nuevo:
                w.writerow(['hora_UTC', 'evento', 'estrategia', 'lado', 'lotes', 'precio', 'detalle'])
            w.writerow([f'{fecha} 20:55:05', 'resumen', '', '', '', '',
                        f'📊 Update del bot Nasdaq (reglas FTMO) — x | 💰 Cuenta: $1 | • Rango 30 min: {orb} | • Zona de ruido: {ruido} | '
                        f'🧮 Total del día: {total:+,.2f} USD (base 6 MNQ por estrategia, ajustado por volatilidad){extra} | ✅ Sin errores'])

    def test_backfill_ftmo_50k_desde_bitacora(self):
        self._resumen('2026-11-18', -1464.32)                                   # antes del ensayo FTMO: no cuenta
        self._resumen('2026-11-19', 5849.68)                                    # +2,924.84 · día 1
        self._resumen('2026-11-19', 5849.68)                                    # fecha repetida: no se duplica
        self._resumen('2026-11-20', 0.0, orb='sin operaciones')                 # sin operaciones: no suma día
        self._resumen('2026-11-24', -1228.04)                                   # −614.02 · día 2
        self._resumen('2026-11-25', 6000.0)                                     # +3,000 → +5,310.82 ≥ 5,000 (meta lograda) · día 3
        self._resumen('2026-11-26', -1000.0)                                    # −500 → +4,810.82: cae bajo la meta · día 4
        self._resumen('2026-11-27', 600.0)                                      # +300 → +5,110.82 con 5 días → fase 1 aprobada
        self._resumen('2026-11-30', 100.0)                                      # hoy: todavía no cerró, no entra
        e = {}
        L = bot_nasdaq.backfill_ftmo_50k(e, dt.date(2026, 11, 30))
        s = e['ftmo_50k']
        self.assertEqual((s['fase'], s['dias'], s['base'], s['ultimo']), (2, 0, 55110.82, '2026-11-27'))
        self.assertEqual(e['historial_ftmo_50k'][-1], dict(fase=1, inicio='2026-11-19', fin='2026-11-27', resultado='aprobada', dias=5))
        self.assertTrue(any('lleva +5,311' in x and 'meta lograda' in x for x in L))       # el 25 llegó a la meta antes de los 4 días
        self.assertTrue(any('lleva +4,811' in x and 'meta lograda' not in x for x in L))   # el 26 cayó debajo: listo se recalcula
        self.assertEqual(sum('Sombra' in x for x in L), 6)

    def test_sombra_50k_idempotente(self):
        e = {}
        a = bot_nasdaq.s50_cerrar_dia(e, '2026-11-19', 2924.84, True)
        b = bot_nasdaq.s50_cerrar_dia(e, '2026-11-19', 2924.84, True)
        self.assertTrue(a); self.assertEqual(b, [])
        self.assertEqual((e['ftmo_50k']['eq'], e['ftmo_50k']['dias']), (52924.84, 1))
        self._resumen('2026-11-19', 5849.68)
        bot_nasdaq.backfill_ftmo_50k(e, dt.date(2026, 11, 20))                  # el backfill tampoco lo duplica
        self.assertEqual((e['ftmo_50k']['eq'], e['ftmo_50k']['dias']), (52924.84, 1))

    def test_sombra_50k_intradia_no_toca_100k(self):
        orig = bot_nasdaq.SOMBRA_50K; bot_nasdaq.SOMBRA_50K = True; self.addCleanup(setattr, bot_nasdaq, 'SOMBRA_50K', orig)   # = Tickmill + FTMO
        enviadas = []
        bot_nasdaq.mt5.order_send = MagicMock(side_effect=lambda r: enviadas.append(r))
        for R, quemado in ((10100.0, False), (-4700.0, True)):                  # meta: +5,050 ≥ +5,025 / freno: −2,350 ≤ −2,500 + 200
            e = {}; bot_nasdaq.s50_fase_nueva(e, 1, 50000.0, '2026-11-25')
            est = {'ftmo_50k': e['ftmo_50k'], 'dia': {'cerrado': False, 'eq_inicio': 100000.0, 'meta': 10000.0}}
            est['dia']['sombra_50k'] = bot_nasdaq.s50_dia(est)
            bot_nasdaq.s50_intradia(est, R)
            s50 = est['dia']['sombra_50k']
            self.assertEqual((s50['fijo'], s50['quemado']), (round(R / 2, 2), quemado))
            self.assertFalse(est['dia']['cerrado']); self.assertNotIn('quemado', est['dia']); self.assertNotIn('meta_ok', est['dia'])
            bot_nasdaq.s50_intradia(est, R * 3)                                 # ya congelado: no cambia
            self.assertEqual(s50['fijo'], round(R / 2, 2))
        self.assertEqual(enviadas, [])                                          # nunca manda ni cierra órdenes

    def test_soporte_real_50k_y_no_regresion_100k(self):
        orig = (bot_nasdaq.FTMO_INICIAL, bot_nasdaq.ESCALA_FTMO, bot_nasdaq.CONTRATOS, bot_nasdaq.ETAPA)
        self.addCleanup(lambda: setattr(bot_nasdaq, 'FTMO_INICIAL', orig[0]) or setattr(bot_nasdaq, 'ESCALA_FTMO', orig[1])
                        or setattr(bot_nasdaq, 'CONTRATOS', orig[2]) or setattr(bot_nasdaq, 'ETAPA', orig[3]))
        bot_nasdaq.ETAPA = 'reto'; info = self._info()                           # USTEC: 2 lotes = 1 MNQ
        def metas(ini, listo):
            bot_nasdaq.FTMO_INICIAL, bot_nasdaq.ESCALA_FTMO = ini, ini / 100000.0
            e = {'ftmo': dict(fase=1, inicio='2026-11-19', base=ini, cierre_prev=ini, dias=2, listo=listo)}
            return bot_nasdaq.ftmo_dia(e, ini + 0.0999 * ini, dt.date(2026, 11, 25))['meta']
        # 100K: exactamente como antes ($50 lograda / mínimo $100; lotes enteros por MNQ; relleno 2 lotes)
        bot_nasdaq.CONTRATOS = 6.0
        self.assertEqual((metas(100000.0, True), metas(100000.0, False)), (50.0, 100.0))
        viejo = lambda f: round(round(2 * round(6 * f) / 0.01) * 0.01, 8)            # fórmula de antes del cambio
        for f in (0.0, 0.26, 0.51, 0.75, 1.0, 1.24, 1.5, 2.0):
            n_o, n_r, lo, lr = bot_nasdaq.lotes_del_dia(info, f, f)
            self.assertEqual((n_o, lo), (round(6 * f), viejo(f)), f); self.assertIsInstance(n_o, int)
        self.assertEqual(bot_nasdaq.lotes_relleno(info), 2.0)
        # 50K: $25 / $50, 3 MNQ × capas en lotes directos, relleno 1 lote (0.5 MNQ)
        bot_nasdaq.CONTRATOS = 3.0
        self.assertEqual((metas(50000.0, True), metas(50000.0, False)), (25.0, 50.0))
        self.assertEqual(bot_nasdaq.lotes_del_dia(info, 0.51, 0.0)[2:], (3.06, 0.0))
        self.assertEqual(bot_nasdaq.lotes_del_dia(info, 1.0, 2.0)[2:], (6.0, 12.0))   # = la mitad de 100K (12 y 24 lotes)
        self.assertEqual(bot_nasdaq.lotes_relleno(info), 1.0)

    def test_relleno_reto_pagado_usa_el_minimo(self):
        orig = (bot_nasdaq.CUENTA, bot_nasdaq.ETAPA, bot_nasdaq.ESCALA_FTMO)
        self.addCleanup(lambda: setattr(bot_nasdaq, 'CUENTA', orig[0]) or setattr(bot_nasdaq, 'ETAPA', orig[1])
                        or setattr(bot_nasdaq, 'ESCALA_FTMO', orig[2]))
        bot_nasdaq.ESCALA_FTMO = 1.0; info = self._info()
        for cuenta, etapa, lotes in (('ftmo', 'fase1', 0.01), ('ftmo', 'fase2', 0.01), ('ftmo', 'reto', 2.0), ('tickmill', 'fase2', 2.0)):
            bot_nasdaq.CUENTA, bot_nasdaq.ETAPA = cuenta, etapa
            self.assertEqual(bot_nasdaq.lotes_relleno(info), lotes, (cuenta, etapa))
        bot_nasdaq.CUENTA, bot_nasdaq.ETAPA = 'ftmo', 'fase2'
        self.assertEqual(bot_nasdaq.lotes_relleno(self._info(volume_min=0.1, volume_step=0.01)), 0.1)   # respeta el mínimo del bróker
        self.assertEqual(bot_nasdaq.lotes_relleno(self._info(volume_min=0.01, volume_step=0.1)), 0.1)   # y el paso
        # el tamaño normal no cambia
        orig_c = bot_nasdaq.CONTRATOS; self.addCleanup(lambda: setattr(bot_nasdaq, 'CONTRATOS', orig_c)); bot_nasdaq.CONTRATOS = 6.0
        self.assertEqual(bot_nasdaq.lotes_del_dia(info, 0.77, 0.77)[2:], (10.0, 10.0))

    def test_audit012_relleno_minimo_sombra_sin_historial_y_colchon(self):
        orig = (bot_nasdaq.ESCALA_FTMO, bot_nasdaq.SOMBRA_50K)
        self.addCleanup(lambda: setattr(bot_nasdaq, 'ESCALA_FTMO', orig[0]) or setattr(bot_nasdaq, 'SOMBRA_50K', orig[1]))
        bot_nasdaq.ESCALA_FTMO = 0.5                                      # A1: símbolo de $20/pt/lote con mínimo 0.1 → 0.1 (antes 0.0)
        self.assertEqual(bot_nasdaq.lotes_relleno(self._info(trade_tick_value=0.2, volume_step=0.1, volume_min=0.1)), 0.1)
        e = {}; d = bot_nasdaq.s50_dia(e, dt.date(2026, 11, 25))         # A2: sin ftmo_50k ni bitácora → arranca la sombra
        self.assertEqual((e['ftmo_50k']['eq'], d['eq_inicio']), (50000.0, 50000.0))
        bot_nasdaq.SOMBRA_50K = True                                      # A3: con colchón de 100K $720 → 50K $360: frena en −$2,140
        est = {'ftmo_50k': e['ftmo_50k'], 'dia': {'cerrado': False, 'sombra_50k': d}}
        bot_nasdaq.s50_intradia(est, -4280.0, colchon=360.0)
        self.assertEqual((d['fijo'], d['quemado']), (-2140.0, True))

    def test_audit013_vigia_ftmo_cola_vieja_y_vm_apagada(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import vigia
        c = lambda i, st, ini: dict(id=i, status=st, conclusion=None, created_at=ini, updated_at=ini, display_title='Bot FTMO')
        ayer = c(1, 'queued', '2026-11-24T21:00:00Z')                       # de ayer: se cancela aunque sea temprano
        hoy = c(2, 'queued', '2026-11-25T14:45:00Z')                        # 9:45 NY
        corriendo = c(3, 'in_progress', '2026-11-25T14:45:00Z')
        manana = dt.datetime(2026, 11, 25, 8, 0, tzinfo=vigia.NY)
        self.assertEqual(vigia.cola_vieja(manana, [ayer, hoy, corriendo], set()), [1])
        tarde = dt.datetime(2026, 11, 25, 16, 10, tzinfo=vigia.NY)          # después de las 16:05 NY: cancela la de hoy también
        self.assertEqual(vigia.cola_vieja(tarde, [hoy, corriendo], set()), [2])
        self.assertEqual(vigia.cola_vieja(dt.datetime(2026, 11, 27, 13, 10, tzinfo=vigia.NY), [c(4, 'queued', '2026-11-27T17:40:00Z')], {'2026-11-27'}), [4])
        self.assertFalse(vigia.vm_apagada(dt.datetime(2026, 11, 25, 9, 55, tzinfo=vigia.NY), [hoy], set(), set()))   # 10 min: todavía no
        self.assertTrue(vigia.vm_apagada(dt.datetime(2026, 11, 25, 10, 5, tzinfo=vigia.NY), [hoy], set(), set()))    # 20 min en espera
        self.assertFalse(vigia.vm_apagada(dt.datetime(2026, 11, 25, 10, 5, tzinfo=vigia.NY), [corriendo], set(), set()))
        self.assertFalse(vigia.vm_apagada(dt.datetime(2026, 11, 26, 10, 5, tzinfo=vigia.NY), [hoy], {'2026-11-26'}, set()))

    def test_audit014_estado_ftmo_sin_login_se_reinicia(self):
        # A1: el estado de la prueba gratis (login null) no se hereda en la cuenta pagada; sí se conserva el de la misma cuenta y etapa
        viejo = {'fase': 1, 'dias': 1, 'cierre_prev': 97817.5, 'login': None, 'etapa': 'reto'}
        self.assertFalse(bot_nasdaq.ftmo_estado_es_de(viejo, 12345, 'fase1'))
        self.assertFalse(bot_nasdaq.ftmo_estado_es_de(viejo, 12345, 'reto'))
        self.assertFalse(bot_nasdaq.ftmo_estado_es_de({}, 12345, 'reto'))
        mio = dict(viejo, login=bot_nasdaq.id_cuenta(12345), etapa='fase1')
        self.assertTrue(bot_nasdaq.ftmo_estado_es_de(mio, 12345, 'fase1'))
        self.assertFalse(bot_nasdaq.ftmo_estado_es_de(mio, 12345, 'fase2'))      # cambio de etapa → reinicio
        self.assertFalse(bot_nasdaq.ftmo_estado_es_de(mio, 67890, 'fase1'))      # otra cuenta → reinicio

    def test_audit014_vigia_canceladas_no_cuentan_y_vm_prendida(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import vigia
        _p = patch.object(vigia, 'dia_cerrado', return_value=False); _p.start(); self.addCleanup(_p.stop)   # no depender del estado real del repo
        c = lambda i, st, ini: dict(id=i, status=st, conclusion=None, created_at=ini, updated_at=ini, display_title='Bot FTMO')
        diez = dt.datetime(2026, 11, 25, 10, 5, tzinfo=vigia.NY)
        # A6 (2): mañana en curso + tarde en cola por concurrencia hace 20 min → la VM está prendida, no hay aviso
        self.assertFalse(vigia.vm_apagada(diez, [c(1, 'in_progress', '2026-11-25T14:30:00Z'), c(2, 'queued', '2026-11-25T14:45:00Z')], set(), set()))
        # A6 (1): la corrida de ayer en cola se cancela y ya no provoca un falso «VM apagada» ni impide relanzar la de hoy
        llamadas = []
        ayer = c(7, 'queued', '2026-11-24T21:00:00Z')
        orig = vigia.gh, vigia.avisar_issue
        def gh(*a):
            llamadas.append(a)
            return json.dumps({'workflow_runs': [ayer]}) if a[0] == 'api' else ''
        vigia.gh, vigia.avisar_issue = gh, lambda *a: llamadas.append(('aviso',))
        try:
            vigia.vigilar_ftmo(diez, set(), set())
        finally:
            vigia.gh, vigia.avisar_issue = orig
        self.assertIn(('run', 'cancel', '7', '--repo', vigia.REPO), llamadas)
        self.assertNotIn(('aviso',), llamadas)
        self.assertTrue(any(a[:2] == ('workflow', 'run') for a in llamadas))      # relanza la de hoy

    def test_audit014_anterior_habil_salta_feriados(self):
        import contexto
        self.assertEqual(contexto.anterior_habil(dt.date(2026, 11, 27), {'2026-11-26'}), dt.date(2026, 11, 25))   # viernes tras Thanksgiving
        self.assertEqual(contexto.anterior_habil(dt.date(2026, 11, 30), {'2026-11-26'}), dt.date(2026, 11, 27))   # lunes → viernes
        self.assertIn('2026-11-26', contexto.feriados_bolsa())                                                    # lee los FERIADOS del bot

    def test_capas_en_sombra_no_cambian_el_tamano(self):
        # Decisión 24-nov (AUDIT_014/015): COT, VIX9D, NFP y cierre de ayer se anotan como «sombra» pero no cambian el tamaño;
        # gigantes sigue activo.
        self.assertEqual(bot_nasdaq.CAPAS_SOMBRA, {'cot', 'vix9d', 'nfp', 'cierre_ayer'})
        bot_nasdaq.CONTEXTO = {'marcas': {'fondos_semana': 'recortaron fuerte', 'empleo_nfp': True},
                               'reportes_ayer': [], 'reportes_hoy': []}
        f, nfp, mot = bot_nasdaq.factor_evento()
        self.assertEqual((f, nfp, mot), (1.0, True, []))
        self.assertIn('sombra', Path(bot_nasdaq.BITACORA).read_text(encoding='utf-8'))
        bot_nasdaq.CONTEXTO['reportes_ayer'] = [{'simbolo': 'NVDA', 'hora': 'después del cierre'}]
        f, _, mot = bot_nasdaq.factor_evento()
        self.assertEqual(f, bot_nasdaq.EVENTO_GIGANTES)                 # gigantes ×1.5, sin el ×0.5 del COT
        src = Path(bot_nasdaq.__file__).read_text(encoding='utf-8')       # las 4 ramas de tamaño consultan CAPAS_SOMBRA
        for capa in ('cot', 'vix9d', 'nfp', 'cierre_ayer'):
            self.assertIn(f"'{capa}' in CAPAS_SOMBRA", src)
        bot_nasdaq.CONTEXTO = {}

    def test_vigia_no_duplica_ftmo_cuando_tickmill_lo_va_a_lanzar(self):
        # 30-nov y 1-dic: a las 12:50 NY terminó el FTMO de la mañana y el vigía lo relanzó segundos antes que `lanzar_ftmo`.
        import vigia
        NY = vigia.NY
        ahora = dt.datetime(2026, 11, 30, 12, 50, tzinfo=NY)
        tk = lambda st, t, titulo='Bot Nasdaq (demo)': dict(status=st, conclusion=None, created_at=t, updated_at=t, display_title=titulo)
        self.assertTrue(vigia.tickmill_lanzara_ftmo(ahora, [tk('in_progress', '2026-11-30T17:40:10Z')]))       # tramo de la tarde recién creado
        self.assertFalse(vigia.tickmill_lanzara_ftmo(ahora, [tk('in_progress', '2026-11-30T14:45:00Z')]))      # el de la mañana, viejo
        self.assertFalse(vigia.tickmill_lanzara_ftmo(ahora, [tk('in_progress', '2026-11-30T17:40:10Z', 'Bot Nasdaq (relanzado por el vigia)')]))
        self.assertFalse(vigia.tickmill_lanzara_ftmo(ahora, [tk('completed', '2026-11-30T17:40:10Z')]))
        # el FTMO de la mañana (creado antes del tramo de la tarde) no cuenta como «ya lanzado»: el vigía sigue esperando
        self.assertTrue(vigia.tickmill_lanzara_ftmo(ahora, [tk('in_progress', '2026-11-30T17:40:10Z')],
                                                    [tk('completed', '2026-11-30T14:46:00Z', 'Bot FTMO')]))

    def test_vigia_relanza_ftmo_si_muere_tras_ser_lanzado_por_tickmill(self):
        # AUDIT_017 A2: Tickmill 9:45, lanzó el FTMO 9:46 y el FTMO murió 9:52 → a las 10:00 el vigía NO debe esperar
        import vigia
        _p = patch.object(vigia, 'dia_cerrado', return_value=False); _p.start(); self.addCleanup(_p.stop)   # no depender del estado real del repo
        ahora = dt.datetime(2026, 12, 2, 10, 0, tzinfo=vigia.NY)
        tk = lambda st, t, titulo: dict(status=st, conclusion=None, created_at=t, updated_at=t, display_title=titulo)
        tickmill = [tk('in_progress', '2026-12-02T14:45:00Z', 'Bot Nasdaq (demo)')]
        self.assertFalse(vigia.tickmill_lanzara_ftmo(ahora, tickmill, [tk('completed', '2026-12-02T14:46:00Z', 'Bot FTMO')]))
        # una corrida FTMO de prueba no cuenta como la que lanzó el tramo: sigue esperando a `lanzar_ftmo`
        self.assertTrue(vigia.tickmill_lanzara_ftmo(ahora, tickmill, [tk('completed', '2026-12-02T14:46:00Z', 'Bot FTMO (prueba)')]))
        # integración: vigilar_ftmo relanza
        corridas_ftmo = [dict(id=1, status='completed', conclusion='failure', created_at='2026-12-02T14:46:00Z',
                              updated_at='2026-12-02T14:52:00Z', display_title='Bot FTMO')]
        llamadas = []
        def gh(*a):
            llamadas.append(a)
            return json.dumps(dict(workflow_runs=corridas_ftmo)) if a[0] == 'api' else ''
        with patch.object(vigia, 'gh', side_effect=gh), patch.object(vigia, 'decidir', return_value=(True, 'no hay corrida activa')):
            vigia.vigilar_ftmo(ahora, set(), set(), tickmill)
        self.assertTrue(any(a[:3] == ('workflow', 'run', vigia.FLUJO_FTMO) for a in llamadas))

    def test_contexto_avisa_si_la_fuente_de_reportes_falla(self):
        import contexto
        with patch.object(contexto, 'bajar', return_value=b'{"status": {"rCode": 400}}'):
            with self.assertRaises(ValueError):
                contexto.reportes_nasdaq(dt.date(2026, 12, 1))
        with patch.object(contexto, 'bajar', return_value=b'{"data": null, "status": {"rCode": 400}}'):   # AUDIT_017 A4
            with self.assertRaises(ValueError):
                contexto.reportes_nasdaq(dt.date(2026, 12, 1))
        contexto.REPORTES_FILAS.clear()
        datos = b'{"data": {"rows": [{"symbol": "AVGO", "time": "time-after-hours"}, {"symbol": "XYZ"}]}}'
        with patch.object(contexto, 'bajar', return_value=datos):
            r = contexto.reportes_nasdaq(dt.date(2026, 12, 10))
        self.assertEqual([x['simbolo'] for x in r], ['AVGO'])
        self.assertEqual(contexto.REPORTES_FILAS['2026-12-10'], 2)

    def _sec(self, filas):
        """Respuesta de EDGAR de mentira: filas = [(form, items, acceptanceDateTime en UTC)]."""
        return json.dumps(dict(filings=dict(recent=dict(form=[f[0] for f in filas], items=[f[1] for f in filas], acceptanceDateTime=[f[2] for f in filas])))).encode()

    def _limpia_contexto(self):
        import contexto
        for x in (contexto.REPORTES_FILAS, contexto.FUENTE_REPORTES, contexto.FALLO_NASDAQ, contexto.SEC_CACHE, contexto.SEC_FALLAS, contexto.SEC_INICIO):
            x.clear()
        p = patch.dict(os.environ, SEC_CONTACTO='Prueba prueba@example.com'); p.start(); self.addCleanup(p.stop)
        return contexto

    def _con_sec(self, contexto, datos, nasdaq=TimeoutError('The read operation timed out')):
        """nasdaq.com falla y la SEC responde `datos` (dict símbolo → filas; las demás, vacías). Una excepción como valor hace fallar a esa empresa."""
        import io
        por_cik = {f'CIK{v:010d}': k for k, v in contexto.CIK.items()}
        def abrir(req, timeout=0):
            v = datos.get(por_cik[re.search(r'CIK\d{10}', req.full_url).group(0)], [])
            if isinstance(v, Exception):
                raise v
            return io.BytesIO(self._sec(v))
        return patch.object(contexto, 'bajar', side_effect=nasdaq), patch.object(contexto.urllib.request, 'urlopen', side_effect=abrir), patch.object(contexto.time, 'sleep')

    def test_sec_respalda_a_nasdaq(self):
        # casos reales: NFLX 20-ene-2026 16:01 NY, AVGO 9-dic-2026, entregas de Tesla 2-oct-2026, Costco 23-sep-2022 13:38 (trámite tardío)
        c = self._limpia_contexto()
        datos = dict(NFLX=[('8-K', '2.02,9.01', '2026-01-20T21:01:20.000Z')], TSLA=[('8-K', '2.02,9.01', '2026-10-02T13:04:00.000Z'), ('8-K', '2.02,9.01', '2026-01-28T21:05:00.000Z')],
                     COST=[('8-K', '2.02,9.01', '2022-09-23T17:38:00.000Z')], ASML=[('6-K', '', '2026-01-28T11:03:31.000Z'), ('6-K', '', '2026-04-23T12:47:08.000Z')],
                     PLTR=[('8-K', '2.02,9.01', '2022-05-09T10:50:00.000Z')], AAPL=[('8-K', '5.02', '2026-01-28T21:30:00.000Z')])
        p = self._con_sec(c, datos)
        with p[0] as bajar, p[1] as abrir, p[2]:
            self.assertEqual([(r['simbolo'], r['hora']) for r in c.reportes(dt.date(2026, 1, 20))], [('NFLX', 'time-after-hours')])
            self.assertEqual(sorted((r['simbolo'], r['hora']) for r in c.reportes(dt.date(2026, 1, 28))), [('ASML', 'time-pre-market'), ('TSLA', 'time-after-hours')])
            self.assertEqual(c.reportes(dt.date(2026, 10, 2)), [])       # entregas de Tesla: no es el reporte
            self.assertEqual(c.reportes(dt.date(2022, 9, 23)), [])       # en plena sesión: no
            self.assertEqual(c.reportes(dt.date(2026, 4, 23)), [])       # 6-K de la asamblea de ASML: no
            self.assertEqual([r['hora'] for r in c.reportes(dt.date(2022, 5, 9))], ['time-pre-market'])
            self.assertEqual(bajar.call_count, 1)                          # nasdaq.com se intenta una sola vez
            self.assertEqual(abrir.call_count, len(c.CIK))                 # una descarga por empresa
        self.assertEqual(set(c.FUENTE_REPORTES.values()), {'sec.gov'})

    def test_sin_contacto_no_se_consulta_a_la_sec(self):
        c = self._limpia_contexto()
        p = self._con_sec(c, {})
        with patch.dict(os.environ, SEC_CONTACTO=''), p[0], p[1] as abrir, p[2]:
            with self.assertRaisesRegex(RuntimeError, 'SEC_CONTACTO'):
                c.reportes(dt.date(2026, 1, 20))
            self.assertEqual(abrir.call_count, 0)

    def test_sec_manda_el_contacto_y_no_lo_filtra(self):
        c = self._limpia_contexto()
        p = self._con_sec(c, {k: OSError('403') for k in c.CIK})
        with p[0], p[1] as abrir, p[2]:
            with self.assertRaises(RuntimeError) as e:
                c.reportes(dt.date(2026, 1, 20))
        self.assertEqual(abrir.call_args[0][0].get_header('User-agent'), 'Prueba prueba@example.com')
        self.assertNotIn('example.com', str(e.exception))

    def test_sec_horario_de_verano(self):
        c = self._limpia_contexto()
        p = self._con_sec(c, dict(NVDA=[('8-K', '2.02,9.01', '2026-08-26T20:20:00.000Z')], MSFT=[('8-K', '2.02', '2026-07-30T01:00:00.000Z')]))
        with p[0], p[1], p[2]:
            self.assertEqual([r['simbolo'] for r in c.reportes(dt.date(2026, 8, 26))], ['NVDA'])     # 16:20 en verano
            self.assertEqual([r['simbolo'] for r in c.reportes(dt.date(2026, 7, 29))], ['MSFT'])     # 21:00 NY = día siguiente en UTC

    def test_si_fallan_las_dos_fuentes_queda_error(self):
        c = self._limpia_contexto()
        p = self._con_sec(c, {k: OSError('403') for k in c.CIK})
        with p[0], p[1] as abrir, p[2]:
            with self.assertRaises(RuntimeError):
                c.reportes(dt.date(2026, 1, 20))
            self.assertEqual(abrir.call_count, 3)                          # caída general: no gasta 14 esperas
            with self.assertRaises(RuntimeError):
                c.reportes(dt.date(2026, 1, 21))

    def test_sec_lenta_respeta_el_plazo(self):
        # AUDIT_002: la SEC responde a la primera y se cuelga con el resto (10 s cada una): se corta al agotar el plazo y las demás quedan como falla
        c = self._limpia_contexto()
        reloj = [0.0]
        p = self._con_sec(c, {})
        real = p[1].kwargs['side_effect']
        def lenta(req, timeout=0):
            if f'{c.CIK["NVDA"]:010d}' in req.full_url:
                return real(req, timeout)
            reloj[0] += timeout; raise TimeoutError('lenta')
        with p[0], patch.object(c.urllib.request, 'urlopen', side_effect=lenta) as abrir, p[2], patch.object(c.time, 'monotonic', side_effect=lambda: reloj[0]):
            self.assertEqual(c.reportes(dt.date(2026, 1, 20)), [])
            self.assertLessEqual(reloj[0], c.SEC_PLAZO + 10)
            n = abrir.call_count
            c.reportes(dt.date(2026, 1, 21))
            self.assertEqual(abrir.call_count, n)                          # la segunda fecha no vuelve a esperar
        self.assertEqual(set(c.SEC_FALLAS), set(c.CIK) - {'NVDA'})         # main() lo anota como «no se sabe si reportaron»

    def test_sec_puntos_con_espacios(self):
        import contexto
        self.assertTrue(contexto.es_reporte_sec('AAPL', '8-K', '9.01, 2.02', dt.datetime(2026, 1, 29, 16, 30)))
        self.assertFalse(contexto.es_reporte_sec('AAPL', '8-K', '12.02', dt.datetime(2026, 1, 29, 16, 30)))

    def test_sec_parcial_avisa_que_empresa_falto(self):
        import tempfile
        c = self._limpia_contexto()
        hoy = dt.datetime.now(c.NY).date(); ayer = c.anterior_habil(hoy)
        t = dt.datetime.combine(ayer, dt.time(16, 5), c.NY).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        p = self._con_sec(c, dict(NVDA=[('8-K', '2.02,9.01', t)], AMD=OSError('timeout')))
        with tempfile.TemporaryDirectory() as d, p[0], p[1], p[2], patch.object(c, 'HERE', d), patch.object(c, 'feriados_bolsa', return_value=set()), patch('builtins.print'):
            ayer2 = c.anterior_habil(hoy, set())
            c.main(); x = json.load(open(os.path.join(d, 'contexto', 'hoy.json'), encoding='utf-8'))
        if ayer2 == ayer:
            self.assertEqual(x['marcas']['gigantes_reportaron_ayer_tras_cierre'], ['NVDA'])
        self.assertIn('AMD', x['errores']['reportes']); self.assertNotIn('reportes_ayer', x['errores'])
        self.assertIn('TimeoutError', x['reportes_nasdaq_fallo'])

    def test_si_nasdaq_responde_no_se_usa_la_sec(self):
        c = self._limpia_contexto()
        with patch.object(c, 'bajar', return_value=b'{"data": {"rows": [{"symbol": "AVGO", "time": "time-after-hours"}]}}'), patch.object(c.urllib.request, 'urlopen', side_effect=AssertionError):
            self.assertEqual([r['simbolo'] for r in c.reportes(dt.date(2026, 12, 9))], ['AVGO'])
        self.assertEqual(c.FUENTE_REPORTES['2026-12-09'], 'nasdaq.com')

    def test_resumen_cuenta_contexto_incompleto(self):
        # AUDIT_017 A7: los avisos de «contexto incompleto» se cuentan aparte para que el resumen no diga solo «Sin errores»
        hoy = dt.datetime.now(bot_nasdaq.NY).date()
        self.assertEqual(bot_nasdaq.errores_del_dia(hoy), (0, []))
        bot_nasdaq.log('aviso', detalle='contexto incompleto (reportes_hoy): ValueError: respuesta inesperada')
        bot_nasdaq.log('aviso', detalle='contexto incompleto (vix): timeout')
        bot_nasdaq.log('aviso', detalle='otra cosa (no cuenta)')
        bot_nasdaq.log('error', detalle='algo falló')
        self.assertEqual(bot_nasdaq.errores_del_dia(hoy), (1, ['reportes_hoy', 'vix']))

    def test_medir_apertura_dias_incompletos_y_alerta_solo_por_rango(self):
        # AUDIT_017 A5: días con velas faltantes o sin ticks se descartan; vol30 (ticks del CFD) no dispara la alerta
        import medir_apertura as MA
        filas = []; rng = np.random.default_rng(7)
        dias = pd.bdate_range('2026-10-01', '2027-01-29')
        for i, d in enumerate(dias):
            n = 40 if i == 30 else 78                                    # un día incompleto
            for j in range(n):
                t = d + pd.Timedelta(hours=9, minutes=30 + 5*j)
                despues = d >= MA.INICIO_23_5
                vol = (1 if (despues and j < 6) else 100) if i != 31 else 0   # después del 23/5: ticks de apertura casi nulos; día 31 sin ticks
                a = rng.uniform(0.5, 1.5)                                  # rango aleatorio, misma distribución antes y después
                filas.append(dict(ny=t, open=100, high=100 + a, low=100 - a, close=100, tick_volume=vol))
        df = MA.medir(pd.DataFrame(filas))
        self.assertNotIn(dias[30], df.index)
        self.assertNotIn(dias[31], df.index)
        txt = MA.resumen(df)
        self.assertIn('**Alerta:** ninguna', txt)                       # vol30 cayó a ~0 pero no alerta; el rango/ATR no cambió

    def test_vigia_respeta_ftmo_apagado(self):
        import os, vigia
        for v, esperado in (('false', False), ('', False), ('true', True), ('TRUE', True)):
            with patch.dict(os.environ, {'FTMO_ACTIVO': v}):
                self.assertEqual(vigia.ftmo_activo(), esperado)

    def test_resumen_avisa_sin_contexto(self):
        # AUDIT_018 A1: «SIN CONTEXTO del día» también debe salir en el resumen.
        bot_nasdaq.log('aviso', detalle='SIN CONTEXTO del día (no llegó contexto/hoy.json): sin filtro de Fed por contexto ni gigantes')
        hoy = bot_nasdaq._fecha_ny_log(list(csv.DictReader(open(bot_nasdaq.BITACORA, encoding='utf-8')))[-1]['hora_UTC'])
        self.assertIn('todo el contexto', bot_nasdaq.errores_del_dia(hoy)[1])

    def test_cierre_por_noticias_solo_en_estandar_fondeada(self):
        hoy = dt.date(2026, 12, 16)
        fed = {'calendario': [], 'marcas': {'minutas_fed': True}}
        normal = {'calendario': [], 'marcas': {}}
        c13 = bot_nasdaq.T('13:50')
        with patch.object(bot_nasdaq, 'CUENTA', 'ftmo'), patch.object(bot_nasdaq, 'FTMO_TIPO', 'estandar'):
            with patch.object(bot_nasdaq, 'ETAPA', 'fondeada'):
                self.assertEqual(bot_nasdaq.cierre_por_noticias(fed, hoy), c13)
                self.assertEqual(bot_nasdaq.cierre_por_noticias({}, hoy), c13)                       # sin contexto: prudente
                self.assertEqual(bot_nasdaq.cierre_por_noticias(normal, dt.date(2026, 12, 9)), c13)  # FOMC propio
                self.assertEqual(bot_nasdaq.cierre_por_noticias(normal, dt.date(2026, 12, 30)), c13) # minutas: FOMC + 21 días
                self.assertIsNone(bot_nasdaq.cierre_por_noticias(normal, hoy))
                # AUDIT_019 A1: si falla solo el calendario, también cierra
                self.assertEqual(bot_nasdaq.cierre_por_noticias({'calendario': None, 'marcas': {}}, hoy), c13)
                self.assertEqual(bot_nasdaq.cierre_por_noticias({'calendario': [], 'errores': {'calendario': 'HTTP 429'}, 'marcas': {}}, hoy), c13)
            for etapa in ('fase1', 'fase2', 'reto'):                                                   # en las fases no hay restricción
                with patch.object(bot_nasdaq, 'ETAPA', etapa):
                    self.assertIsNone(bot_nasdaq.cierre_por_noticias(fed, hoy))
        with patch.object(bot_nasdaq, 'CUENTA', 'ftmo'), patch.object(bot_nasdaq, 'ETAPA', 'fondeada'):
            with patch.object(bot_nasdaq, 'FTMO_TIPO', 'swing'):
                self.assertIsNone(bot_nasdaq.cierre_por_noticias(fed, hoy))
            with patch.object(bot_nasdaq, 'FTMO_TIPO', 'otro'):                                      # desconocido: falla cerrado
                self.assertEqual(bot_nasdaq.cierre_por_noticias(fed, hoy), c13)

    def test_minutas_tres_semanas_despues_de_cada_fed(self):
        self.assertIn('2026-12-30', bot_nasdaq.MINUTAS)
        self.assertIn('2027-02-17', bot_nasdaq.MINUTAS)
        self.assertEqual(len(bot_nasdaq.MINUTAS), len(bot_nasdaq.FOMC))
        self.assertTrue(all(dt.date.fromisoformat(d).weekday() == 2 for d in bot_nasdaq.MINUTAS))   # miércoles

    def test_ventana_de_noticia_sin_ordenes(self):
        c = bot_nasdaq.T('13:50')
        self.assertFalse(bot_nasdaq.en_ventana_noticia(c, dt.time(13, 57, 15)))
        self.assertTrue(bot_nasdaq.en_ventana_noticia(c, dt.time(13, 57, 30)))
        self.assertTrue(bot_nasdaq.en_ventana_noticia(c, dt.time(14, 2, 0)))
        self.assertFalse(bot_nasdaq.en_ventana_noticia(c, dt.time(14, 2, 15)))
        self.assertFalse(bot_nasdaq.en_ventana_noticia(None, dt.time(14, 0)))
        self.assertLess(bot_nasdaq.CIERRE_NOTICIAS, bot_nasdaq.VENTANA_NOTICIA[0])

    def test_modo_netting(self):
        with patch.object(bot_nasdaq.mt5, 'ACCOUNT_MARGIN_MODE_RETAIL_HEDGING', 2, create=True):
            self.assertTrue(bot_nasdaq.modo_netting(types.SimpleNamespace(margin_mode=0)))   # retail netting
            self.assertTrue(bot_nasdaq.modo_netting(types.SimpleNamespace(margin_mode=1)))   # exchange (AUDIT_019 A4)
            self.assertFalse(bot_nasdaq.modo_netting(types.SimpleNamespace(margin_mode=2)))
            self.assertFalse(bot_nasdaq.modo_netting(types.SimpleNamespace()))              # sin dato: no frena (la prueba avisa)

    def test_vigia_no_relanza_si_el_dia_ya_cerro(self):
        import tempfile, os, vigia
        ahora = dt.datetime(2026, 12, 9, 13, 56, tzinfo=vigia.NY)
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, 'e.json')
            self.assertFalse(vigia.dia_cerrado(ahora, ruta))                                 # sin archivo
            with open(ruta, 'w', encoding='utf-8') as f:
                json.dump({'dia': {'resumido': '2026-12-09'}}, f)
            self.assertTrue(vigia.dia_cerrado(ahora, ruta))
            with open(ruta, 'w', encoding='utf-8') as f:
                json.dump({'dia': {'resumido': '2026-12-08'}}, f)
            self.assertFalse(vigia.dia_cerrado(ahora, ruta))

if __name__ == '__main__':
    unittest.main()
