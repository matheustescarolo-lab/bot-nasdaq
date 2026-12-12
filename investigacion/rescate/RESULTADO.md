# Rescate de todo lo descartado (12-dic-2026)
Pre-registros: PREREGISTRO.md, _2 y _3. Neon: AUDIT_001 RECHAZADO → Claude auditó la auditoría (A1 y A2 eran incorrectos; Neon los retiró) → AUDIT_002 **APROBADO CON CAMBIOS**.

## Qué se hizo
- Inventario de las ~96 ideas descartadas.
  - ~80 están muertas de verdad: negativas, ~0 o ya fallaron una confirmación.
  - 14 «casi» se re-probaron con datos que nunca se usaron: 7 índices mundiales, 2011–26.
- Confirmaciones extra de D1/D4 y de la versión de D4 a las 15:55.

## Resultado
| Idea | Veredicto | Evidencia |
|---|---|---|
| **D4: 3 cierres bajistas → compra (estricta: señal con cierre de las 15:50, compra a las 15:55, sin fin de semana)** | ✅ **Candidata fuerte, específica de EE. UU.** | NQ 2019–26 +$13.17/día por MNQ (t 3.45); NQ 2011–18 t 1.67 (con fin de semana t 2.30); S&P 2019–26 t 2.36; Stouffer de 4 muestras nuevas 3.09. No es universal: en índices europeos y asiáticos es débil (t 1.2–1.6) |
| R1 martes de rebote | 🟡 Candidata débil | 5/5 mercados con barra de contado (t 2.18); con barra de 24 h no pasaba |
| R7 RSI(2) de Connors | 🟡 Candidata débil | 5/5 con barra de contado (t 2.34); con barra de 24 h no pasaba |
| R12 hueco y sigue | ❌ | Pasó la confirmación mundial, pero como capa le resta Sharpe al bot (corr. 0.44) |
| D1 IBS < 0.2 | ❌ | Muere con barra de contado; en el mundo t 1.15; sin fin de semana t 1.81 |
| Las otras 10 «casi» | ❌ | P8, mediodía, vela de expansión, 1.ª vela, EMAs, día interior, D5, D6, D10, D13 |

## Riesgo de D4 (`riesgo_d4.txt`)
- Peor operación 2019–26: −$1,033 por MNQ (marzo de 2020). Peor racha: −$2,570. Marzo–agosto 2020: −$752 en 5 operaciones. 2022: +$2,583.
- **El stop duro no ayuda:**
  - Con 2–4%, el rendimiento baja (+13.2 → +11.4/día) y la peor operación empeora (−$1,525 el 24-feb-2022): el hueco salta el stop y la posición se pierde el rebote.
  - El riesgo se controla con el tamaño: con 1 MNQ por cada 100K, la peor operación es ~1.5% de la cuenta.
- **Correlación con el bot: 0.00** (0.06 los días en que ambos operan). Sharpe del bot 1.69 → bot + D4 2.08 (dentro de muestra, 2019–26).

## Siguiente paso
D4 a sombra (papel), con un script aparte del bot, sin fin de semana. Necesita el «sí» de Matheus. R1 y R7 quedan en observación.

## D4 en el simulador FTMO (`ftmo_d4.py`, `ftmo_d4.txt`; pre-registro 31933f9)
| Escenario | Variante | Promedio 12 m | Mediana | Pierde | Mediana 1.ª / 2.ª mitad |
|---|---|---|---|---|---|
| realista | Bot solo | $16,183 | $16,510 | 23% | $17,014 / $13,816 |
| realista | + D4 1 MNQ | $18,852 | $18,657 | 22% | $19,731 / $17,729 |
| realista | + D4 1 MNQ, ventaja cero | $17,243 | $18,913 | 22% | $19,279 / $16,269 |
| mitad | Bot solo | $13,459 | $12,595 | 27% | $17,263 / $10,298 |
| mitad | + D4 1 MNQ | $15,478 | $13,662 | 24% | **$14,273** / $10,887 |
| mitad | + D4 1 MNQ, ventaja cero | $14,255 | $15,752 | 26% | $16,476 / $10,049 |

**Veredicto pre-registrado: ❌ no pasa.** Con la mitad de ventaja del bot, la mediana de los arranques de la 1.ª mitad baja ($17,263 → $14,273).
- El promedio sí sube en los dos escenarios (+$2.7k y +$2.0k al año) y «pierde» baja 1–3 puntos.
- Pero la mediana es ruidosa: D4 con ventaja cero da una mediana más alta que con ventaja completa. Parte de la mejora es la estructura del reto (varianza sin correlación), igual que con P8.
- **Decisión:** D4 no entra al plan FTMO. Sigue en sombra. Su lugar natural sería una cuenta propia (IBKR, MNQ) sin las reglas del reto, donde cuenta la ventaja por MNQ (+$13/día) y no la estructura de FTMO.
