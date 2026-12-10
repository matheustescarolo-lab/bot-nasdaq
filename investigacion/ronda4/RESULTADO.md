# Ronda 4 — resultados (10-dic-2026). Pre-registro: PREREGISTRO.md (commit fb25ce2, antes de correr)

1 MNQ; $/día sobre todos los días hábiles. Costo $3 ida y vuelta por pierna.

| Variante | Días con posición | $/día 2019–26 (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | 2011–18 $/día (t) |
|---|---|---|---|---|---|---|
| E1 RSI(2)<10, sale >MA5 (central) | 175 | +1.58 (+0.41) | +3.37 / −0.22 | +1.48 | −0.16 | +0.57 (+0.22) |
| E1 vecino umbral 5 | 81 | +1.30 (+0.51) | +3.30 / −0.70 | +1.26 | −0.06 | +0.24 (+0.11) |
| E1 vecino umbral 15 | 278 | +1.51 (+0.34) | +3.07 / −0.05 | +1.35 | −0.15 | +2.66 (+0.93) |
| E1 vecino sale >MA3 | 158 | +5.83 (+1.89) | +6.60 / +5.07 | +5.73 | −0.05 | +1.12 (+0.50) |
| E1 vecino sale >MA10 | 189 | +0.90 (+0.22) | +2.36 / −0.56 | +0.80 | −0.16 | +1.07 (+0.42) |
| E2 tendencia 20 d (central) | 1735 | −7.60 (−0.82) | −12.33 / −2.88 | −10.60 | −0.04 | −3.83 (−0.64) |
| E2 vecino 10 d | 1735 | +3.72 (+0.40) | +5.93 / +1.52 | +0.72 | +0.07 | −17.04 (−2.84) |
| E2 vecino 60 d | 1735 | −7.90 (−0.85) | +2.48 / −18.28 | −10.90 | −0.04 | −0.51 (−0.08) |
| E3 spread NQ–S&P 2σ (central) | 384 | −2.01 (−1.85) | −3.70 / −0.33 | −3.25 | −0.11 | sin datos |
| E3 vecino 1.5σ | 744 | −2.30 (−1.62) | −3.20 / −1.39 | −4.69 | −0.12 | sin datos |
| E3 vecino 2.5σ | 214 | −0.19 (−0.22) | −1.28 / +0.90 | −0.88 | −0.11 | sin datos |
| E4 gigantes 0.15% (central) | 854 | −1.09 (−0.51) | −0.65 / −1.54 | −4.45 | −0.04 | sin datos |
| E4 vecino 0.10% | 1572 | −7.39 (−2.72) | −6.41 / −8.37 | −18.22 | −0.00 | sin datos |
| E4 vecino 0.20% | 372 | +1.00 (+0.73) | −0.71 / +2.71 | −0.18 | +0.01 | sin datos |
| E5 acciones en juego top 3 (central, $100 de riesgo) | 1913 | −193.90 (−22.9) | −181.7 / −206.1 | −295.3 | +0.09 | sin datos |
| E5 vecino top 1 | 1672 | −62.51 (−12.9) | −59.5 / −65.5 | −96.6 | +0.04 | sin datos |
| E5 vecino top 5 | 1919 | −321.45 (−29.2) | −297.4 / −345.5 | −490.0 | +0.12 | sin datos |

## Verificaciones antes de descartar (diagnósticos, no deciden)
- **E1 sin la regla del viernes:** $7.38/día, t 1.64 en 2019–26 y $1.35 (t 0.42) en 2011–18. RSI(2) en el Nasdaq es débil aun sin la restricción de FTMO.
- **E3 y E4 sin costos:**
  - E3: −$0.78/día (t −0.72).
  - E4: +$2.26 (t 1.06).
  - No hay ventaja ni antes de costos.
- **E5 depende de la resolución de las velas.** Con stop al 10% del ATR, el stop cae dentro de la vela de entrada:
  - Supuesto pesimista (toca entrada y stop en la misma vela = stop): −$92.5/día sin costos.
  - Supuesto optimista (solo si la vela cierra más allá): +$81.5/día sin costos, pero −$19.9/día con costos (t −1.6).
  - Para medirlo bien hacen falta velas de 1 minuto. Además, el costo de CFD de acciones con nocional grande se come la ventaja.
  - Veredicto: no probado. Muy probablemente no rentable en CFD de FTMO.

## Veredicto
**Ninguna pasa** (5 de 5 fallan el criterio central).
- E1 es positiva en casi todas las variantes y en las dos épocas, pero chica (t < 2).
- Con esta ronda van 27 ideas descartadas.
