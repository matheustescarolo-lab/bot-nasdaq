import pickle, numpy as np
S = pickle.load(open('sobre_series.pkl','rb')); base = S['full']        # $/día por MNQ base (8 años, en orden)
def sim(x, mnq, inicio, cuenta=200_000, meta=0.02, dd=0.06, prot=0.02, dias_max=250):
    eq = pico = 0.0
    for i in range(inicio, min(inicio+dias_max, len(x))):
        p = max(x[i]*mnq, -prot*cuenta)                     # protección: cierra a −2% flotante
        eq += p; pico = max(pico, eq)
        if pico - eq >= dd*cuenta: return 'quema', i-inicio+1
        if eq >= meta*cuenta: return 'pasa', i-inicio+1
    return 'nada', dias_max
def fondeada(x, mnq, inicio, cuenta=200_000, dd=0.06, prot=0.02, colchon=0.03, dias=250):
    eq = pico = 0.0; cobrado = 0.0; dias_g = []; lock = False
    for i in range(inicio, min(inicio+dias, len(x))):
        p = max(x[i]*mnq, -prot*cuenta); eq += p; dias_g.append(p)
        pico = max(pico, eq)
        if (eq <= 0.0) if lock else (pico - eq >= dd*cuenta): return cobrado, 'quema'   # AUDIT_017 A3: tras el 1.er cobro, piso = balance inicial
        if len(dias_g) >= 21:                                # retiro: cualquier día a partir de 21 desde el último cobro
            gan = eq - colchon*cuenta; tot = sum(dias_g)     # consistencia: mejor día ≤ 20% de la ganancia neta del ciclo
            if gan >= 100 and tot > 0 and max(dias_g) <= 0.20*tot:
                r = min(gan, 15_000); cobrado += 0.8*r; eq -= r; pico = eq; lock = True; dias_g = []
    return cobrado, 'vive'
for nom, x in (('backtest ($39/día/MNQ)', base), ('realista (~$25/día/MNQ)', base - 14.0*(base != 0))):
    for mnq in (2, 4, 6, 8):
        r = [sim(x, mnq, s) for s in range(0, len(x)-250, 3)]
        pasa = np.mean([a == 'pasa' for a, _ in r]); d = np.median([b for a, b in r if a == 'pasa'])
        f = [fondeada(x, mnq, s) for s in range(0, len(x)-250, 5)]
        cob = np.mean([c for c, _ in f]); vive = np.mean([v == 'vive' for _, v in f])
        print(f"{nom:24} {mnq} MNQ: pasa {pasa:.0%} (mediana {d:.0f} días) · fondeada 12m: cobra media ${cob:,.0f}, sigue viva {vive:.0%} · neto esperado ≈ ${pasa*(cob-999)-9:,.0f} por intento")
