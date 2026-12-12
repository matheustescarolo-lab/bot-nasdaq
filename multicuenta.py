"""Multicuenta FTMO (rama multicuenta): corre el MISMO bot en varias cuentas FTMO reales a la vez, en un solo trabajo del
runner propio (un runner solo toma un trabajo a la vez, por eso no se usa una matriz de GitHub).

- Cuentas: variable FTMO_CUENTAS, p. ej. "ftmo,ftmo2,ftmo3,ftmo4". Una cuenta sin secretos se salta (no falla).
- Secretos por cuenta: FTMO_LOGIN/PASSWORD/SERVER (cuenta original), FTMO2_LOGIN/…, FTMO3_…, FTMO4_….
- Configuración por cuenta (variables del repo, opcionales): <ID>_ETAPA (fase1|fase2|fondeada), <ID>_MNQ, <ID>_INICIAL, <ID>_TIPO.
  La cuenta original usa las del flujo; una cuenta extra sin variables arranca en fase1, 100K y el MNQ base del flujo.
- Terminal: la cuenta original usa la instalación normal de MT5 de FTMO (como hoy). Cada cuenta extra usa una copia
  PORTABLE propia en C:\\MT5\\<id> (se crea una vez copiando la instalación), así cada terminal tiene sus datos y su sesión.
- Cada bot es un proceso aparte con su propio estado y bitácora (estado_nasdaq_<id>.json, bitacora_nasdaq_<id>.csv).
  Todas las cuentas operan en la MISMA dirección (mismo bot y mismos datos): nunca hay cobertura entre cuentas.
Uso: python multicuenta.py [--prueba]   (MT5_PATH = terminal de la cuenta original, lo pone el paso de instalación)"""
import os, sys, time, shutil, subprocess

RAIZ_PORTABLE = os.environ.get('MT5_RAIZ_PORTABLE', r'C:\MT5')


def prefijo(cid):
    return 'FTMO' if cid == 'ftmo' else cid.upper()               # ftmo2 -> FTMO2


def cuentas(env=os.environ):
    """Lista de (id, env del proceso) de las cuentas configuradas, sin abrir nada. Se prueba sin MetaTrader."""
    ids = [c.strip().lower() for c in (env.get('FTMO_CUENTAS') or 'ftmo').split(',') if c.strip()]
    vistos, out = set(), []
    for cid in ids:
        if cid in vistos or not (cid == 'ftmo' or (cid.startswith('ftmo') and cid[4:].isdigit())):
            continue
        vistos.add(cid); p = prefijo(cid)
        login = (env.get(f'{p}_LOGIN') or '').strip()
        if not login:
            print(f'{cid}: sin secretos {p}_LOGIN, se salta'); continue
        e = {'BOT_CUENTA': cid, 'BOT_MODO': 'ftmo',
             'MT5_LOGIN': login, 'MT5_PASSWORD': env.get(f'{p}_PASSWORD', ''), 'MT5_SERVER': env.get(f'{p}_SERVER', '')}
        # La cuenta original hereda la configuración del flujo (BOT_*). Una cuenta extra sin variable propia arranca en
        # fase1 con 100K: nunca hereda la etapa de la original (podría estar en fase2 o fondeada).
        defecto = {'BOT_FTMO_ETAPA': 'fase1', 'BOT_FTMO_INICIAL': '100000', 'BOT_MNQ': env.get('BOT_MNQ', '6'), 'BOT_FTMO_TIPO': 'estandar'}
        for clave, var in (('BOT_FTMO_ETAPA', 'ETAPA'), ('BOT_MNQ', 'MNQ'), ('BOT_FTMO_INICIAL', 'INICIAL'), ('BOT_FTMO_TIPO', 'TIPO')):
            v = env.get(f'{p}_{var}') or (env.get(clave) if cid == 'ftmo' else defecto[clave])
            if v: e[clave] = v
        if cid != 'ftmo':
            e['MT5_PATH'] = os.path.join(RAIZ_PORTABLE, cid, 'terminal64.exe'); e['MT5_PORTABLE'] = '1'
        out.append((cid, e))
    return out


def preparar_terminal(cid, e):
    """Crea la copia portable (una vez) y abre la terminal con la cuenta y Algo Trading activado."""
    exe = e.get('MT5_PATH') or os.environ.get('MT5_PATH', '')
    if cid != 'ftmo' and not os.path.exists(exe):
        orig = os.environ.get('MT5_PATH', '')                     # AUDIT_001 A5
        if not orig or not os.path.exists(orig):
            raise RuntimeError(f'{cid}: no encuentro la terminal de FTMO instalada (MT5_PATH) para copiarla')
        base = os.path.dirname(orig)
        print(f'{cid}: creando terminal portable en {os.path.dirname(exe)}')
        shutil.copytree(base, os.path.dirname(exe), dirs_exist_ok=True)
    ini = os.path.join(os.environ.get('RUNNER_TEMP', '.'), f'inicio_{cid}.ini')
    txt = (f"[Common]\r\nLogin={e['MT5_LOGIN']}\r\nPassword={e['MT5_PASSWORD']}\r\nServer={e['MT5_SERVER']}\r\n"
           "[Experts]\r\nAllowLiveTrading=1\r\nAllowDllImport=0\r\nEnabled=1\r\nAccount=0\r\nProfile=0\r\n")
    with open(ini, 'w', encoding='utf-16') as f: f.write(txt)
    args = [exe, f'/config:{ini}'] + (['/portable'] if cid != 'ftmo' else [])
    try:
        p = subprocess.Popen(args)
    except Exception:
        os.remove(ini); raise
    return p, ini


def borrar_ini(terminales):
    for _, ini in terminales:
        try: os.remove(ini)
        except OSError: pass


def main():
    lista = cuentas()
    if not lista:
        print('Ninguna cuenta FTMO configurada'); return 0
    terminales = []
    try:
        for cid, e in lista:
            p, ini = None, None
            try:
                p, ini = preparar_terminal(cid, e)
            finally:
                if ini: terminales.append((p, ini))
        time.sleep(60)
        borrar_ini(terminales)                                      # el .ini lleva la contraseña: se borra en cuanto abre
        procs = []
        for cid, e in lista:
            env = {**os.environ, **e, 'PYTHONIOENCODING': 'utf-8'}
            for k in [k for k in env if k.startswith('FTMO') and k.endswith(('_LOGIN', '_PASSWORD', '_SERVER'))]:
                env.pop(k)                                          # AUDIT_001 A4: cada proceso solo ve SU cuenta (MT5_*)
            log = open(f'salida_{cid}.log', 'w', encoding='utf-8')
            procs.append((cid, subprocess.Popen([sys.executable, 'bot_nasdaq.py'] + (['--prueba'] if '--prueba' in sys.argv else []),
                                                env=env, stdout=log, stderr=subprocess.STDOUT), log))
            time.sleep(5)                                           # no arrancan todos en el mismo segundo
        malos = []
        for cid, p, log in procs:
            p.wait(); log.close()
            with open(f'salida_{cid}.log', encoding='utf-8', errors='replace') as f:
                print(f'===== {cid} =====\n' + f.read())
            if p.returncode: malos.append(cid)
        if malos:
            print(f'::error::Cuentas con error: {", ".join(malos)}'); return 1
        return 0
    finally:
        borrar_ini(terminales)                                      # AUDIT_001 A2: también si algo falló al arrancar
        for p, ini in terminales:
            if p.poll() is None:
                p.terminate()


if __name__ == '__main__':
    sys.exit(main())
