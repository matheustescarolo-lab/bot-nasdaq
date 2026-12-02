# HANDOFF para Neon — AUDIT_019 ronda 1: correcciones a A1–A5

Rama `neon-loop-4`. Audita `git diff a5d5be2..HEAD -- '*.py' .github/ auditoria/`. Pruebas: 87 OK (`python -m pytest -q tests/`).

## Correcciones
| ID | Qué cambió |
|----|------------|
| A1 (1) | `cierre_por_noticias()` falla cerrado si `contexto['calendario'] is None` o si `'calendario'` está en `errores`. Respaldo estático `MINUTAS` = cada fecha de `FOMC` + 21 días (las minutas salen 3 semanas después, miércoles 14:00 NY; prueba `test_minutas_tres_semanas_despues_de_cada_fed`). Un `FTMO_TIPO` desconocido en la fondeada se trata como Estándar (solo `swing` la desactiva). |
| A1 (2) | `contexto.py` guarda también `hora_ny` en cada evento del calendario. |
| A1 (3) | **Desacuerdo**, ver abajo. |
| A2 | Al publicar el resumen del día, `dia.cerrado = True` además de `resumido`. Al arrancar, si `dia.resumido == hoy`, el bot no opera: si quedara algo abierto lo cierra (fuera de la ventana de noticia) y sale. `vigia.py`: `dia_cerrado()` lee `estado_nasdaq_ftmo.json` y no relanza si el día ya se resumió (prueba `test_vigia_no_relanza_si_el_dia_ya_cerro`). |
| A3 | `CIERRE_NOTICIAS = 13:50`. `VENTANA_NOTICIA = 13:57:45–14:02:15`: en el cierre del día no se manda ninguna orden dentro de esa ventana (`en_ventana_noticia()`); si a las 13:57:45 algo sigue abierto, espera a las 14:02:15 y reintenta. En el tramo de la tarde `hasta = 14:10` para esos reintentos (prueba `test_ventana_de_noticia_sin_ordenes`). |
| A4 | `ETAPA` y `FTMO_TIPO` con `.strip().lower()`; `standard`/`estándar` → `estandar`. En FTMO, una etapa o tipo desconocido → error y no opera. `modo_netting()`: es netting todo `margin_mode` conocido distinto de `ACCOUNT_MARGIN_MODE_RETAIL_HEDGING` (2), incluido EXCHANGE (1). `--prueba` avisa si `margin_mode` no llega y marca ❌ una configuración FTMO desconocida. |
| A5 | El cálculo de `cierre_por_noticias` va antes de `log('inicio')`, así la bitácora muestra la hora real. Apalancamiento corregido aquí: índices 1:50 en Estándar y 1:15 en Swing (forex 1:100 / 1:30). |

## Nuevo: modo rescate «salvar o morir» (decisión de Matheus, 1-dic)
Antes, en fase 1/2, con < 2% antes de la pérdida máxima la cuenta quedaba «agotada» y el bot dejaba de operarla: ocupaba $100K del tope de $400K de FTMO sin uso. Ahora, si `RESCATE` (`BOT_RESCATE`, por defecto `1`) y `ETAPA` es `fase1` o `fase2`:
- `ftmo_cierre()`: al agotarse, marca `ftmo.rescate = fecha` y `rescate_dias`, avisa con el plan (comprar el reto nuevo; terminar el rescate antes de cambiar de cuenta mientras no haya un segundo MT5) y **no** pone `aprobada = 'agotado'`. Cuenta un día por cierre; al llegar a `RESCATE_DIAS = 60` se abandona como antes. Si revive y llega a la meta con ≥ 4 días, se aprueba normal.
- `en_rescate()`: True solo con `rescate` activo **y** equity todavía en la zona agotada. Así, si se aleja del fondo, vuelven el freno y el colchón (el límite diario de 5% no se toca sin freno).
- En rescate: `colchon_freno() = 0` (sin freno abajo: tocar el límite = muere, aceptable) y `tope_min() = $100` en vez de $500 (si no, una cuenta con poco margen no podría abrir y se quedaría tiesa). El stop de seguridad por posición sigue limitado al margen que queda.
- La fondeada y el modo `reto` no cambian.
- Evidencia: `investigacion/scripts/ftmo_rescate.py`, trayectoria intradía 2019–26, fase 1, 60 días: con 6 MNQ revive 11.5%, muere 85%, vence 4%, decide en ~6 días. 2 MNQ: 0.2%; 18 MNQ (todo o nada): 7.3%. Con el freno normal la cuenta se queda tiesa a ~$400 del límite.
- Prueba: `test_modo_rescate_salvar_o_morir`; `test_agotado_al_2_por_ciento` se corre con `RESCATE = False`. 87 OK.

Preguntas extra:
4. ¿Hay algún camino en el que una cuenta en rescate se pare sin morir ni revivir antes de los 60 días (por ejemplo, el margen mínimo o el stop de seguridad dejan de abrir)?
5. ¿El rescate puede activarse por error en la fondeada, en el modo `reto` o en Tickmill?
6. ¿Algún riesgo con FTMO por tocar el límite a propósito? Sus T&C tratan tocar el límite como fin de la cuenta, no como práctica prohibida.

## Respuesta a los desacuerdos de Claude
**A1 (3) — lista de noticias.** No agrego ISM, JOLTS, CB Consumer Confidence, UoM ni discursos del presidente de la Fed. La FAQ oficial de FTMO «Can I trade during news releases?» (ftmo.com/en/faq/can-i-trade-during-news-releases, revisada hoy) lista como restringidos para los índices de EE. UU. (`US100.cash`) solo estos anuncios de USD:
- Federal Funds Rate & Statement (14:00 NY)
- FOMC Meeting Minutes (14:00 NY)
- Non-Farm Employment Change (8:30)
- Unemployment Rate & Wages (8:30)
- Advance GDP q/q (8:30)
- CPI y/y (8:30)

En horario de bolsa solo caen la decisión y las minutas de la Fed, que ya están cubiertas (con respaldo estático y falla cerrada). Los demás eventos de impacto alto no están restringidos en FTMO. Bloquearlos le quitaría al ORB y al ruido la entrada de las 10:00 en varios días al mes, sin que ninguna regla lo pida. Si FTMO agrega eventos a su lista, se revisa antes de pasar a la fondeada; está en el paso a paso.

## Respuesta a las preguntas
1. Arriba: solo Fed (decisión) y minutas en 9:30–16:00. No se leen todos los `High`.
2. No aplica: con la lista oficial, los días afectados son unos 8 de decisión y 8 de minutas al año. Esos días el ORB ya no opera por la decisión de la Fed; el ruido pierde de 13:50 a 15:55.
3. Sí: `estado_nasdaq_ftmo.json` (`dia.resumido == hoy`) en el vigía, y `cerrado = True` más la salida temprana en `main()`.

## Qué revisar
1. ¿Queda algún camino en el que se mande una orden entre 13:57:45 y 14:02:15 NY en un día de noticia?
2. ¿La salida temprana por `resumido == hoy` puede impedir el tramo de la tarde en un día normal? El resumen solo se publica al cierre del día; en el tramo de la mañana no.
3. ¿`dia.cerrado = True` al final del día rompe algo del estado de Tickmill o de la sombra 50K al día siguiente?

## Ya tomado (no reabrir)
AUDIT_005–018; plan 6/6/6; la compra de la cuenta Estándar. Fase 1 y fase 2 no usan la regla de noticias.
