"""Paso 3, ablación (ver investigacion/robustez/PREREGISTRO_ABLACION.md). Correr en la carpeta del estudio."""
import pickle, numpy as np, pandas as pd, math, sys, warnings; warnings.filterwarnings('ignore')
import importlib.util as U
def cargar(nom, arch):
    sp = U.spec_from_file_location(nom, arch); m = U.module_from_spec(sp); src = open(arch, encoding='utf-8').read().split("if __name__ == '__main__':")[0]
    exec(compile(src, arch, 'exec'), m.__dict__); return m
R = cargar('reglas', 'reglas.py')
CB = pickle.load(open('rg_base.pkl', 'rb')); V = pickle.load(open('rg_var.pkl', 'rb'))
SOMBRA = ('cot', 'r9', 'nfp', 'pay')
MO, MR = R.pesos(SOMBRA); full, _, _ = R.diario(CB, MO, MR)
# ---- 2011–18
B = cargar('reglas_2011', 'reglas_2011.py'); CB11 = pickle.load(open('rg_2011.pkl', 'rb'))
arr = B.arr; K = list(B.K)
vol = pd.Series([np.mean([arr[j].h.max()-arr[j].l.min() for j in range(k-14, k)])/arr[k-1].c[-1] for k in K])
med = vol.rolling(250, min_periods=60).median().fillna(vol.expanding().median()); v11 = np.clip(med/vol, 0.5, 1.5).values
def pesos11(sin=()):
    vv = np.ones(len(K)) if 'vol' in sin else v11
    co = np.ones(len(K)) if 'caida' in sin else np.where(B.ret1 < -0.02, 0, 1.0)
    cr = np.ones(len(K)) if 'caida' in sin else np.where(B.ret1 < -0.01, 0, 1.0)
    tope = 99.0 if 'tope' in sin else 2.0
    return np.minimum(vv*co, tope), np.minimum(vv*cr, tope)
def diario11(C, mo, mr):
    Co, Wo, Cr, Wr = C; no = np.round(6*mo); nr = np.round(6*mr); return (no*Co[:, -1] + nr*Cr[:, -1])/6
mo11, mr11 = pesos11(); full11 = diario11(CB11, mo11, mr11)
def t_(x): x = np.asarray(x); return x.mean()/x.std(ddof=1)*math.sqrt(len(x)) if x.std() > 0 else 0.0
h1 = R.h1; h2 = R.h2
REGLAS = {'BE ORB +$150': dict(be=False), 'Sacudida ORB 0.6%': dict(sac=False), 'Sin ORB en día de Fed': dict(fed=False), 'Escalera ruido': dict(esc=False)}
CAPAS = {'Tamaño por volatilidad': 'vol', 'Gigantes ×1.5': 'gig', 'Filtro de caída': 'caida', 'Tope 2×': 'tope'}
filas = []
print(f'Bot completo $/día por MNQ base: 2019–22 {full[h1].mean():.2f} · 2023–26 {full[h2].mean():.2f} · 2011–18 {full11.mean():.2f}', flush=True)
for nom, kw in list(REGLAS.items()) + [(n, None) for n in CAPAS]:
    if kw is not None:
        d = R.diario(V[nom], MO, MR)[0]; C11 = B.construir(**kw); d11 = diario11(C11, mo11, mr11)
    else:
        s = CAPAS[nom]; mo, mr = R.pesos(SOMBRA + (s,)); d = R.diario(CB, mo, mr)[0]
        d11 = None if s == 'gig' else diario11(CB11, *pesos11((s,)))
    x = full - d; per = [('2019–22', x[h1]), ('2023–26', x[h2])] + ([] if d11 is None or np.all(full11 == d11) else [('2011–18', full11 - d11)])  # sin días distintos = la pieza no existe ahí (sin FOMC en 2011–18; tope nunca se activa)
    ts = [t_(z) for _, z in per]; ms = [z.mean() for _, z in per]; st = sum(ts)/math.sqrt(len(ts))
    ver = 'NO APORTA' if min(ms) <= 0 else ('APORTA' if (st >= 1.5 and len(per) == 3) else 'DUDOSA')
    filas.append((nom, per, ts, st, ver))
    print(f'| {nom} | ' + ' | '.join(f'{z.mean():+.2f} (t {t:+.1f})' for (_, z), t in zip(per, ts)) + ('' if len(per) == 3 else ' | sin datos') + f' | {st:+.2f} | {ver} |', flush=True)
pickle.dump(filas, open('ablacion.pkl', 'wb'))
# Informativo (no es ablación): el bot en vivo tiene stop de emergencia de 1% en el ruido; las simulaciones base no lo incluyen.
d = R.diario(V['Ruido stop 1% (Neon) vs sin stop'], MO, MR)[0]; d11 = diario11(B.construir(stop_r=0.01), mo11, mr11); x = d - full
print(f"INFO stop 1% ruido (con − sin): 2019–22 {x[h1].mean():+.2f} (t {t_(x[h1]):+.1f}) · 2023–26 {x[h2].mean():+.2f} (t {t_(x[h2]):+.1f}) · 2011–18 {(d11-full11).mean():+.2f} (t {t_(d11-full11):+.1f})", flush=True)
