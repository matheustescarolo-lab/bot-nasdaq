# Ronda 22: plan de US$10,000 con capital protegido. RESULTADO (23-dic-2026)

Pre-registro 053a247, subido antes de correr. 324 planes × 5 escenarios. No toca el bot.

## Ganador según la regla escrita
**Capital protegido, 1 cuenta a la vez, 3 MNQ en los retos nuevos (3/3/3), candado al ganarle al banco por US$5,000, guardando la mitad.** La cuenta actual termina la fase 1 con 6 MNQ, sin cambios.

- US$5,828 al 13% bruto vuelven a ser US$10,000 en 5 años. Se arriesgan como máximo US$4,172 (7 retos de US$590).
- Un reto nuevo solo cuando se quema el anterior y el dinero está por encima del piso.
- Más cuentas (hasta 4) solo después del candado y solo con ganancias.

| Escenario | F1 pierde dinero | F2 queda debajo del banco | Mediana a 5 años | Peor 10% |
|---|---|---|---|---|
| R precio de hoy, realista | 0.0% | 0.1% | $432k | $102k |
| M precio de hoy, media ventaja | 0.1% | 1.5% | $237k | $23k |
| Z solo 2025–26 | 0.2% | 5.3% | $93k | $22k |
| V 2011–18 a precio de hoy | 0.4% | 10.0% | $32k | $17k |
| **Promedio de los cuatro** | **0.2%** | **4.2%** | | |
| N sin ventaja (estrés) | 1.9% | 26.4% | $24k | $10k |
| Banco solo | | | $17.2k | |

Plan anterior (4 cuentas, 6/6/6, sin piso), con la misma vara: F1 25–46% (promedio 36%), F2 28–52% (promedio 40%).

En la búsqueda (1,200 rutas por plan) el ganador dio 4.7%; con 6,000 rutas, 4.2%.

## Ataques (F2 promedio de R, M, Z, V)
| Prueba | F2 |
|---|---|
| Otra semilla | 4.2% |
| Bloques de 10 / 60 / 250 días | 4.4% / 4.7% / 4.3% |
| Banco al 14% bruto | 4.2% |
| Reto a US$650 | 5.6% |
| Sin la cuenta actual | 6.4% |
| **FTMO cierra o deja de pagar, 10% al año** | **9.8%** |
| FTMO cierra o deja de pagar, 25% al año | 15.4% |
| Ventaja negativa (−US$22/día por MNQ) | 65% (F1 4.8%) |

- Con el banco al 10% bruto el capital ya no queda protegido con US$4,172 en riesgo: el máximo baja a US$3,417.
- Segundo simulador, escrito desde cero (700 rutas): Z 6.4%, V 10.0%, N 28.7%. Coincide.
- Orden real 2019–26: 0 de 228 rutas por debajo del banco (se solapan casi por completo; vale poco).

## Tiempo: el primer año es malo
Por debajo del banco al final del año 1 / 2 / 3: R 12/2/0%, M 22/7/3%, Z 36/16/10%, V 43/27/17%.

## Lo que no está en el número
1. Las medianas de R y M vienen de escalar a 4 cuentas y no son pronóstico. Con una sola cuenta después del candado: $151k / $101k / $65k / $42k, con el mismo F2.
2. Buena parte del éxito viene del formato de FTMO (pérdida limitada a la cuota, 80% de la ganancia). Sin ninguna ventaja también le gana al banco 74% de las veces. Si FTMO cambia reglas o rechaza pagos, el número deja de valer.
3. El banco se cuenta en su moneda. El capital queda protegido en reales, no en dólares.
4. El Tesouro Prefixado solo garantiza la tasa si se guarda hasta el vencimiento (1-ene-2032).
5. Los retos nuevos a 3 MNQ y la fondeada a 3 MNQ son un cambio al bot: necesita Neon, auditoría de Claude y el «sí» de Matheus, después de la fase 1.
6. La ronda 17 no certificó 3/3/3 porque a 12 meses gana menos. Sigue siendo cierto: aquí se cambia ganancia y velocidad por seguridad.
