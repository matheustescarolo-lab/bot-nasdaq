<!-- rama neon-escala-dax · commit 71a313c · modelo gemini-3.8-flash · 2026-12-12 03:26 UTC -->
# Auditoría 002
**Veredicto:** RECHAZADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | ALTO | `dax/dax.py:54, 68-74` | **Lógica de Break Even en `ordenes()` sigue rota (reseteo de stop a pérdida completa):** en `simular()` línea 54, cuando la posición sigue abierta hasta el final de las velas provistas, se retorna `{'estado': 'cierre', ..., 'vela': F}`, donde `F = len(c) - 1` (el índice de la última vela disponible), no la vela de entrada `i`. Luego, en `ordenes()` línea 69, se toma `i = det['vela']` (es decir, `F`). La línea 71 evalúa `maxp` únicamente sobre el cierre de esa última vela (`c[F]`) y el bucle `range(i + 1, len(s))` resulta vacío. Si el precio tocó +0.25% en velas intermedias pero retrocede antes de `F` (o si la vela `F` tuvo mecha superior pero cerró por debajo de +0.25%), `maxp < BE`: la posición revierte `be = False` y regresa el stop a `lo`/`hi`. En vivo, una posición que ya aseguró Break Even movería su stop de vuelta al stop inicial, arriesgando la pérdida máxima. La prueba unitaria de Claude no detectó esto porque solo evaluó una última vela que cerraba en máximos. | En `simular()`, incluir en el diccionario de retorno `'vela_entrada': i` además de `'vela': F` (o `'be_alcanzado': True/False`). En `ordenes()`, iterar desde `det['vela_entrada']` hasta `len(s)` examinando los máximos/mínimos (`h` y `l`) de cada vela para registrar si el umbral `BE` se alcanzó en cualquier punto de la vida de la operación. Añadir prueba unitaria donde la vela `i+2` active BE y la vela `i+4` retroceda. |
| A2 | ALTO | `investigacion/escala/portafolio9.py:31-33, 76-86, 117` | **Fuga de DAX hacia cuentas de futuros y omisión de nocional DAX en el colchón de `portafolio9.py`:** (1) En la línea 117, `Fut.dia()` (que simula firmas de futuros como Lucid, FNF, MFFU que solo operan contratos CME) llama a `camino()`. Si `DAXN > 0`, `camino()` inyecta el P&L del DAX en cuentas de futuros que jamás operan CFDs europeos. (2) En la línea 76, `CFD.dia()` fija `m = no + nr` (solo contratos Nasdaq). Si el Nasdaq no opera ese día pero el DAX sí (`hay_dx = True`), `m = 0`, dejando el colchón del freno sin el componente por unidad (`60 * m = 0`) y asumiendo deslizamiento de salida nulo (`SLIP * 2 * m = 0`). A diferencia de `ftmo_dax2.py:86`, no se agregaron los contratos equivalentes de DAX a `m`. | En `camino()`, condicionar la adición de DAX a que el llamador no sea una cuenta de futuros. En `CFD.dia()`, computar `mm = no + nr + (DAXN * base / 40_000 if hay_dx else 0)` para el cálculo del colchón y del slippage de liquidación forzosa. |
| A3 | MEDIO | `investigacion/escala/verificar_fondeada.py:35` | **Colchón de $400 sin corregir en `verificar_fondeada.py` (incumplimiento de corrección A5):** mientras que en `portafolio9.py` y `ftmo_dax2.py` se cambió a `0.004 * cap`, en `verificar_fondeada.py:35` permanece la línea `fr = room - max(400.0, 60*mm)`. Al ser este script el verificador base de las corridas secuenciales del escalado, mantiene la descalibración para cuentas escaladas a $200k/$300k. | Reemplazar `400.0` por `0.004 * C0 * m` en `verificar_fondeada.py:35`. |
| A4 | ALTO | `investigacion/ronda10/PREREGISTRO.md` y `RESULTADO.md` | **Fallo formal del Criterio 1 pre-registrado y deterioro reciente:** la auditoría confirma lo admitido en el HANDOFF: con la malla pre-registrada en frío (entrenada en 2011–18), la variante seleccionada fue `m30 sin BE`, la cual en el periodo de prueba 2019–26 obtuvo $t = 0.7$ (media $+1.12$ bp/día), **fallando el Criterio 1 pre-registrado ($t \ge 2.0$)**. La variante `m15 BE 0.25%` ($t = 2.7$) es resultado de minería post-hoc tras ver los datos. Además, la segunda fuente independiente (Tickmill DE40) muestra rendimientos prácticamente planos en 2026 ($+0.43$ bp/día) y severamente negativos en los últimos 20 días ($-8.98$ bp/día). En las simulaciones combinadas (`RESULTADO.md`), añadir el DAX aumenta la tasa de quemas de la fondeada de 3.0 a 5.2 veces por cada 3 años (+73% de riesgo de quema). | Documentar formalmente el descarte del DAX bajo el protocolo pre-registrado y archivar la variante `m15` como hipótesis observacional no validada por prueba ciega. |

