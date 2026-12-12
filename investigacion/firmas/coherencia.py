"""Chequeo de que las reglas que usa el bot (firmas.PERFILES) son las mismas que usó la simulación (portafolio9.CFDS).
Uso: python investigacion/firmas/coherencia.py  → imprime la tabla y termina con error si algo no pega."""
import os, re, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, RAIZ)
import firmas

src = open(os.path.join(RAIZ, 'investigacion', 'escala', 'portafolio9.py'), encoding='utf-8').read()
bloque = src[src.index('BASE_CFD = dict('):src.index('FTMO_VIVAS')]          # solo las tablas de reglas (no corre la simulación)
ns = {'os': os}; exec(bloque, ns); CFDS = ns['CFDS']
SIM = {'ftmo': 'ftmo', 'audacity': 'audacity', 'the5ers': 't5', 'cti': 'cti', 'blueberry': 'blueberry', 'e8pro': 'e8pro', 'fn': 'fn25'}

filas, malos = [], []
for f, s in SIM.items():
    p, c = firmas.PERFILES[f], CFDS[s]
    pares = {
        'meta f1': (p['metas'][0], c['t1']),
        'meta f2': (p['metas'][1], None if c['una_fase'] else c['t2']),
        'diaria f1': (p['diaria'][0], c['dd_d1'] or c['dd_d']),
        'diaria fondeada': (p['diaria'][2], c['dd_d']),
        'máxima f1': (p['maxima'][0], c['maxdd1'] or c['maxdd']),
        'máxima fondeada': (p['maxima'][2], c['maxdd']),
        'días mín.': (p['dias_min'][0], c['dmin']),
        'día rentable 0.5%': (p['dia_rentable'] is not None, bool(c['buenos'])),
        'tope ganancia/día': (p['tope_dia'], c['cap_dia']),
    }
    for k, (a, b) in pares.items():
        ok = (a == b) if not isinstance(a, float) else (b is not None and abs(a - b) < 1e-9)
        filas.append(f'| {p["nombre"]} | {k} | {a} | {b} | {"✓" if ok else "✗"} |')
        if not ok:
            malos.append(f'{f}: {k} bot={a} simulación={b}')
print('| Firma | Regla | Bot (firmas.py) | Simulación (portafolio9.py) | Pega |\n|---|---|---|---|---|')
print('\n'.join(filas))
if malos:
    sys.exit('NO PEGA:\n' + '\n'.join(malos))
print('\nTodo pega: el bot opera con las mismas reglas que se simularon.')
