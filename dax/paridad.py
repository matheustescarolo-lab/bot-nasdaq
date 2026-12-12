"""Comprueba que dax.simular da lo mismo que el backtest de la ronda 10 (orb m=15, BE 0.25%) en todos los días de HistData."""
import sys, os, numpy as np, pandas as pd
D = sys.argv[1]; aqui = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, aqui)
import dax
sys.argv = [sys.argv[0], D]; G = {}
exec(open(os.path.join(aqui, '..', 'investigacion', 'ronda10', 'multimercado.py')).read().split("if __name__ == '__main__':")[0], G)
x = G['leer']('grxeur'); dias, _ = G['sesiones'](x, 'NY', 'Europe/Berlin', '09:00', '17:30')
a, b = [], []
for d, g in dias.items():
    a.append(G['orb'](g, 15, 0.25, 0.008)); b.append(dax.simular(g.rename(columns={'open': 'o', 'high': 'h', 'low': 'l', 'close': 'c'}), 0.00008)[0])
a, b = np.array(a), np.array(b)
print(f'días {len(a)} · iguales {np.mean(np.isclose(a, b, atol=1e-12)):.2%} · medias {a.mean()*1e4:+.3f} / {b.mean()*1e4:+.3f} bp')
