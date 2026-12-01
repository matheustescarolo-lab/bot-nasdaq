"""FTMO 2-Step 100K, 12 meses (252 días hábiles) desde el inicio. Fase 1 → fase 2 → fondeada, con tamaño por etapa.
Quema: −10% total o un día ≤ −5%. Reto $590 (≈€540), se recompra al quemar; FTMO devuelve el precio con el 1.er cobro.
Fondeada: retiro cada 21 días hábiles de lo ganado sobre el balance inicial, 80% para ti; la pérdida máx. sigue fija en −10% del inicial."""
import pickle, numpy as np
S = pickle.load(open('sobre_series.pkl', 'rb')); base = S['full']; C = 100_000; PRECIO = 590
def anio(x, s, t1, t2, tf, dias=252):
    fin = min(s + dias, len(x)); i = s; gasto = cobro = 0.0; etapa = 1; eq = 0.0; n = 0; reembolso = False; k = 0; fondeado = None
    gasto += PRECIO
    while i < fin:
        tam = {1: t1, 2: t2, 3: tf}[etapa]; p = x[i]*tam; i += 1
        if p == 0: continue
        n += 1; eq += p; k += 1
        if p <= -0.05*C or eq <= -0.10*C:                  # quema → reto nuevo
            etapa, eq, n, k = 1, 0.0, 0, 0; reembolso = False         # AUDIT_017 A6: cada fondeada nueva reembolsa su reto
            if i < fin: gasto += PRECIO
            continue
        if etapa == 1 and eq >= 0.10*C and n >= 4: etapa, eq, n = 2, 0.0, 0; continue
        if etapa == 2 and eq >= 0.05*C and n >= 4: etapa, eq, n, k = 3, 0.0, 0, 0; fondeado = fondeado or (i - s); continue
        if etapa == 3 and k >= 21 and eq > 0:
            cobro += 0.8*eq + (0 if reembolso else PRECIO); reembolso = True; eq = 0.0; k = 0
    return cobro - gasto, fondeado
print("escenario · fase1/fase2/fondeada MNQ | neto 12m promedio | mediana | pierde dinero | fondeado en 12m | ganancia del 25% mejor")
for nom, x in (('realista', base - 14.0*(base != 0)), ('mitad', base - 19.5*(base != 0))):
    for t1, t2, tf in ((6, 6, 6), (6, 6, 4), (6, 4, 4), (6, 3, 3), (6, 6, 3), (6, 4, 6), (4, 4, 4)):
        R = [anio(x, s, t1, t2, tf) for s in range(0, len(x)-260, 2)]
        v = np.array([r[0] for r in R]); f = np.mean([r[1] is not None for r in R])
        print(f"{nom:8} {t1}/{t2}/{tf} | ${v.mean():8,.0f} | ${np.median(v):8,.0f} | {np.mean(v < 0):4.0%} | {f:4.0%} | ${np.quantile(v, .75):8,.0f}")
