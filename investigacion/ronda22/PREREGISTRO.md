# Ronda 22: bajar el riesgo del plan de US$10,000 a 5–10%. PRE-REGISTRO (23-dic-2026, antes de correr)

Pedido de Matheus: con US$10,000 disponibles, que la probabilidad de que no funcione sea de 5% a 10%, y compararlo con dejar el dinero en un banco de Brasil al ~13%. No toca el bot.

## Dos formas de «fallar», siempre separadas
- **F1, perder dinero:** a los 5 años hay menos de US$10,000.
- **F2, perder contra el banco:** a los 5 años hay menos que con los US$10,000 completos en el banco: 13% bruto, 15% de impuesto al final → ×1.716 (11.4% neto al año) = US$17,160.

## La idea
Todo el dinero está en el banco. Solo se saca para comprar un reto (US$590) si lo que queda sigue por encima de un **piso**. Con el piso «capital protegido», lo que queda en el banco vuelve a ser US$10,000 en 5 años aunque se quemen todas las cuentas: se arriesgan como máximo US$4,172. **Candado:** cuando el plan le gana al banco por US$θ, el piso sube para no volver a quedar por debajo del banco, y además guarda una fracción κ de lo ganado.

## Malla (se prueba todo; 324 planes)
- Máximo en riesgo S: 2,000 / 4,172 / 10,000.
- Cuentas a la vez antes del candado: 1 / 2 / 4. Después del candado: hasta 4, solo con dinero por encima del piso.
- Tamaño (fase 1 / fase 2 / fondeada, colchón): 6/6/6 · 4/4/4 · 3/3/3 · 6/6/3+5% · 4/4/3+5% · 3/3/3+5%.
- θ: 1,000 / 5,000. κ: 0 / 0.5 / 0.8.

## Escenarios
| Clave | Mercado | Fricción |
|---|---|---|
| R | precio de hoy, ventaja realista | 14 |
| M | precio de hoy, media ventaja | 29.1 |
| Z | solo días de 2025–26 | 14 |
| V | 2011–18 llevado al precio de hoy | 14 |
| N (estrés) | precio de hoy, **sin ventaja** | 58.3 |

Cuenta actual incluida, con +US$3,314.52. Impuesto de 25% sobre cada cobro, 1% de comisión, servidor US$17 al mes. Simulador de la ronda 17 (bloques de 25 días, 5 años).

## Criterio
1. Obligatorio: F1 ≤ 5% en los cinco escenarios, también sin ventaja.
2. Entre los que cumplen, gana el de menor F2 promedio en R, M, Z y V; en empate (±1 punto), el de mayor mediana.
3. La meta de Matheus se cumple si F2 ≤ 10% en ese promedio. Si no se llega, se dice.
4. El ganador se confirma con otra semilla, con bloques de 10 y 60 días, con el banco al 10% y al 14%, y con un segundo simulador escrito desde cero.
