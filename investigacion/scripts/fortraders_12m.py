"""For Traders Pay After Pass 200K (Forex), 12 meses con el bot completo. Supuestos: bot permitido, sin limitación de noticias;
P&L diario del bot ×MNQ; protección −2% flotante = pérdida diaria tope 2.1%; drawdown máx 6% trailing sobre el máximo de cierre diario,
fijo en el balance inicial tras el 1.er cobro; reto: meta +2% ($4,000) → paga $999 en 7 días; Master: retiro mensual si el mejor día ≤ 20%
de la ganancia del ciclo, 3% de colchón ($6,000) que no se retira, máx $15,000 por cobro, 80% para ti. Si quema: reto nuevo ($9)."""
import pickle, numpy as np
S = pickle.load(open('sobre_series.pkl', 'rb')); base = S['full']
C = 200_000
def anio(x, mnq, s, dias=250):
    gasto = cobro = 0.0; fase = 'reto'; retos = quemas = 0; primer_cobro = None; fondeos = 0
    i = s; fin = s + dias
    while i < fin:
        if fase == 'reto':
            gasto += 9; retos += 1; eq = pico = 0.0
            while i < fin:
                p = max(x[i]*mnq, -0.021*C); eq += p; pico = max(pico, eq); i += 1
                if pico - eq >= 0.06*C: break
                if eq >= 0.02*C: fase = 'master'; gasto += 999; fondeos += 1; break
        else:
            eq = pico = 0.0; lock = False; ciclo = []; k = 0       # k: días desde el último cobro (AUDIT_017 A3: cobra cualquier día ≥ 21)
            while i < fin:
                p = max(x[i]*mnq, -0.021*C); eq += p; ciclo.append(p); i += 1; k += 1
                pico = max(pico, eq); piso = 0.0 if lock else pico - 0.06*C       # A3: tras el 1.er cobro el piso queda en el balance inicial
                if eq <= piso: quemas += 1; fase = 'reto'; break
                if k >= 21:
                    gan = eq - 0.03*C; tot = sum(ciclo)
                    if gan >= 100 and tot > 0 and max(ciclo) <= 0.20*tot:
                        r = min(gan, 15_000); cobro += 0.8*r; eq -= r; pico = eq; lock = True; ciclo = []; k = 0
                        primer_cobro = primer_cobro or (i - s)
    return cobro - gasto, cobro, gasto, fondeos, quemas, primer_cobro
print("Escenario · MNQ en 200K (≈ por 100K) | neto 12m medio | mediana | pierde dinero | se fondea | quemas de Master | 1.er cobro (días, mediana) | peor 10%")
for nom, x in (('backtest $39/día/MNQ', base), ('realista ~$25/día/MNQ', base - 14.0*(base != 0)), ('mitad de ventaja ~$20', base - 19.5*(base != 0))):
    for mnq in (2, 4, 6, 8):
        r = np.array([anio(x, mnq, s)[:5] for s in range(0, len(x)-250, 2)], dtype=float)
        pc = [anio(x, mnq, s)[5] for s in range(0, len(x)-250, 10)]; pc = [v for v in pc if v]
        print(f"{nom:22} {mnq} ({mnq/2:g}) | ${r[:,0].mean():8,.0f} | ${np.median(r[:,0]):8,.0f} | {np.mean(r[:,0] < 0):4.0%} | {np.mean(r[:,3] > 0):4.0%} | {r[:,4].mean():.2f} | {np.median(pc) if pc else float('nan'):4.0f} | ${np.quantile(r[:,0], .1):8,.0f}")
