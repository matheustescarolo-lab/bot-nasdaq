# Ronda 5 — pre-registro (10-dic-2026, antes de correr)

Mismos datos, costos y criterio que la ronda 4 (ver investigacion/ronda4/PREREGISTRO.md).

## Capas de tamaño para el ORB del bot (patrones de compresión de Toby Crabel)
Medida: $/trade del ORB del bot (reglas base) en los días con el patrón contra el resto. 1 MNQ, costo $3.
- **F1 NR7:** el rango del horario normal de ayer es el más chico de los últimos 7 días. Hipótesis: hoy el ORB rinde más (expansión).
  - Vecinos: NR4 y NR10.
- **F2 Día interior:** el máximo de ayer < el de antier y el mínimo de ayer > el de antier. Misma hipótesis.

ACEPTA como capa (×1.5 esos días) solo si se cumplen las tres:
1. t de la diferencia ≥ 2 en 2019–26.
2. Mismo signo en las dos mitades y en 2011–18.
3. Vecinos con el mismo signo.

## Estrategia aparte
- **F3 Ruptura del rango del mediodía:**
  - Rango 12:00–13:00 NY. Orden de entrada en ambos lados desde las 13:00. Stop al otro lado del rango; salida a las 15:55.
  - Una operación por día. Sin operar el día de decisión de la Fed.
  - Vecinos: 11:30–12:30 y 12:30–13:30.
  - Criterio completo de la ronda 4: t ≥ 2; 2011–18 > 0; costos ×2 > 0; |corr. bot| < 0.3; meseta.
