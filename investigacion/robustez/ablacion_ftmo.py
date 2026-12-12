"""Paso 3b: las piezas «no aporta» en el simulador FTMO (12 meses, 6/6/6, arranques cada 2 días)."""
import pickle, numpy as np
import ftmo_plan_intradia as F, reglas as R
V = pickle.load(open('rg_var.pkl', 'rb')); S = ('cot', 'r9', 'nfp', 'pay')
BASE = dict(Co=F.Co, Wo=F.Wo, Cr=F.Cr, Wr=F.Wr, MO=F.MO, MR=F.MR)
def caso(nom):
    d = dict(BASE)
    if nom == 'Sin escalera del ruido': d.update(zip(('Co', 'Wo', 'Cr', 'Wr'), V['Escalera ruido']))
    if nom == 'Sin tamaño por volatilidad': d.update(zip(('MO', 'MR'), R.pesos(S + ('vol',))))
    if nom == 'Sin tope 2×': d.update(zip(('MO', 'MR'), R.pesos(S + ('tope',))))
    for k, v in d.items(): setattr(F, k, v)
starts = np.arange(0, F.N - F.H, 2); h1 = np.array([F.fechas[s] < F.fechas[F.N//2] for s in starts])
print('caso · escenario | promedio | mediana | pierde | p5 | mediana 1.ª · 2.ª mitad | pierde 1.ª · 2.ª', flush=True)
for nom in ('Bot congelado', 'Sin escalera del ruido', 'Sin tamaño por volatilidad', 'Sin tope 2×'):
    caso(nom)
    for esc, pen in (('realista', 14.0), ('mitad', 19.5)):
        v = np.array([F.anio(s, 6, 6, 6, pen)[0] for s in starts])
        print(f'| {nom} | {esc} | ${v.mean():,.0f} | ${np.median(v):,.0f} | {np.mean(v < 0):.0%} | ${np.percentile(v, 5):,.0f} | ${np.median(v[h1]):,.0f} · ${np.median(v[~h1]):,.0f} | {np.mean(v[h1] < 0):.0%} · {np.mean(v[~h1] < 0):.0%} |', flush=True)
