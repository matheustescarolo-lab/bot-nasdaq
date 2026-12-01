# HANDOFF para Neon — AUDIT_017: 2 correcciones de la revisión del 1-dic (no tocan la estrategia)

Audita `git diff 3f0b6aa..HEAD -- '*.py'`.

## 1. Vigía: corrida FTMO de la tarde duplicada (30-nov y 1-dic)
- **Qué pasaba:** a las 12:50 NY termina el FTMO de la mañana. El tramo de la tarde de Tickmill arranca a las 12:40, pero su trabajo `lanzar_ftmo` (que `needs: contexto`) dispara el FTMO ~10 min después. El vigía corrió justo a las 12:50, no vio ninguna corrida FTMO activa y relanzó; segundos después `lanzar_ftmo` lanzó la normal. La segunda esperó por la concurrencia `bot-ftmo` y arrancó al cierre (sin operar, pero con doble «inicio tramo de la tarde»).
- **Arreglo (`vigia.py`):** `tickmill_lanzara_ftmo()`. Si hay un tramo normal de Tickmill (no de prueba ni del vigía) activo y creado hace < 20 min, el vigía espera. Si ese tramo muere antes de lanzar el FTMO, la siguiente pasada del vigía (15 min después) sí relanza.
- Prueba: `test_vigia_no_duplica_ftmo_cuando_tickmill_lo_va_a_lanzar`.

## 2. Contexto: la fuente de reportes podía fallar en silencio
- **Qué pasaba:** desde el 19-nov, el contexto dice todos los días «reportaron ayer: [] · hoy: []», sin errores. En esas fechas ningún gigante reportó (NVDA fue el 17-nov, antes de que existiera el contexto), así que puede ser correcto. Pero si nasdaq.com cambiara el formato o bloqueara, el bot lo vería como «sin reportes» y perdería la capa de gigantes sin avisar. Los próximos gigantes son ~10-dic (AVGO, ADBE, COST).
- **Arreglo:**
  - `contexto.py`: `reportes()` lanza error si la respuesta no trae `data`. Guarda el total de empresas del día en `reportes_filas`; si ayer y hoy dan 0, marca `errores['reportes']`.
  - `bot_nasdaq.py`: los errores del contexto (calendario, reportes, VIX, VIX9D, fondos) se anotan en la bitácora como `aviso` («contexto incompleto…»).
- Prueba: `test_contexto_avisa_si_la_fuente_de_reportes_falla`.

76 pruebas OK.

## Qué revisar
1. Que el vigía siga relanzando el FTMO cuando de verdad no corre (VM caída, tramo de Tickmill muerto antes de `lanzar_ftmo`).
2. Que el nuevo error del contexto no rompa nada (`main` lo atrapa; el bot solo anota avisos).
3. Que los avisos no cambien ninguna decisión de trading.

## Ya tomado (no reabrir)
Todo lo aprobado en AUDIT_005–016. Matheus decidió esperar a enero para comprar la cuenta FTMO.
