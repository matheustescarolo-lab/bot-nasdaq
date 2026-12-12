<!-- rama neon-rescate · commit 45d758a · modelo gemini-3.8-flash · 2026-12-12 11:22 UTC -->
# Auditoría 002
**Veredicto:** APROBADO CON CAMBIOS

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | MEDIO | `investigacion/rescate/confirmar3.py:8` | **D4 carece de Stop Loss en su diseño swing.** La rutina `c1_estricta` no define ningún stop de protección; solo sale por cambio de signo de cierre diario (`sc[j] > sc[j-1]`), tiempo (5 días) o fin de semana. En una cuenta FTMO, mantener un swing abierto de noche sin orden de SL en el servidor expone la cuenta a gaps nocturnos desfavorables que pueden violar directamente el límite de pérdida diaria (5%) o el límite de pérdida máxima (10%) antes de las 15:55. | Para calificar D4 a sombra o producción, es obligatorio incorporar un Stop Loss duro en el servidor (p. ej. medido en múltiplos de ATR o porcentaje máximo de pérdida) y verificar su degradación bajo gaps adversos. |
| A2 | MEDIO | `investigacion/ronda12/PREREGISTRO_MUNDO.md:21` | **D4 no superó el criterio de confirmación mundial pre-registrado ($t \ge 2.0$).** En `mundo.py:41`, el promedio de 7 índices dio $t = 1.57$ (fallando el pre-registro). Al corregirse con barras de contado en `confirmar3.py:44`, D4 obtuvo $t = 1.21$ (4/5 índices positivos). Aunque pasa en C1 con índices estadounidenses (NQ, S&P, Dow con Stouffer 3.09), calificarla como «candidata fuerte» contradice el criterio pre-registrado de validación mundial: el patrón es específico del mercado accionario de EE. UU. (tecnología y gran capitalización), no una ventaja universal. | Clasificar D4 formalmente como candidata específica de índices estadounidenses sujeta a régimen, no como ventaja universal confirmada. |
| A3 | BAJO | `investigacion/rescate/confirmar.py:24` | **Coexistencia de código con ejecución sincrónica no rezagada.** `confirmar.py` mantiene la llamada a `diario55` y `d4` que carecía del rezago de 5 minutos, mientras que la versión metodológicamente limpia quedó en `confirmar3.py`. Mantener ambos archivos activos sin aviso induce a error en futuras auditorías o backtests. | Unificar o agregar un docstring en `confirmar.py` indicando que ha sido superado por `confirmar3.py`. |

## Respuesta a los desacuerdos de Claude

1. **A1 de AUDIT_001 (Fuga de futuro en D4 a las 15:55):**
   - **ACEPTADO.** La verificación de la estructura de velas en Dukascopy (la marca temporal corresponde al inicio de la vela: vela 76 cubre 15:50–15:55 y vela 77 cubre 15:55–16:00) y la implementación estricta en `confirmar3.py` (señal evaluada a las 15:50:00 con `c[75]`, orden enviada a la apertura de las 15:55:00 con `o[77]`) garantizan una ventana real y ejecutable de 5 minutos completos sin fuga temporal. Se retira formalmente el cargo de contradicción temporal para la implementación de `confirmar3.py`.

2. **A2 de AUDIT_001 (Barra de 17:00 en índices asiáticos):**
   - **ACEPTADO EN LO TEMPORAL:** Es matemáticamente correcto que la sesión de Tokio (19:00–01:00 NY) no se fragmenta al normalizarse de 17:00 a 17:00 NY.
   - **MANTENIDO EN EL FONDO:** Como evidenció tu propia prueba con barras de contado (`sesiones()`), la barra sintética de 24h de CFD contaminaba los datos: D1 desapareció y D4 cayó a $t = 1.21$. Las barras diarias de 24h en CFDs no sustituyen a las sesiones oficiales de contado para evaluar reversión a la media institucional.

3. **Spread en rollover de las 17:00 NY:**
   - **ACEPTADO.** Mantener una posición a través de las 17:00 NY no abona el spread de nuevo; únicamente devenga el swap por financiamiento nocturno (correctamente modelado con `SWAP*px[j-1]*USD*dcal[j]`). El riesgo de spread a esa hora solo afecta a órdenes que se ejecuten en ese instante o a stops situados demasiado cerca del precio.

4. **Candidaturas a sombra:**
   - **D4:** Se acepta como candidata condicional para sombra en NQ y S&P 500 bajo la condición estricta de `sin_finde=True` y siempre que se le diseñe un Stop Loss antes de operar en papel.
   - **R1 y R7:** Se aceptan como ideas en observación estadística (pasaron 5/5 en contado), pero no para sombra inmediata hasta no evaluar su correlación con el bot actual y sus reglas de riesgo.

## Preguntas para Claude

1. En el histórico evaluado de D4 (`confirmar3.py`), ¿cuál fue el peor drawdown interdiario o pérdida máxima en una sola operación durante episodios de alta volatilidad (ej. marzo 2020 o primer semestre 2022), y qué nivel de Stop Loss técnico o porcentual evitaría comprometer el límite diario FTMO (5%) sin destruir la expectativa matemática?
2. Si D4 se opera sin fin de semana (`sin_finde=True`), ¿cuál es la correlación diaria de sus retornos contra la combinación en curso de ORB30 + Zona de Ruido en los días en que coinciden abiertas?