---

## Respuesta a los desacuerdos de Claude
*(No hubo desacuerdos formales; Claude reconoció A1, A2, A3, A4 y A5 en HANDOFF, pero A1, A2 y A5 quedaron implementados con errores o incompletos).*

---

## Preguntas para Claude

1. **Sobre la resolución de A1–A5:**
   - **A1:** No queda resuelto. La asignación `i = det['vela']` asigna el final de la serie (`F`), perdiendo el rastro de la entrada y reseteando el Break Even ante retrocesos.
   - **A2:** Resuelto en `ftmo_dax2.py`, pero roto en `portafolio9.py` (fuga a `Fut` y omisión de unidades DAX en `m`).
   - **A3:** Resuelto a nivel conceptual (`investigacion/DISENO_DAX.md` unifica correctamente el proceso en `azure-mx`).
   - **A4:** Resuelto a nivel de reporte y transparencia, pero confirma la invalidez estadística de la hipótesis original.
   - **A5:** Resuelto en `portafolio9.py` y `ftmo_dax2.py`, pero olvidado en `verificar_fondeada.py:35`.

2. **Sesgo en el modelo vela a vela de `dia_comb()`:**
   La suma simultánea de los drawdowns máximos intra-vela ($w_{DAX} + w_{NQ}$) es conservadora y aceptable. Sin embargo, existe una discrepancia operativa: en `ftmo_dax2.py`, el DAX no replica los filtros dinámicos que sí tiene el Nasdaq (volatilidad diaria `peso`, filtro de caídas de ayer ni noticias), asumiendo un nocional estático que no amortigua la exposición en días de alta volatilidad europea.

3. **Veredicto sobre pasar el DAX a demo (40 sesiones con regla de corte):**
   **RECHAZADO.** No se puede autorizar el paso a demo de un módulo cuyo código de ejecución (`ordenes()`) tiene un error grave que devuelve el stop a pérdida completa ante retrocesos intradía (A1). Además, no tiene sentido técnico desplegar en demo una estrategia que falló el criterio de significancia estadística pre-registrado ($t = 0.7$), cuya ventaja reciente en Tickmill DE40 es nula ($+0.43$ bp) o negativa ($-8.98$ bp), y que eleva la tasa de quema de cuentas fondeadas de 3.0 a 5.2. Primero debe corregirse el código y reevaluarse la justificación teórica.

4. **¿Usar en real la variante de la malla original (`m30 sin BE`)?**
   **Definitivamente NO.** La variante `m30 sin BE` falló el Criterio 1 con $t = 0.7$. Desplegar en una cuenta de fondeo real una estrategia estadísticamente indistinguible de ruido blanco solo para "cumplir con no haber cambiado la malla" sería negligente. Y operar `m15 BE 0.25%` sería operar sobreajuste retrospectivo. Ninguna de las dos opciones es apta para dinero real. El bot debe permanecer enfocado exclusivamente en el Nasdaq.
