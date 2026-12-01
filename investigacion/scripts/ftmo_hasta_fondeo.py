import pickle, numpy as np
S = pickle.load(open('sobre_series.pkl', 'rb')); base = S['full']; C = 100_000
def fase(x, s, meta, tam):
    eq = 0.0; i = s; n = 0
    while i < len(x):
        p = x[i]*tam(eq); i += 1
        if p == 0: continue
        n += 1; eq += p
        if p <= -0.05*C or eq <= -0.10*C: return False, i
        if eq >= meta*C and n >= 4: return True, i
    return None, i
def camino(x, s, tam, max_retos=6):
    i = s; retos = 0; quemas_dias = []
    while retos < max_retos:
        retos += 1; ini = i
        ok, i = fase(x, i, 0.10, tam)
        if ok: ok, i = fase(x, i, 0.05, tam)
        if ok: return i - s, retos, quemas_dias
        if ok is None: return None, retos, quemas_dias
        quemas_dias.append(i - ini)
    return None, retos, quemas_dias
planes = {'3 MNQ fijo': lambda eq: 3, '6 MNQ fijo': lambda eq: 6, '3 → 6 con +3%': lambda eq: 6 if eq >= 3000 else 3,
          '4 MNQ fijo': lambda eq: 4}
for nom, x in (('realista', base - 14.0*(base != 0)), ('mitad', base - 19.5*(base != 0))):
    print(nom)
    for pn, tam in planes.items():
        R = [camino(x, s, tam) for s in range(0, len(x)-600, 3)]
        d = np.array([r[0] if r[0] is not None else 9999 for r in R]); ret = np.array([r[1] for r in R])
        q = [v for r in R for v in r[2]]
        print(f"  {pn:14}: fondeado en 3 m {np.mean(d<=63):.0%} · 6 m {np.mean(d<=126):.0%} · 12 m {np.mean(d<=252):.0%} · mediana {np.median(d):.0f} días hábiles · retos usados prom. {ret.mean():.1f} (≥4: {np.mean(ret>=4):.0%}) · un reto quemado dura mediana {np.median(q) if q else 0:.0f} días")
