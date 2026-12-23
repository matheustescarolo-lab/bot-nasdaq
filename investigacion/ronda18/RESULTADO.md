# Ronda 18: un bot hecho para 2025–26. RESULTADO (23-dic-2026)

Criterio en `PREREGISTRO.md` (74a8914, antes de correr). Costos ~$10–11 por operación, sin capas de tamaño, mismo riesgo que el bot actual.

## Veredicto: no se cambia el bot
| Prueba | Bot adaptado (R1) | Promedio de las mejores (R2) | Bot actual |
|---|---|---|---|
| 1. Con trampa, 2025–26 | +$71.1/día, Sharpe 2.50 | +$60.2, 2.12 | +$15.0, 0.53 |
| 3. Sin trampa, 2025–26 | **−$22.6/día, −0.74** (1 de 4 bloques) | −$1.9, −0.08 (0 de 4) | +$15.0, 0.53 |
| 4. Misma receta 2021–26 | +$9.5, 0.41 | +$15.7, 0.74 | +$22.7, 1.00 |
| 5. Examen 18-nov a 18-dic (21 días) | +$195.7/día | +$146.4/día | −$13.0/día |

- **2. Suerte:** con ventaja cero, elegir la mejor de ~42,000 da un Sharpe mediano de 3.7 (3.6 con la variante suave tipo SPA). El adaptado dio 2.50: menos que la pura suerte.
- Diferencia de la prueba 3: R1 −$37.6/día (t −1.6). Con otras dos muestras de 20,000 versiones: −$33.5 y −$56.1.
- R1 por año: 2019 −19, 2020 −20, 2021 +7, 2022 −17, 2023 −16, 2024 −25, 2025 +46, 2026 +99.
- Prueba 5 a favor, pero son 21 días, con t 1.2. Falla la 3, la 4 y la 2: según el criterio, no se cambia.

## Cambios pequeños (exploratorio)
58 cambios de una sola pieza: ninguno mejora a la vez en 2019–24, 2025, 2026 y el examen. El mejor es no operar la zona de ruido tras una caída > 1% (+$4.8 con t 2.5 en 2019–24; +$6.8 en 2025; +$11.4 en 2026): **el bot en vivo ya lo tiene** (filtro de caída).

## Qué queda
`congelado.json` guarda R1 y R2 tal como se eligieron con datos hasta el 17-nov-2026, para volver a medirlos con días nuevos.
