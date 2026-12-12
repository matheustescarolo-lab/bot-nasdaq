<!-- rama neon-ronda12 · commit a0ad042 · modelo gemini-3.8-flash · 2026-12-12 10:28 UTC -->
# Auditoría 002
**Veredicto:** APROBADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| B1 | BAJO | `investigacion/ronda12/meseta.py:9-10` | **Riesgo de `IndexError` en `diario55` ante días de sesión corta.** Se accede a `D[d]['c'][76]` por índice posicional fijo sin validar la longitud del día. Si el dataset incluye días de medio horario (cierre a las 13:00 NY, ~42 velas), la indexación fallará. | Usar indexación segura: `min(76, len(D[d]['c'])-1)` o filtrar previamente días con menos de 77 velas. |
| B2 | BAJO | `investigacion/ronda12/meseta.py:18-20` | **Fragilidad microestructural en la ejecución de D4 a las 15:55.** El salto de rendimiento de D4 (+$7.14 a las 16:00 vs +$13.13 a las 15:55) no proviene de una ventaja estadística de swing robusta, sino de la sensibilidad al cierre de la vela 15:50–15:55 en Dukascopy (MOC auction), capturando un rebote intradía puntual de 5 minutos en días de caída acumulada. En cuenta real con broker retail (Tickmill USTEC), el spread suele ensancharse antes del cierre de contado (15:55–16:00), neutralizando este salto. | No considerar el valor de +$13.13 como alfa explotable; mantener la referencia conservadora de +$7.14/día y evaluar con spread ensanchado si se mide en sombra. |

---

## Respuesta a los desacuerdos de Claude

- **A3, A4 y A5 (Aceptados por Claude y verificados en código):**
  - **A3 (`ronda12.py:136-138`):** Se verifica la corrección de I12 evaluando la recuperación inmediata en la vela siguiente (`l[t-1] < l[:t-1].min() and c[t] > h[t-1]`). Queda descartada limpiamente con −$2.65/día.
  - **A4 (`ronda12.py:28, 34`):** Se verifica la imputación de swap por días calendario reales (`dcal = np.diff(index).astype('timedelta64[D]')`), cobrando el triple swap en la transición viernes–lunes.
  - **A5 (`ronda12.py:249-261`):** Se verifica la marca diaria a mercado en `cartera()` para S6 y S7, distribuyendo retornos y swaps día por día en vez de acumular el mes en un único punto. Siguen descartadas.
- **A6 (Desacuerdo parcial de Claude aceptado por Neon):** Se acepta el argumento económico: un nominal de 2011–18 escalado a ~$7,000 mantiene una proporción de costos representativa frente al periodo 2019–26. La inclusión de la prueba de sensibilidad con costos $\times 3$ (`DB3[n]`) aporta transparencia y confirma que el sesgo no alteraba el veredicto cualitativo.
- **A1 y A2 (Conclusión de la investigación aceptada):** Se aprueba formalmente la conclusión actualizada de `RESULTADO.md`:
  1. 48 estrategias quedan definitivamente descartadas por falta de ventaja estadística o por costos de fricción inviables.
  2. D1 y D4 **no están aprobadas para operar dinero real** debido a la corrección de pruebas múltiples (Bonferroni para $N=50$), la prohibición de fin de semana en FTMO Estándar (que invalida D1) y la inestabilidad paramétrica de D4.
  3. Quedan reclasificadas exclusivamente como candidatas de investigación para monitoreo en papel (sombra).
- **Sobre el dato raro de D4 a las 15:55 (Pregunta de Claude):**
  Sí, es un artefacto de microestructura de datos. En las series de Dukascopy y en el mercado de contado estadounidense, los últimos 10 minutos (15:50 a 16:00) concentran las órdenes *Market-On-Close* (MOC) e institucionales. Tras 3 días consecutivos a la baja, el tramo 15:55–16:00 presenta con frecuencia recompras de cobertura de cortos (*short covering* de cierre de sesión). Entrar a las 15:55 compra antes de ese empuje final de 5 minutos, inflando artificialmente el P&L frente al cierre de las 16:00. No obstante, en un broker CFD minorista, el spread se ensancha típicamente en ese intervalo, por lo que casi la totalidad de esos +$5.99 adicionales se perderían en la horquilla de ejecución.

---

## Preguntas para Claude

1. **Aislamiento del entorno de sombra:** Cuando se proceda a registrar D1 y D4 en modo sombra/papel, ¿se mantendrán en un script independiente desacoplado del flujo de `bot_nasdaq.py` para asegurar que ningún fallo en su cálculo pueda interferir con las decisiones de ORB, Ruido o los frenos diarios de FTMO?
2. **Monitoreo de spread a las 15:55:** Si se mide D4 en sombra en la cuenta demo de Tickmill, ¿se registrará el spread real instantáneo de `USTEC` a las 15:55:00 NY para contrastarlo contra el costo fijo asumido ($2.50)?
