"""¿La mejora de la «manga» P8 se consigue igual subiendo el tamaño del bot? (10-dic-2026). Mismo simulador que suma_chica.py."""
import numpy as np
src = open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]; exec(src)
starts = np.arange(0, N - H, 2); mid = fechas[N//2]; h1 = np.array([fechas[s] < mid for s in starts])
print('| Tamaño fase1/fase2/fondeada | Neto 12 m promedio | Mediana | Pierde dinero | Fondeado ≤6 m | Mediana 1.ª / 2.ª mitad |\n|---|---|---|---|---|---|')
import sys, os
PEN = float(os.environ.get("PEN", "14"))
for t1, t2, tf in [tuple(map(int, x.split("/"))) for x in sys.argv[1:]]:
    Rr = [anio(s, t1, t2, tf, PEN) for s in starts]
    v = np.array([r[0] for r in Rr]); fd = np.array([r[1] if r[1] is not None else 9999 for r in Rr])
    print(f'| {t1}/{t2}/{tf} | ${v.mean():,.0f} | ${np.median(v):,.0f} | {np.mean(v < 0):.0%} | {np.mean(fd <= 126):.0%} | ${np.median(v[h1]):,.0f} / ${np.median(v[~h1]):,.0f} |', flush=True)
