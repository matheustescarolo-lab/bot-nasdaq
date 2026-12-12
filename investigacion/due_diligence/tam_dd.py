import numpy as np, math
exec(open('ftmo_plan_intradia.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0])
starts = np.arange(0, N - H, 2); mid = fechas[N//2]; h1 = np.array([fechas[s] < mid for s in starts])
print('| Escenario | MNQ por fase | Promedio 12 m | Mediana | Pierde | Fondeado ≤6 m | Mediana 1.ª / 2.ª mitad |\n|---|---|---|---|---|---|---|')
for esc, pen in (('realista', 14.0), ('mitad', 19.5), ('ventaja débil (−$30)', 30.0)):
    for t in (2, 3, 4, 5, 6):
        R = [anio(s, t, t, t, pen) for s in starts]; v = np.array([r[0] for r in R]); fd = np.array([r[1] if r[1] is not None else 9999 for r in R])
        print(f'| {esc} | {t}/{t}/{t} | ${v.mean():,.0f} | ${np.median(v):,.0f} | {np.mean(v < 0):.0%} | {np.mean(fd <= 126):.0%} | ${np.median(v[h1]):,.0f} / ${np.median(v[~h1]):,.0f} |', flush=True)
