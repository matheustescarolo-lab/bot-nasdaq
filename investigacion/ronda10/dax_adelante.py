"""Prueba hacia adelante en papel del DAX ORB (ver ADELANTE.md). Lee extra/de40_m5_tickmill.csv y anota desde el 14-dic-2026. No opera."""
import os, sys, numpy as np, pandas as pd
aqui = os.path.dirname(os.path.abspath(__file__)); raiz = os.path.join(aqui, '..', '..')
argv0 = sys.argv; sys.argv = [argv0[0], raiz]; G = {}
exec(open(os.path.join(aqui, 'multimercado.py'), encoding='utf-8').read().split("if __name__ == '__main__':")[0], G); sys.argv = argv0
tk = pd.read_csv(os.path.join(raiz, 'extra', 'de40_m5_tickmill.csv'), parse_dates=['ny']).set_index('ny')[['open', 'high', 'low', 'close']]
dias, _ = G['sesiones'](tk, 'NY', 'Europe/Berlin', '09:00', '17:30')
filas = [{'fecha': d.date(), 'm15_be025': G['orb'](g, 15, 0.25, 0.008), 'm30_sin_be': G['orb'](g, 30, None, 0.008)}
         for d, g in sorted(dias.items()) if d >= pd.Timestamp('2026-12-14')]
out = pd.DataFrame(filas, columns=['fecha', 'm15_be025', 'm30_sin_be']); out.to_csv(os.path.join(aqui, 'adelante.csv'), index=False)
if len(out):
    a, b = out.m15_be025.values, out.m30_sin_be.values
    t = a.mean()/a.std(ddof=1)*np.sqrt(len(a)) if len(a) > 1 and a.std() > 0 else 0.0
    print(f'DAX hacia adelante: {len(out)}/120 sesiones · m15 {a.mean()*1e4:+.2f} bp/día (t {t:+.1f}) · m30 sin BE {b.mean()*1e4:+.2f} bp/día')
else:
    print('DAX hacia adelante: todavía sin sesiones desde el 14-dic-2026')
