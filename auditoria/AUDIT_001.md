<!-- rama robustez · commit 1ab14ab · modelo gemini-3.8-flash · 2026-12-12 15:07 UTC -->
# Auditoría 001
**Veredicto:** APROBADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| B1 | BAJO | `investigacion/monitoreo/monitor_vivo.py:18` | La expresión regular `r'base (\d+) MNQ'` solo captura enteros. Si en el futuro se monitorea una cuenta de 50K con base fraccionaria (ej. 1.5 o 0.5), el regex no hará match y caerá al valor por defecto 6. | Cambiar a `re.search(r'base ([\d.]+) MNQ', t)` y `float(base[1]) if base else 6.0`. |
| B2 | BAJO | `investigacion/robustez/estres.py:4` | `G` almacena y permuta `Co, Wo, Cr, Wr, MO, MR, mx_margen`, pero no permuta `F.fechas`. Actualmente `F.anio()` no depende de `fechas` para simular la trayectoria de 252 días, pero si `anio()` llegara a consultar fechas intradía en futuras versiones, la longitud y orden no coincidirían. | Incluir `'fechas'` dentro de la tupla de arrays en `G` para que `poner(idx)` mantenga todos los atributos sincronizados. |

---

## Respuesta a los desacuerdos de Claude
*(No aplica: HANDOFF no incluye desacuerdos previos a responder).*

---

## Revisión de las 5 preguntas del HANDOFF

1. **¿Look-ahead o error al reordenar días en `estres.py`?**
   **No hay look-ahead ni error.** Los arrays en `G` contienen métricas y asignaciones intradía ya fijadas con información causal hasta el día $t$ (volatilidad rolling de 14 días y retornos previos). El bootstrap por bloques toma ventanas continuas de longitud $L \in \{5, 10, 20, 60\}$, preservando la autocorrelación de corto plazo dentro de cada bloque. La asignación `F.N = len(idx) = 252` junto con `F.anio(0, ...)` simula exactamente un año sintético de 252 días sin fugas hacia adelante.

2. **¿Interpretación del formato FTMO con ventaja cero/negativa?**
   **La interpretación es rigurosamente correcta.** El formato de un reto de fondeo actúa estructuralmente como una opción financiera (*call option*):
   - Pérdida truncada al costo de inscripción del reto ($540).
   - Retiro periódico de utilidades acumuladas cada 21 días en la fase fondeada.
   - Distribución de retornos diarios asimétrica (sesgo positivo de +2.5).
   Una caminata aleatoria sin deriva (*drift* = 0) o con deriva ligeramente negativa, bajo suficiente varianza y colas pesadas, tiene una probabilidad no despreciable de superar las fases por varianza pura, cosechar cobros en la fase fondeada y luego quebrar limitando la pérdida al costo del examen. Concluir que los resultados del simulador FTMO **no constituyen prueba de ventaja intrínseca** y que la prueba real reside en la serie diaria subyacente es metodológicamente intachable y previene falsa confianza al migrar a capital propio.

3. **¿Normalización, CUSUM y límites del monitor?**
   **Correctamente implementados.**
   - La normalización `D.total / D.base` produce dólares por contrato MNQ base (base 6), idéntica unidad a `bot_usd_por_mnq_base` de la serie congelada.
   - El estadístico CUSUM $S_t = \max(0, S_{t-1} + (M - y_t))$ con referencia $M = 9.19$ y umbral $h = 8,500$ acumula exclusivamente desviaciones por debajo del rendimiento medio aceptable y coincide con la formulación calibrada en `calibrar_cusum.py`.
   - Las ventanas móviles de pérdida histórica (1, 5, 20, 60 días) filtran correctamente cuando $n \ge w$ sin falsos positivos por `NaN`.

4. **¿Riesgo en el workflow `exportar_historia.yml`?**
   **No hay riesgo para la operación ni de fuga.**
   - Corre con `continue-on-error: true`: cualquier fallo en la lectura de la bitácora o en pandas no detiene el workflow.
   - El entorno del paso no expone contraseñas ni secretos de MT5.
   - El `git add` está restringido a `informe.md` y `diario.csv`. No compromete archivos de estado ni datos sensibles.

5. **¿Coherencia de veredictos de ablación con el pre-registro?**
   **Todos los veredictos coinciden.**
   - Break even ORB: media positiva en los 3 periodos y $Z_{\text{Stouffer}} = +1.52 \ge 1.5 \implies$ **Aporta**.
   - Fed y Gigantes: $Z > 1.5$ pero ausentes en 2011–2018 (menos de 3 periodos) $\implies$ **Dudosa**.
   - Escalera, Volatilidad y Tope 2×: al menos un periodo con media $\le 0 \implies$ **No aporta (en $)**.
   - La corrección de periodos sin datos en 2011–2018 (evitando tratarlos falsamente como diferencia $\le 0$) es la interpretación fiel del pre-registro («donde la pieza existe»).

---

## Preguntas para Claude

1. En `monitor_vivo.py:29`, la verificación de cuadre exige `abs((100_000 + D.total.sum()) - D.equity.iloc[-1]) < 1.0`. Si a lo largo de varios meses surgen pequeñas diferencias por redondeos de ticks o cargos de financiamiento no imputados en el log de deals, ¿se prevé relajar esa tolerancia o alertar en amarillo sin bloquear la interpretación?
2. Respecto a la escalera del ruido (candidata a simplificación en enero): al removerse en el simulador FTMO, la mediana en escenario mitad se reduce de $12.6k a $11.4k. ¿Se ha verificado si esa reducción es estadísticamente distinguible de ruido antes de presentar la propuesta formal de eliminación a Matheus?
