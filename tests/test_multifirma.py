"""Pruebas de la rama multifirma: reglas por firma (firmas.py) dentro del bot y del lanzador multicuenta."""
import datetime as dt, os, sys, unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tests.test_bot  # noqa: F401  (instala el mock de MetaTrader5)
import bot_nasdaq as b
import firmas
import multicuenta as mc


class TestPerfiles(unittest.TestCase):
    def test_firma_de(self):
        for c, f in (('ftmo', 'ftmo'), ('ftmo4', 'ftmo'), ('cti2', 'cti'), ('the5ers1', 'the5ers'), ('e8pro1', 'e8pro'),
                     ('fn1', 'fn'), ('audacity1', 'audacity'), ('blueberry1', 'blueberry'), ('tickmill', None), ('lucid', None)):
            self.assertEqual(firmas.firma_de(c), f, c)

    def test_coherencia(self):
        for n, p in firmas.PERFILES.items():
            for i in range(3):
                self.assertLess(p['diaria'][i], p['maxima'][i] + 1e-9, n)
            self.assertIsNotNone(p['metas'][0], n)
        self.assertEqual(firmas.PERFILES['audacity']['maxima'][0], 0.15)
        self.assertTrue(firmas.una_fase(firmas.PERFILES['e8pro']))


class TestBotFirmas(unittest.TestCase):
    def setUp(self):
        self.tmp = Path('/tmp/test_multifirma'); self.tmp.mkdir(exist_ok=True)
        self.orig = (b.ESTADO, b.BITACORA, b.CUENTA, b.ETAPA, b.FTMO_INICIAL, list(b.VENTANAS_HOY))
        b.ESTADO = str(self.tmp / 'estado.json'); b.BITACORA = str(self.tmp / 'bitacora.csv'); b.FTMO_INICIAL = 100000.0
        for f in (b.ESTADO, b.BITACORA):
            if Path(f).exists(): Path(f).unlink()

    def tearDown(self):
        b.ESTADO, b.BITACORA, b.CUENTA, b.ETAPA, b.FTMO_INICIAL, v = self.orig
        b.VENTANAS_HOY[:] = v

    def _f(self, fase=1, dias=0, base=100000.0, prev=100000.0):
        return {'ftmo': dict(fase=fase, inicio='2027-01-04', base=base, cierre_prev=prev, dias=dias, listo=False, login=1, etapa=b.ETAPA)}

    def test_ftmo_igual_que_antes(self):
        b.CUENTA, b.ETAPA = 'ftmo', 'fase1'
        d = b.ftmo_dia(self._f(), 100000.0, dt.date(2027, 1, 4))
        self.assertEqual(d['piso'], 95000.0); self.assertEqual(d['obj'], 110000.0)

    def test_audacity_limites_por_fase(self):
        b.CUENTA, b.ETAPA = 'audacity1', 'fase1'
        d = b.ftmo_dia(self._f(), 100000.0, dt.date(2027, 1, 4))
        self.assertEqual(d['piso'], 92500.0)                       # fase 1: 7.5% diario
        d = b.ftmo_dia(self._f(base=100000.0), 86000.0, dt.date(2027, 1, 4))
        self.assertEqual(d['piso'], 85000.0)                       # fase 1: 15% máximo
        b.ETAPA = 'fondeada'
        d = b.ftmo_dia(self._f(), 100000.0, dt.date(2027, 1, 4))
        self.assertEqual(d['piso'], 95000.0); self.assertEqual(d['meta'], 1e12)

    def test_e8_tope_diario_y_una_fase(self):
        b.CUENTA, b.ETAPA = 'e8pro1', 'fase1'
        d = b.ftmo_dia(self._f(), 100000.0, dt.date(2027, 1, 4))
        self.assertEqual(d['meta'], 2000.0); self.assertEqual(d['piso'], 97500.0); self.assertEqual(d['obj'], 108000.0)
        b.ETAPA = 'fondeada'
        self.assertEqual(b.ftmo_dia(self._f(), 100000.0, dt.date(2027, 1, 4))['meta'], 2000.0)   # también fondeada

    def test_the5ers_solo_cuenta_dias_rentables(self):
        b.CUENTA, b.ETAPA = 'the5ers1', 'fase1'
        b.guardar_estado(self._f())
        b.ftmo_cierre(100300.0, dt.date(2027, 1, 4), opero=True)     # +0.3%: no cuenta
        self.assertEqual(b.leer_estado()['ftmo']['dias'], 0)
        b.ftmo_cierre(100900.0, dt.date(2027, 1, 5), opero=True)     # +0.6% sobre el cierre de ayer: cuenta
        self.assertEqual(b.leer_estado()['ftmo']['dias'], 1)
        f = b.leer_estado(); f['ftmo']['listo'] = True; b.guardar_estado(f)
        d = b.ftmo_dia(b.leer_estado(), 110000.0, dt.date(2027, 1, 6))
        self.assertAlmostEqual(d['meta'], 550.0)                    # relleno: apunta a +0.55% con tamaño normal

    def test_ftmo_cuenta_dias_operados(self):
        b.CUENTA, b.ETAPA = 'ftmo', 'fase1'
        b.guardar_estado(self._f())
        b.ftmo_cierre(100100.0, dt.date(2027, 1, 4), opero=True)
        self.assertEqual(b.leer_estado()['ftmo']['dias'], 1)

    def test_blueberry_aprueba_con_8_y_3_dias(self):
        b.CUENTA, b.ETAPA = 'blueberry1', 'fase1'
        b.guardar_estado(self._f(dias=2))
        b.ftmo_cierre(108100.0, dt.date(2027, 1, 6), opero=True)
        self.assertTrue(b.leer_estado()['ftmo'].get('aprobada'))

    def test_noticias_ftmo_solo_en_ftmo(self):
        b.CUENTA, b.ETAPA = 'the5ers1', 'fondeada'
        self.assertIsNone(b.cierre_por_noticias({'calendario': [], 'marcas': {'decision_fed': True}}, dt.date(2027, 1, 27)))

    def test_ventanas_alto_impacto(self):
        c = {'calendario': [dict(hora_ny='08:30', impacto='High'), dict(hora_ny='10:00', impacto='High'),
                            dict(hora_ny='11:00', impacto='Medium'), dict(hora_ny='14:00', impacto='High')]}
        v = b.ventanas_alto_impacto(c)
        self.assertEqual(v, [(dt.time(9, 57, 30), dt.time(10, 2, 15)), (dt.time(13, 57, 30), dt.time(14, 2, 15))])
        self.assertEqual(len(b.ventanas_alto_impacto({'calendario': None})), 2)
        self.assertEqual(len(b.ventanas_alto_impacto({'calendario': [dict(hora_ny='10:00', impacto='High')] * 2})), 1)          # sin calendario: 10:00 y 14:00
        b.VENTANAS_HOY[:] = v
        self.assertFalse(b.en_ventana_noticia(None, dt.time(10, 1)))     # The5ers solo prohíbe abrir: cerrar y el freno siguen
        with patch.object(b, 'ahora_ny', return_value=dt.datetime(2027, 1, 6, 10, 1)):
            self.assertTrue(b.bloquea_entrada('orb'))
        with patch.object(b, 'ahora_ny', return_value=dt.datetime(2027, 1, 6, 9, 56, 30)):
            self.assertFalse(b.bloquea_entrada('ruido')); self.assertTrue(b.bloquea_entrada('orb', pendiente=True))
        with patch.object(b, 'ahora_ny', return_value=dt.datetime(2027, 1, 6, 10, 3)):
            self.assertFalse(b.bloquea_entrada('orb', pendiente=True))
        self.assertTrue(b.ventana_proxima(dt.time(9, 56, 30), 90))
        self.assertFalse(b.ventana_proxima(dt.time(9, 50), 90))

    def test_ruptura_tick(self):
        info = MagicMock(point=0.01)
        self.assertEqual(b.ruptura_tick(info, MagicMock(bid=100.5, ask=101.02), 101.0, 99.0), 1)
        self.assertEqual(b.ruptura_tick(info, MagicMock(bid=98.98, ask=99.2), 101.0, 99.0), -1)
        self.assertEqual(b.ruptura_tick(info, MagicMock(bid=100.0, ask=100.1), 101.0, 99.0), 0)
        self.assertEqual(b.ruptura_tick(info, None, 101.0, 99.0), 0)
        self.assertEqual(b.ruptura_tick(info, MagicMock(bid=98.0, ask=102.0), 101.0, 99.0), 0)      # cruza ambos lados
        self.assertEqual(b.ruptura_tick(MagicMock(point=0.25), MagicMock(bid=21020.0, ask=21021.0), 21000.0, 20900.0), 1)
        self.assertEqual(b.ruptura_tick(MagicMock(point=0.25), MagicMock(bid=21030.0, ask=21031.0), 21000.0, 20900.0), 0)   # +0.15%: lejos


