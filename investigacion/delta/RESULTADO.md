# Delta NQ — estudiar (2026-12-09 11:47 NY)

### 2019_2026
Control de datos: correlación mediana de retornos de 5 min NQ (Databento) vs precio del backtest = **1.00** (si es < 0.8 el resultado no vale: horas o contrato desalineados).

| Estrategia | Trades | F<0 (%) | $/trade F≥0 | $/trade F<0 |
|---|---|---|---|---|
| orb | 396 | 24% | 3.3 | -19.8 |
| ruido | 316 | 10% | 3.5 | 20.4 |

Quintiles de F (de más en contra a más a favor), $/trade:

- orb: -25.7 · 2.0 · -10.3 · -1.1 · 24.1
- ruido: 33.2 · 11.5 · -9.5 · 1.6 · -11.5

| Variante | Δ $/día (t) | Δ 1.ª mitad | Δ 2.ª mitad |
|---|---|---|---|
| orb · V1 saltar en contra | +4.27 (+1.33) | -1.80 | +10.35 |
| orb · V2 mitad en contra | +2.14 (+1.33) | -0.90 | +5.17 |
| ruido · V1 saltar en contra | -1.42 (-1.09) | +0.66 | -3.50 |
| ruido · V2 mitad en contra | -0.71 (-1.09) | +0.33 | -1.75 |

### 2011_2018
Sin datos de delta todavía.


## Veredicto (criterio congelado)
- orb · V1 saltar en contra: ❌ no
- orb · V2 mitad en contra: ❌ no
- ruido · V1 saltar en contra: ❌ no
- ruido · V2 mitad en contra: ❌ no
