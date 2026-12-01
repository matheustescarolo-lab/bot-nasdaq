"""Reto FTMO 2-Step 100K en modo sprint: N MNQ fijos, hasta 5 días hábiles con operaciones por fase. Pasa fase 1 con +10%, quema con −10%
total o un día ≤ −5% (cierre diario; lo intradía es peor). Fase 2: +5% con las mismas pérdidas. Serie diaria del bot por MNQ (8 años)."""
import pickle, numpy as np
S = pickle.load(open('sobre_series.pkl', 'rb')); base = S['full']
def fase(x, mnq, s, meta, dias=5, C=100_000):
    eq = 0.0; n = 0; i = s
    while n < dias and i < len(x):
        p = x[i]*mnq; i += 1
        if p == 0: continue                       # día sin operaciones (filtro): no cuenta como día de trading
        n += 1; eq += p
        if p <= -0.05*C or eq <= -0.10*C: return 'quema', i
        if eq >= meta*C and n >= 4: return 'pasa', i       # FTMO: mínimo 4 días de trading
    return 'nada', i
for nom, x in (('backtest', base), ('realista (−$14/día/MNQ)', base - 14.0*(base != 0))):
    print(nom)
    for mnq in (6, 12, 18, 24):
        r1 = [fase(x, mnq, s, 0.10) for s in range(len(x)-30)]
        p1 = np.mean([a == 'pasa' for a, _ in r1]); q1 = np.mean([a == 'quema' for a, _ in r1])
        ambos = [fase(x, mnq, i, 0.05)[0] == 'pasa' for a, i in r1 if a == 'pasa']
        p12 = p1 * (np.mean(ambos) if ambos else 0)
        n95 = int(np.ceil(np.log(0.05)/np.log(1-p12))) if p12 > 0 else None
        print(f"  {mnq:2} MNQ: fase 1 en 1 semana: pasa {p1:.0%} · quema {q1:.0%} · ni una ni otra {1-p1-q1:.0%} | fase 1 + fase 2 (2 semanas): {p12:.0%} → retos para 95% (si fueran independientes): {n95}")
