# Plan vigente en 3 escenarios, con la cuenta al 23-dic-2026 (versión 2, 24-dic)

Proyección del plan 2e (ronda 27, solo FTMO). No es una prueba de estrategia nueva y no toca el bot.
Cuenta actual: $105,017.52, día 14, fase 1. Dólares de hoy. Mediana de 80,000 rutas por escenario.

**Cambio de la versión 2: se quitó el 10% anual de cierre de FTMO.** Era un supuesto puesto en la ronda 26 sin ningún cálculo ni fuente detrás. Matheus lo cuestionó con razón y ya había pedido dejar ese riesgo fuera del porcentaje. Tampoco se afirma que el riesgo sea cero: no hay datos para medirlo.

Control: con el saldo del 22-dic y el supuesto viejo, este programa da 41.8% y 25.8%; lo publicado era 41% y 27%.

## Los tres escenarios (ventaja por MNQ al día, ya con costos)
- **Como los tests: $55.** El backtest 2019–26, a precio de hoy. Son los datos con los que se diseñó el bot.
- **A la mitad: $28.** Coincide con la ventaja central del proyecto ($28 ± 25). Es el caso esperado, no el peor.
- **Todo mal: $0.** El bot no tiene ventaja.

Con $28 ± 25, la ventaja sale ≥ $55 un 14% de las veces y ≤ $0 un 13%. El ± 25 también es un criterio del proyecto, no una medición exacta.

## Lo que queda al año, después de retos, servidor e impuestos
| Año | Tests | Mitad | Todo mal |
|---|---|---|---|
| 2027 | 52,100 | 15,800 | −4,700 |
| 2028 | 159,600 | 46,800 | −600 |
| 2029 | 285,400 | 58,200 | 0 |
| 2030 | 471,700 | 73,000 | 0 |
| 2031 | 746,900 | 91,300 | 0 |
| Capital al final | 1,838,000 | 352,000 | 500 |

## Tiempos, costos y tasas
| | Tests | Mitad | Todo mal |
|---|---|---|---|
| Primer cobro (mes) | 3 | 4 | 6 |
| Cuenta propia (mes; % que llega) | 11 (98%) | 14 (86%) | 18 (42%) |
| Gasto en retos, 5 años | 32,800 | 49,000 | 30,500 |
| Cuentas quemadas, 5 años | 53 | 81 | 54 |
| De los $10,000 propios se usan | 1,200 | 3,600 | 9,700 |
| ≥ $200,000 en 2031, antes de impuestos | 92% | 38% | 2% |
| Se acaba el dinero | 2% | 14% | 60% |

La cuenta de hoy, calculada con el supuesto viejo (casi no cambia en un plazo tan corto): pasa la fase 1 82 / 74 / 63%; queda fondeada 58 / 44 / 31%.

## Sin saber cuál toca (ventaja sorteada): cuánto pesaba el supuesto
| Cierre anual de FTMO | ≥ $200,000 en 2031 | Se acaba el dinero |
|---|---|---|
| **0% (vigente)** | **44%** | **25%** |
| 2% | 43% | 25% |
| 10% (retirado) | 42% | 26% |

## Límites
- «Tests» no es una meta: usa los mismos datos con que se diseñó el bot, y 2021–24 fue excepcional. Supone reinvertir todo y que la cuenta propia crezca sin perder calidad de ejecución.
- En vivo: +$52 al día por MNQ en 16 días de bolsa, ± $67. No distingue entre los tres escenarios.
- Supone que FTMO sigue abierta y paga. Protección: cobrar cada ciclo y no dejar ganancia acumulada.
- Impuestos de personas físicas de México 2026 (los confirma el contador), reparto de 80–90%, reto de $576, 3 MNQ en la fondeada.
- Son medianas: los años y el capital no suman exacto.
- Falta Codex o Neon.
