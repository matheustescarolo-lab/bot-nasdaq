"""Pruebas de la rama multicuenta: configuración de cuentas (sin MetaTrader) y vigía con varias cuentas."""
import json, os, sys, tempfile, datetime as dt, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import multicuenta as mc
import vigia


class TestCuentas(unittest.TestCase):
    def test_sin_variable_es_la_cuenta_original(self):
        env = {'FTMO_LOGIN': '1', 'FTMO_PASSWORD': 'x', 'FTMO_SERVER': 's', 'BOT_FTMO_ETAPA': 'fase2', 'BOT_MNQ': '6'}
        r = mc.cuentas(env)
        self.assertEqual([c for c, _ in r], ['ftmo'])
        e = r[0][1]
        self.assertEqual(e['BOT_CUENTA'], 'ftmo'); self.assertEqual(e['BOT_FTMO_ETAPA'], 'fase2')
        self.assertNotIn('MT5_PATH', e)                              # la original usa la terminal instalada, como hoy

    def test_cuentas_extra_y_sin_secretos(self):
        env = {'FTMO_CUENTAS': 'ftmo, ftmo2,ftmo3,ftmo3,otra,ftmo4', 'BOT_FTMO_ETAPA': 'fondeada', 'BOT_MNQ': '6',
               'FTMO_LOGIN': '1', 'FTMO2_LOGIN': '2', 'FTMO2_PASSWORD': 'p2', 'FTMO2_SERVER': 'FTMO-Demo',
               'FTMO3_LOGIN': '3', 'FTMO3_ETAPA': 'fase2', 'FTMO3_MNQ': '5'}
        r = dict(mc.cuentas(env))
        self.assertEqual(list(r), ['ftmo', 'ftmo2', 'ftmo3'])        # ftmo4 sin secretos y «otra» inválida se saltan
        self.assertEqual(r['ftmo2']['BOT_FTMO_ETAPA'], 'fase1')      # una extra NO hereda la etapa de la original
        self.assertEqual(r['ftmo2']['BOT_FTMO_INICIAL'], '100000')
        self.assertEqual(r['ftmo2']['MT5_PASSWORD'], 'p2'); self.assertEqual(r['ftmo2']['MT5_PORTABLE'], '1')
        self.assertTrue(r['ftmo2']['MT5_PATH'].endswith(os.path.join('ftmo2', 'terminal64.exe')))
        self.assertEqual(r['ftmo3']['BOT_FTMO_ETAPA'], 'fase2'); self.assertEqual(r['ftmo3']['BOT_MNQ'], '5')
        self.assertEqual(r['ftmo']['BOT_FTMO_ETAPA'], 'fondeada')
        self.assertEqual(r['ftmo2']['BOT_FTMO_TIPO'], 'estandar')    # AUDIT_001 A3


class TestVigiaMulticuenta(unittest.TestCase):
    def _estado(self, d, nombre, fecha, resumido):
        with open(os.path.join(d, nombre), 'w', encoding='utf-8') as f:
            json.dump({'dia': {'fecha': fecha, **({'resumido': fecha} if resumido else {})}}, f)

    def test_dia_cerrado_espera_a_todas_las_cuentas_de_hoy(self):
        hoy = dt.datetime(2027, 1, 12, 14, 0)
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, 'estado_nasdaq_ftmo.json')
            self._estado(d, 'estado_nasdaq_ftmo.json', '2027-01-12', True)
            self._estado(d, 'estado_nasdaq_ftmo2.json', '2027-01-11', False)    # no operó hoy: no cuenta
            self.assertTrue(vigia.dia_cerrado(hoy, ruta))
            self._estado(d, 'estado_nasdaq_ftmo3.json', '2027-01-12', False)    # operó hoy y no resumió: relanzar
            self.assertFalse(vigia.dia_cerrado(hoy, ruta))
            self._estado(d, 'estado_nasdaq_ftmo3.json', '2027-01-12', True)
            self.assertTrue(vigia.dia_cerrado(hoy, ruta))
            self._estado(d, 'estado_nasdaq_ftmo.json', '2027-01-12', False)
            self.assertFalse(vigia.dia_cerrado(hoy, ruta))
            self._estado(d, 'estado_nasdaq_ftmo.json', '2027-01-09', False)    # AUDIT_001 A1: la original ya no opera
            self.assertTrue(vigia.dia_cerrado(hoy, ruta))
            for n in ('estado_nasdaq_ftmo2.json', 'estado_nasdaq_ftmo3.json'):
                self._estado(d, n, '2027-01-11', False)
            self.assertFalse(vigia.dia_cerrado(hoy, ruta))                     # nadie operó hoy: no está cerrado


class TestBotCuenta(unittest.TestCase):
    def test_es_ftmo_y_etiqueta(self):
        import importlib, types
        if 'MetaTrader5' not in sys.modules:
            import tests.test_bot  # noqa: F401  (instala el mock de MetaTrader5)
        for cid, es, et in (('ftmo', True, ''), ('ftmo2', True, ' 2'), ('tickmill', False, ''), ('lucid', False, '')):
            os.environ['BOT_CUENTA'] = cid
            import bot_nasdaq; importlib.reload(bot_nasdaq)
            self.assertEqual(bot_nasdaq.ES_FTMO, es, cid)
            if es: self.assertEqual(bot_nasdaq.ETIQUETA, et); self.assertEqual(bot_nasdaq.MODO, 'ftmo')
        os.environ.pop('BOT_CUENTA', None); importlib.reload(bot_nasdaq)


if __name__ == '__main__':
    unittest.main()
