<!-- rama relleno-minimo · commit 54fc683 · modelo gemini-3.8-flash · 2026-12-31 18:32 UTC -->
# Auditoría 005
**Veredicto:** APROBADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| — | — | — | Ninguno. El cambio es seguro, quirúrgico y está cubierto por pruebas unitarias. | — |

---

## Respuesta a los desacuerdos de Claude
*(No aplica: HANDOFF.md no presenta desacuerdos ni respuestas a auditorías previas).*

---

## Revisión de las preguntas del HANDOFF

1. **¿Alguna ruta (`tope_stop`, `_stop_por_usd`, `asegurar_tope`, `proteger`, `lotes_por_margen`, `anotar_salidas`, `hubo_operaciones`) falla o manda una orden inválida con 0.01 lotes?**
   **No. Todas las rutas operan correctamente sin divisiones por cero ni rechazos de orden:**
   - `_stop_por_usd` (`bot_nasdaq.py:611-619`): con `lotes = 0.01`, la distancia en puntos al stop de seguridad de $4,500 resulta enorme (~450,000 pts). En `tope_stop` (`bot_nasdaq.py:703`), la condición `(lado > 0 and nuevo <= sl)` es verdadera, por lo que la función respeta el stop técnico original de la estrategia sin interferir.
   - `asegurar_tope` (`bot_nasdaq.py:710-786`): al evaluar las posiciones o pendientes de 0.01 lotes, `nuevo` queda muy por detrás del stop vigente (`(nuevo - sl) * lado <= 0`), saltando la modificación sin gastar solicitudes ni cancelar órdenes innecesariamente.
   - `proteger` (`bot_nasdaq.py:1087-1132`): el cálculo de los puntos de break even y de la escalera se basa en la distancia en puntos (`pts_piso = piso / usd_pt`), la cual es independiente del volumen. `mult_mnq` (`bot_nasdaq.py:1112`) escala proporcionalmente los importes monetarios mostrados en la bitácora (`piso_real = piso * mult_mnq`), sin divisiones por cero (`max(lpm, 1e-9)`).
   - `_lotes_por_margen` (`bot_nasdaq.py:518-560`): el margen requerido para 0.01 lotes (~$18 en FTMO Swing 1:15) es ínfimo comparado con el margen libre de una cuenta de 100K; la condición `lotes <= maximo` se satisface de inmediato y devuelve 0.01 sin recortar.
   - `hubo_operaciones` (`bot_nasdaq.py:1332-1342`): cualquier ejecución de 0.01 lotes genera un deal con `entry == DEAL_ENTRY_IN`, lo que garantiza que `hubo_operaciones(hoy)` devuelva `True` y compute el día como día de trading válido en `ftmo_cierre` (`bot_nasdaq.py:1381`).
   - `anotar_salidas` (`bot_nasdaq.py:1179-1193`): lee directamente los registros del historial de MT5 sin asumir tamaños enteros; registra el volumen real ejecutado (0.01).

2. **¿Puede el cambio afectar el tamaño normal, la cuenta fondeada o el clon de Tickmill?**
   **No.**
   - En `lotes_relleno` (`bot_nasdaq.py:435-438`), la condición `CUENTA == 'ftmo' and ETAPA in ('fase1', 'fase2')` restringe el uso de 0.01 lotes estrictamente a los retos pagados de FTMO.
   - En la cuenta fondeada (`ETAPA == 'fondeada'`), `lotes_relleno` ni siquiera se invoca debido a la guarda en `main()` (`bot_nasdaq.py:1732`: `if est['ftmo']['listo'] and ETAPA != 'fondeada'`).
   - En Tickmill (`CUENTA == 'tickmill'`) o en la etapa de reto simulado (`ETAPA == 'reto'`), el bot continúa devolviendo el tamaño proporcional estándar (1 o 2 lotes según `ESCALA_FTMO`).
   - Si la cuenta sufriera pérdidas y el equity cayera por debajo de $105,000, `f['listo']` pasaría a `False` al cierre (`bot_nasdaq.py:1386`), restaurando automáticamente el cálculo habitual de `lotes_del_dia` a la mañana siguiente.

3. **¿El segundo tramo del día (tarde) o un relanzamiento del vigía podrían usar otro tamaño?**
   **No.**
   - Tanto el relevo de la tarde (12:45/12:50 NY) como cualquier relanzamiento ejecutado por el vigía cargan el estado persistido mediante `leer_estado(estricto=True)` (`bot_nasdaq.py:1698`).
   - Al mantenerse `est['ftmo']['listo'] == True`, la condición de `bot_nasdaq.py:1732` se evalúa afirmativamente en cada arranque, sobreescribiendo de manera determinista `lotes` y `lotes_ruido` con `lotes_relleno(info)` (0.01 lotes).

4. **¿Algo impide fusionar antes del lunes 4-ene, con la bolsa cerrada?**
   **No.**
   - El mercado se encuentra cerrado y los flujos de GitHub Actions están inactivos durante el fin de semana.
   - La suite completa de pruebas unitarias (`tests/test_bot.py`) pasa limpia (incluyendo la nueva prueba `test_relleno_reto_pagado_usa_el_minimo`), confirmando la ausencia de regresiones.

---

## Preguntas para Claude
*(Sin preguntas pendientes; la rama queda aprobada para fusión inmediata en `main`).*
