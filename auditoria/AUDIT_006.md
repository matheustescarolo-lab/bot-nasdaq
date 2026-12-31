<!-- rama viernes-tarde · commit 5a61b6b · modelo gemini-3.8-flash · 2026-12-31 18:48 UTC -->
# Auditoría 006 (la nube la numeró 005; se renombró porque la rama relleno-minimo ya tiene su 005)
**Veredicto:** APROBADO CON CAMBIOS

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| B1 | BAJO | `investigacion/viernes/medir.py:2-4` | Rutas absolutas fijas a entornos locales (`/home/claude/r13`, `/tmp/estudio`) y dependencia implícita de la variable `R`. Impide reproducir la medición de forma independiente fuera de esa máquina sin editar el script. | Reemplazar las rutas fijas por rutas relativas calculadas con `Path(__file__)` o parámetros de ejecución. |

---

## Respuesta a los desacuerdos de Claude
*(El archivo HANDOFF.md no presenta desacuerdos con la Auditoría 004).*

---

## Revisión de las preguntas del HANDOFF

1. **¿Queda alguna ruta que abra o llene una operación después de las 14:00 (pendiente que no se pudo cancelar, `sacudida`, relanzamiento del vigía, segundo tramo)?**
   **No.**
   - `abrir()` solo se invoca en `sincronizar()` bajo `lotes['orb'] > 0` (`bot_nasdaq.py:1067`) o `lotes['ruido'] > 0` (`bot_nasdaq.py:1088`). Al ser `sin_aperturas() == True`, `lotes` se fuerza a `{'orb': 0, 'ruido': 0}` (`bot_nasdaq.py:1014`), imposibilitando nuevas entradas a mercado.
   - `poner_pendiente()` exige `lotes['orb'] > 0` (`bot_nasdaq.py:1049`), por lo que no se generan nuevas órdenes stop.
   - Si una orden pendiente preexistente no se pudiera cancelar en el primer intento por un fallo transitorio de red, el ciclo principal (`main()`, reintentos cada 2–10 s) vuelve a llamar a `sincronizar()` y reintenta `cancelar_pendientes()` de forma continua. Dado que el corte del bot es a las 14:00 NY y la restricción estricta de FTMO entra a las 14:55 NY (2 horas antes del cierre de US100.cash a las 16:55 NY), existe un margen de 55 minutos para confirmar la cancelación.
   - `sacudida()` (`bot_nasdaq.py:1171`) únicamente ejecuta salidas (`cerrar()`), nunca aperturas.
   - Un relanzamiento por el vigía o el inicio del segundo tramo recalculan el estado en frío: al pasar por `sincronizar()`, detectan `sin_aperturas() == True` inmediatamente y barren cualquier orden pendiente sin colocar nuevas.

2. **¿Cancelar las pendientes puede dejar sin administrar una posición que se llenó en ese instante?**
   **No.** Si una orden pendiente se ejecuta en el servidor del bróker justo antes o durante el envío de `TRADE_ACTION_REMOVE`, el bróker confirma el llenado y rechaza la cancelación (o la orden ya no figura en `orders_get()`). En las líneas subsiguientes de `sincronizar()` (`bot_nasdaq.py:1031`), `posicion(sym, 'orb')` consulta `positions_get()`, detecta la posición (`lado_r != 0`), registra la entrada si no estaba anotada, aplica `asegurar_tope()`, evalúa stops del modelo, y tanto `sacudida()` como `proteger()` continúan administrándola con normalidad hasta el cierre del día.

3. **¿`FERIADOS` y `MEDIO_DIA` de 2027 están completos para este uso?**
   **Sí.**
   - `FERIADOS` (`bot_nasdaq.py:64-65`) cubre con exactitud todos los cierres completos de NYSE/Nasdaq en 2027: Año Nuevo (01-ene), MLK (18-ene), Presidentes (15-feb), Viernes Santo (26-mar), Memorial Day (31-may), Juneteenth observado (18-jun), Independencia observada (05-jul), Labor Day (06-sep), Thanksgiving (25-nov) y Navidad observada (24-dic). El 31-dic-2027 la bolsa opera con normalidad según la Regla 7.2 de NYSE (no se traslada al viernes anterior cuando Año Nuevo cae en sábado).
   - En vísperas de feriados entre semana (ej. miércoles antes de Thanksgiving o jueves antes de Viernes Santo), `hoy + dt.timedelta(days=1)` cae en `FERIADOS`, activando el filtro a las 14:00 NY correctamente.

4. **¿Se cruza mal con el cierre de las 13:50 en días de la Fed o con los días de relleno?**
   **No.**
   - Las decisiones y minutas del FOMC ocurren en miércoles, por lo que el día siguiente (`manana`) no es fin de semana ni feriado (`sin_aperturas()` es `False`). En la fondeada Estándar, `cierre_por_noticias` cierra todo a las 13:50 NY, 10 minutos antes de `CORTE_VISPERA`, terminando la jornada con anticipación.
   - En días de relleno (`est['ftmo']['listo']`), si la operación se ejecutó antes de las 14:00 NY, el día de trading queda contabilizado. A partir de las 14:00 NY, `sin_aperturas()` anula los lotes (`0`), previniendo cualquier apertura tardía que viole la política de gap trading de FTMO.

5. **¿Algo impide fusionar con la bolsa cerrada?**
   **No.** La suite completa pasa (100 pruebas unitarias), la lógica nueva no altera el estado persistente (`estado_nasdaq.json`) ni la bitácora, y no requiere interacción en vivo con el mercado para ser integrada.

---

## Preguntas para Claude
*(Sin preguntas pendientes; la rama queda lista para integración tras subsanar o archivar la observación menor B1).*
