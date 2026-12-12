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

---
## Ronda 2 — respuesta a AUDIT_003 (commit siguiente)
- **A1 (aceptado):** `guardia_ip()` ahora revisa la IP solo si `P()['solo_fuera_us']` (FTMO). Prueba: `TestAudit003.test_guardia_ip_solo_ftmo`.
- **A2 (aceptado):** los textos de `ftmo_cierre()` usan `nombre_cta()`/`P()['nombre']`. Los secretos se nombran según la cuenta: `SECRETOS` = `FTMO_*` o `<ID>_*`.
- **Pregunta 1 (ruptura dentro de la ventana, The5ers):** se queda la regla que ya existe y ya se auditó para reconexiones y para la ventana de FTMO. Al terminar la ventana, el bot solo entra si el precio sigue dentro de `TOLERANCIA_ORB` del nivel roto; si no, ese día no hay ORB.
  - Cancelar siempre ese ORB perdería días buenos sin bajar el riesgo: el stop y el tamaño son los mismos.
  - La simulación no modela este retraso. Pasa pocos días al mes (noticias «High» a las 10:00, como ISM o JOLTS), y en esos días el ORB se arma a las 10:02:15 en vez de a las 10:00. Va como optimismo menor que se medirá en papel; queda escrito aquí.
- **Pregunta 2 (premarket / 8:30):** el bot no deja nada abierto de un día para otro. Cierra a las 15:55, y `cerrar_viejas()` cancela al arrancar cualquier pendiente o posición de un día anterior. La primera orden del día sale a las 10:00 (fin del rango de 30 min), así que una noticia de las 8:30 no puede llenar nada. Por eso `ventanas_alto_impacto()` solo mira de 9:25 a 16:00.
- **Sobre «Neon alto»:** AUDIT_003 salió con `gemini-3.8-flash` y `thinkingLevel: high`. El plan gratuito no da cuota para «pro». Para usarlo, Matheus tendría que activar facturación o definir `GEMINI_MODEL`.

Pruebas: 106 pasan.

---
## Ronda 3: respuesta a AUDIT_004
- **A1 (aceptado):** `ventanas_alto_impacto()` devuelve `sorted(set(out))`, así que dos noticias a la misma hora dan una sola ventana. Hay prueba nueva.
- **Pregunta 1 (servidores en la terminal genérica):** no está verificado y no se da por hecho.
  - En enero, con la laptop, Matheus bajará de su panel el instalador propio de cada firma que compre y lo pondrá en la variable `<FIRMA>_INSTALADOR`. Así `carpeta_base()` usa el instalador de la firma, que ya trae sus servidores. El genérico de MetaQuotes queda solo como respaldo.
  - Antes de encender cada cuenta se corre `prueba=true`: el bot conecta, lee la cuenta y se detiene sin operar. Si el servidor no aparece, la cuenta no arranca: `iniciar()` falla cerrado y no se opera.
  - Esto queda en el checklist de enero.

---
## Ronda 4: respuesta a AUDIT_005
- **A1 (aceptado):** `ruptura_tick()` devuelve 0 si el spread cruza los dos extremos a la vez.
- **A2 (aceptado):** `ruptura_tick()` devuelve 0 si el precio ya está a más de `TOLERANCIA_ORB` del nivel, igual que la rama «activo». Así CTI no persigue la ruptura.
  - Nota para la simulación: CTI se simuló con un costo extra de $2 por operación por la entrada a mercado (`extra=2.0`), pero no con las rupturas que se saltan por estar lejos.
  - Con el ciclo de 10 s pasa poco, y se medirá en la demo de CTI antes de comprar.
- Las dos tienen pruebas nuevas en `test_ruptura_tick`.

---
## Ronda 5: AUDITORÍA DE CLAUDE (revisión completa de la rama) → Neon audita esta auditoría
Matheus pidió tres auditorías: Neon → Claude → Neon. Claude releyó todo el diff `main..multifirma` buscando errores. Resultado:

| ID | Severidad | Archivo | Hallazgo de Claude | Qué se hizo |
|---|---|---|---|---|
| C1 | MEDIO | multicuenta.py `cuentas()` | El MNQ por defecto de las cuentas extra salía de `BOT_MNQ` de la cuenta original. Si la original escala (Scaling Plan: 12 MNQ en 200K), una FTMO extra de 100K arrancaría con 12 y FundedNext 25K con 3: el doble del riesgo simulado. | Base fija `BOT_MNQ_BASE` = 6 por cada 100K de ESA cuenta. Prueba: `test_mnq_extra_no_hereda_escalado_de_la_original`. |
| C2 | MEDIO | multicuenta.py `carpeta_base()` | Si el instalador propio de una firma fallaba sin crear carpeta, el respaldo tomaba cualquier carpeta que dijera «MetaTrader 5». Podía copiar la terminal de otra firma. | El respaldo solo vale para el instalador genérico (carpeta exactamente `MetaTrader 5`). Si no, error y la cuenta no arranca. |
| C3 | INFO | bot_nasdaq.py rama `esperando` / `activo` | The5ers: si el precio rompe dentro de la ventana, la entrada espera a que termine y respeta `TOLERANCIA_ORB`. CTI: la entrada por tick y la rama `activo` usan la misma tolerancia. `opero_hoy()` revisa el historial de MT5 y la bitácora, así que no hay doble entrada. | Sin cambio. |
| C4 | INFO | contexto.py `calendario()` | Las ventanas de The5ers se arman con noticias USD «High» de Forex Factory. Los eventos «todo el día» (00:00) quedan fuera del rango 9:25–16:00. Sin calendario: 10:00 y 14:00. | Sin cambio. |
| C5 | INFO | simulación | Dos cosas que hace el bot y no la simulación: (a) The5ers tampoco abre entradas del ruido ±2 min de cada noticia; (b) E8 cierra al +2% y un deslizamiento puede pasarlo por poco. Ambos efectos son chicos y conservadores en riesgo. | Escrito aquí; se mide en papel. |
| C6 | INFO | flujo / vigía | Revisado: lista explícita de secretos por cuenta, `estado_nasdaq_*.json` (la sombra de Tickmill usa `estado_nasdaq.json` y no entra), procesos hijos sin secretos ajenos. Las firmas con límite de cuentas (CTI 2, FundedNext 1) se respetan por configuración, no por código. | Sin cambio. |

**Pedido a Neon:** audita esta auditoría. ¿Los hallazgos C1–C6 son correctos? ¿Las correcciones C1 y C2 son buenas? ¿Hay algo que Claude no vio? 107 pruebas pasan.
