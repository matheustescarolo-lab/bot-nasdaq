# Ronda 23: US$400,000 en 5 años con la protección puesta. RESULTADO (23-dic-2026)

Pre-registro 5f97fe8, subido antes de correr. 108 planes × 5 escenarios; 59 cumplen F1 ≤ 5% y F2 ≤ 10%. No toca el bot.

## Ganador según la regla escrita
- **Etapa 1, proteger:** igual que la ronda 22. US$5,828 al banco, máximo US$4,172 en retos, una cuenta a la vez, 3 MNQ en los retos nuevos.
- **Candado:** cuando el plan le gana al banco por US$10,000 (en dólares de hoy), el piso sube al nivel del banco.
- **Etapa 2, crecer con ganancias:** hasta 4 cuentas FTMO, 6 MNQ en las dos fases del reto, 3 MNQ en la fondeada, dejando 5% de colchón al cobrar, y escalado oficial de FTMO.

| Escenario | ≥ US$400k | Mediana | Debajo del banco |
|---|---|---|---|
| R precio de hoy, realista | **72%** | $578k | 1% |
| M precio de hoy, media ventaja | 35% | $307k | 4% |
| Z solo 2025–26 | 12% | $105k | 9% |
| V 2011–18 a precio de hoy | 1% | $33k | 12% |
| **Promedio** | **30%** | | **6.5%** |
| N sin ventaja | 1% | $19k | 32% |

Pierde dinero: 0.4% como máximo en los cuatro; 1.9% sin ventaja. El criterio «posible en el escenario realista» se cumple (R ≥ 50%).

## Ataques
| Prueba | ≥ 400k promedio | Debajo del banco |
|---|---|---|
| Otra semilla | 29.6% | 6.9% |
| Bloques 10 / 60 | 29.3% / 31.2% | 6.6% / 6.7% |
| Reto a US$650 | 29.3% | 8.4% |
| FTMO cierra o no paga, 10% al año | **21.8%** | 11.4% |
| Dólares históricos 2019–26, realista / mitad | 19% / 7% | 2.1% de promedio |
| 2025–26 con media ventaja | 6% | 14.8% |

Segundo simulador desde cero (400 rutas): R 74.5%, M 35.2%, Z 10.7%, V 1.3%. Coincide.

## Señales para saber por qué ruta vamos (cuatro mercados juntos)
| Riqueza total | Al final del año 1 | Al final del año 2 |
|---|---|---|
| Debajo del banco | 10% llega a 400k | 1% |
| US$25–50k / US$40–80k | 62% | 41% |
| Más de US$50k / US$80–150k | 81% | 65% |
| Más de US$150k | | 92% |

## Advertencias
1. R es el escenario más favorable: supone que la ventaja de 2019–26 se mantiene 5 años con el Nasdaq a 27,500. En 2025–26 el bot rindió menos.
2. Todo sale del mismo historial con que se diseñó el bot.
3. US$10,000 → 400,000 en 5 años es 109% anual. No es un pronóstico ni una promesa.
4. Necesita programar y auditar: tamaño por etapa, colchón de 5%, multicuenta (rama `multicuenta`) y escalado proporcional.
5. Comparado con la ronda 22: la probabilidad de quedar debajo del banco sube de 4.2% a 6.5% y la de llegar a 400k sube de 20% a 30%.
