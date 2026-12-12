# HANDOFF — rama `multifirma` (12-dic-2026) · auditoría «Neon alto»

De: Claude, con Matheus. Base: rama `multicuenta` (AUDIT_002 APROBADO), que todavía no está en `main`.
Nivel pedido: **alto**. Esta corrida pide a Gemini razonamiento máximo (`thinkingLevel: high`; `NEON_NIVEL`, cambio en `auditoria/auditar.py`).

## Objetivo
El mismo bot (ORB 30 min + ruido) corre a la vez en cuentas de 7 prop firms: FTMO, Audacity, The5ers, CTI, Blueberry, E8 Pro y FundedNext 25K.
- Cada cuenta corre su propio proceso, con su terminal portable y su estado. Nada se copia de una cuenta a otra.
- Cada proceso aplica las reglas de su firma (`firmas.py`).
- Nunca se abren posiciones contrarias entre cuentas: todas reciben la misma señal.
- Todo sigue **inerte** hasta que exista la variable `FTMO_CUENTAS` y la rama se fusione en enero. Nadie toca el reto de FTMO en curso.

## Qué cambió
1. **`firmas.py` (nuevo).** Contiene `PERFILES` con metas, pérdida diaria y máxima por fase, días mínimos, «día rentable» (≥0.5%), tope de ganancia por día, regla de noticias, prohibición de pendientes e instalador de MT5. Cada cuenta se llama `<firma><n>` y `firma_de()` la reconoce.
2. **`bot_nasdaq.py`:**
   - `P()` devuelve el perfil de la cuenta.
   - `ftmo_dia` y `ftmo_cierre` toman de `P()` la meta, el piso diario y máximo por fase, los días mínimos y la aprobación con una sola fase (E8).
   - The5ers y CTI cuentan solo los días con ≥0.5%. Ya con la meta lograda, no usan el «relleno» de 1 MNQ: siguen con el tamaño normal y una meta del día de +0.55%, igual que en la simulación.
   - E8 cierra el día al llegar a +2%, usando la misma ruta que `meta_ok`.
   - El cierre de las 13:50 los días de Fed aplica solo a FTMO.
   - **The5ers (±2 min de noticias de alto impacto, solo prohíbe ABRIR):**
     - `ventanas_alto_impacto()` toma las noticias USD «High» entre 9:25 y 16:00, con el mismo margen que la ventana de FTMO (−2:30 / +2:15). Sin calendario usa 10:00 y 14:00.
     - `bloquea_entrada()` corta `abrir()` dentro de la ventana, y `poner_pendiente()` desde 90 s antes.
     - El ciclo principal cancela las pendientes del ORB cuando falta poco para una ventana.
     - Cerrar, mover el stop, el freno y el cierre de las 15:55 no se bloquean, porque la regla no los prohíbe.
   - **CTI (sin «bracketing»):** en el estado `esperando` no deja órdenes stop. Si el tick ya rompió el rango (`ask ≥ alto + 1 punto` / `bid ≤ bajo − 1 punto`, el mismo nivel de las pendientes), entra a mercado una vez al día con el stop en el otro extremo (`ruptura_tick`).
3. **`multicuenta.py`:**
   - Acepta cuentas de cualquier firma del bot (con número) y no acepta `lucid` ni `tickmill`.
   - FundedNext arranca por defecto con un inicial de 25,000 y 1.5 MNQ (6 por cada 100K).
   - Si la VM no tiene la terminal de una firma, `carpeta_base()` la instala con el instalador de esa firma o con el genérico de MetaQuotes, y la usa como molde para las copias portables. Al terminar cierra solo la terminal recién instalada.
   - Los procesos hijos ya no reciben los secretos `*_LOGIN/_PASSWORD/_SERVER` de ninguna firma.
4. **`bot_ftmo.yml` y `vigia.py`:**
   - `bot_ftmo.yml` incluye los secretos y variables de las 10 cuentas extra (lista explícita) y guarda `bitacora_nasdaq_*`/`estado_nasdaq_*`.
   - `vigia.py` revisa todos los `estado_nasdaq_*.json`.
5. **«Los datos pegan»:**
   - `investigacion/firmas/coherencia.py` compara regla por regla `firmas.PERFILES` (lo que hará el bot) con `portafolio9.CFDS` (lo que se simuló). La salida está en `coherencia.txt`: 63/63 ✓.
   - `tests/test_multifirma.py` lo corre como prueba.
   - Ajuste hecho: The5ers queda con 8%/5% en ambos lados (la versión de $455). La simulación usó un precio de $545, que es prudente.

## Reglas documentadas por firma (fuente: claude/propfirms-bots-dic2026.md, páginas oficiales al 12-dic)
| Firma | Meta f1/f2 | Diaria | Máxima | Días | Especial |
|---|---|---|---|---|---|
| FTMO 2-Step | 10/5 | 5% | 10% fijo | 4 | IP no EE. UU.; 13:50 Fed en Estándar fondeada |
| Audacity | 10/5 | 7.5% f1, 5% después | 15% f1, 10% después | 4 | EA propio; VPS ok |
| The5ers High Stakes | 8/5 | 5% | 10% | 3 días ≥0.5% | ±2 min noticias: no abrir; tope de $4k por cobro |
| CTI 2-Step | 10/5 | 5% | 10% | 3 días ≥0.5% | sin bracketing; IP del país de registro |
| Blueberry Prime | 8/6 | 4% | 10% | 3 | EA aprobado antes |
| E8 Pro | 8 (1 fase) | 2.5% | 8% | 1 | tope de +2% por día |
| FundedNext 25K | 8/5 | 5% | 10% | 5 | EA/VPS como complementos pagados; 1 sola cuenta |

## Qué pedimos auditar (nivel alto)
1. Que cada regla de la tabla se aplique bien en `ftmo_dia`/`ftmo_cierre` en cada fase (índices de `fase_idx`; E8 de una fase; Audacity con 15% en f1).
2. The5ers: que ninguna orden de apertura pueda ejecutarse dentro de la ventana (incluidas las pendientes ya puestas), sin bloquear cierres ni el freno. Buscar carreras entre la cancelación y `sincronizar`.
3. CTI: que la entrada a mercado no se repita (una al día), lleve stop y no deje pendientes en ningún camino.
4. `multicuenta.py`: aislamiento entre cuentas (secretos, terminales, archivos) y la instalación de terminales en Windows.
5. Que FTMO quede exactamente igual que antes (regresión): mismas metas, piso, días, cierre por Fed y relleno.
6. Que la tabla bot ↔ simulación sea honesta, y que no haya ninguna regla que el bot haga y la simulación no (o al revés) capaz de cambiar los resultados.

Pruebas: `pytest tests/` → 105 pasan (92 anteriores + 13 nuevas).