class TestMulticuentaFirmas(unittest.TestCase):
    def test_cuentas_de_varias_firmas(self):
        env = {'FTMO_CUENTAS': 'ftmo,cti1,the5ers1,fn1,cti,lucid1,e8pro1', 'BOT_MNQ': '6', 'BOT_FTMO_ETAPA': 'fondeada',
               'FTMO_LOGIN': '1', 'CTI1_LOGIN': '2', 'THE5ERS1_LOGIN': '3', 'THE5ERS1_ETAPA': 'fase2', 'FN1_LOGIN': '4', 'CTI_LOGIN': '9',
               'LUCID1_LOGIN': '8'}
        r = dict(mc.cuentas(env))
        self.assertEqual(list(r), ['ftmo', 'cti1', 'the5ers1', 'fn1'])     # «cti» sin número, lucid (no es firma del bot) y e8pro1 sin secretos: fuera
        self.assertEqual(r['cti1']['BOT_FTMO_ETAPA'], 'fase1'); self.assertEqual(r['the5ers1']['BOT_FTMO_ETAPA'], 'fase2')
        self.assertEqual(r['fn1']['BOT_FTMO_INICIAL'], '25000'); self.assertEqual(r['fn1']['BOT_MNQ'], '1.5')
        self.assertEqual(r['cti1']['BOT_MNQ'], '6'); self.assertEqual(r['ftmo']['BOT_FTMO_ETAPA'], 'fondeada')
        self.assertTrue(r['the5ers1']['MT5_PATH'].endswith(os.path.join('the5ers1', 'terminal64.exe')))


