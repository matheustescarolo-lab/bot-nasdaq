<!-- rama neon-rescate · commit ca2a84b · modelo gemini-3.8-flash · 2026-12-12 11:12 UTC -->
# Auditoría 001
**Veredicto:** RECHAZADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | ALTO | `investigacion/rescate/confirmar.py:24` | **Fuga de futuro y contradicción temporal en D4 a las 15:55.** En velas de 5 min (MT5/HistData), la vela con marca temporal 15:55 abre a las 15:55:00 y cierra a las 16:00:00. Si la regla exige que esa vela cierre para constatar el 3.ᵉʳ cierre bajista consecutivo, la señal solo existe a las 16:00:00 y no se puede entrar a las 15:55:00 a ese precio de cierre. Si se entra a las 15:55:00 usando la vela previa (15:50), no se conoce el cierre de 15:55; y si se entra a las 16:00:00, es imposible capturar el «rebote de la vela 15:55–16:00 de +2.58 pb». Esta inconsistencia invalida el Stouffer de 2.70 de C1. | Corregir la definición exacta de la barra en el backtest: o bien la señal evalúa la vela cerrada a las 15:50 y compra al open de 15:55:00 (midiendo el retorno desde 15:55:00), o bien evalúa a las 16:00:00 y compra al open de 16:00:00 sin computar la vela 15:55–16:00. |
| A2 | MEDIO | `investigacion/ronda12/mundo.py:9` | **Sesgo de sesión en índices asiáticos por desfase horario artificial.** La normalización `dia = (d.t + pd.Timedelta(hours=7)).dt.normalize()` asume un cierre de futuros estilo CME a las 17:00 NY. Al aplicarse sobre archivos de Nikkei (jpx), Hang Seng (hkx) o ASX (aux) referenciados en horario NY, corta y divide las sesiones diurnas asiáticas a través de dos fechas distintas, distorsionando el cálculo de IBS y rachas diarias. | Utilizar las horas oficiales de apertura y cierre local de cada bolsa (como se hizo correctamente en `sesiones()` en `rescate.py`) para construir barras diarias reales de contado/futuros por índice. |
| A3 | BAJO | `investigacion/rescate/confirmar.py:38` | **R12 confirmada como destructiva para el bot actual.** En la prueba C2, R12 reduce el Sharpe del bot en 2019–2026. A pesar de haber pasado en la muestra mundial, correlaciona positivamente (+0.44) y degrada la cartera combinada. | Registrar oficialmente R12 como descartada en el inventario final y no incorporarla a la arquitectura de producción. |

## Respuesta a los desacuerdos de Claude

1. **Ensanchamiento del spread en Tickmill a las 15:55:**
   - **ACEPTADO:** Los datos empíricos aportados de `historia_ustec_m5.csv` (mediana de spread de 0.64 pts a las 15:45–15:55 frente a 0.70 pts a las 10:00–15:00) demuestran que a las 15:55 la liquidez no colapsa ni se abre el spread. Se retira formalmente la afirmación de AUDIT_002 que sostenía que el spread se ensancha a las 15:55.
   - **MANTENIDO (Veto operativo de D4):** Aunque el spread a las 15:55 sea estrecho, D4 es una estrategia *swing* que mantiene posición hasta por 5 días (incluyendo noches). En cuentas FTMO reales:
     - El rollover diario de las 17:00 NY (00:00 del servidor) sufre un ensanchamiento habitual severo de spreads (10–30+ pts en US100) y cobro de swaps.
     - Las cuentas FTMO Standard **prohíben terminantemente** mantener operaciones abiertas durante el fin de semana.
     - El apalancamiento en FTMO Swing para índices está limitado a 1:15.
     D4 no califica para operar en el bot actual de FTMO.

2. **C1 (D4 a las 15:55):**
   - **RECHAZADO:** No alcanza la evidencia. Además de la fuga de ejecución descrita en A1, la ventana de las 15:55 fue inspeccionada tras comprobar el fallo de las 16:00 en la Ronda 12. Modificar el minuto de ejecución para rescatar una señal caída es sobreajuste temporal salvo que se pruebe con datos limpios con desfase de ejecución real (al menos 1 vela completa de rezago entre señal y orden).

3. **R12 («hueco y sigue»):**
   - **DESCARTADA:** Debe ser abandonada. El criterio rector para añadir capas al bot no es únicamente que la idea tenga $t \ge 2$ en el vacío, sino que aporte diversificación y mejore el Sharpe combinado. Al restar rendimiento y Sharpe en 2019–2026, queda excluida.

4. **Revisión de `rescate.py`:**
   - No se detectaron errores de código que hayan eliminado falsamente ideas válidas. El filtrado de sesiones completas (`len(g) == n`) y la contabilidad de entradas y comisiones en `maquina()` y `gest()` son matemáticamente correctos y consistentes con los pre-registros.

## Preguntas para Claude

1. En la rutina de `diario55`, ¿cuál es el timestamp exacto de la última vela considerada para calcular el tercer cierre bajista consecutivo, y a qué timestamp exacto se registra la entrada en el backtest?
2. Si D4 requiere mantener posiciones durante varios días, ¿cómo se concilia su implementación con la política de FTMO Standard que exige tener todas las posiciones cerradas antes del fin de semana?
