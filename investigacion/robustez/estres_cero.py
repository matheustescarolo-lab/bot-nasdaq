"""Complemento (añadido después del pre-registro, ver RESULTADO.md): fricción 39.6 = ventaja exactamente cero."""
import numpy as np, ftmo_plan_intradia as F
starts = np.arange(0, F.N - F.H, 2); Rr = [F.anio(s, 6, 6, 6, 39.6) for s in starts]; v = np.array([r[0] for r in Rr])
fd = np.array([r[1] if r[1] is not None else 9999 for r in Rr])
print(f'| 39.6 (cero) | ${v.mean():,.0f} | ${np.median(v):,.0f} | {np.mean(v < 0):.0%} | ${np.percentile(v, 5):,.0f} | {np.mean(fd <= 252):.0%} |')