if __name__ == '__main__':
    unittest.main()


class TestCoherencia(unittest.TestCase):
    def test_bot_y_simulacion_pegan(self):
        import subprocess
        r = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / 'investigacion' / 'firmas' / 'coherencia.py')],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-800:] + r.stderr[-800:])


class TestAudit003(unittest.TestCase):
    def test_guardia_ip_solo_ftmo(self):
        orig = b.CUENTA
        try:
            for cuenta, revisa in (('ftmo2', True), ('cti1', False), ('the5ers1', False)):
                b.CUENTA = cuenta
                with patch.object(b, 'pais_ip', return_value='MX') as m:
                    b.guardia_ip()
                self.assertEqual(m.called, revisa, cuenta)
        finally:
            b.CUENTA = orig


class TestRevisionClaude(unittest.TestCase):
    def test_mnq_extra_no_hereda_escalado_de_la_original(self):
        env = {'FTMO_CUENTAS': 'ftmo,ftmo2,fn1', 'BOT_MNQ': '12', 'FTMO_LOGIN': '1', 'FTMO2_LOGIN': '2', 'FN1_LOGIN': '3'}
        r = dict(mc.cuentas(env))
        self.assertEqual(r['ftmo']['BOT_MNQ'], '12'); self.assertEqual(r['ftmo2']['BOT_MNQ'], '6'); self.assertEqual(r['fn1']['BOT_MNQ'], '1.5')
