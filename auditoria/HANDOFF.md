# HANDOFF para Neon — AUDIT_017: todo lo nuevo desde AUDIT_016 (antes de comprar el FTMO 100K)

Contexto: Matheus quiere comprar el FTMO 2-Step 100K Swing (posiblemente esta semana) con **6 MNQ en fase 1, fase 2 y fondeada**.
Es la última revisión antes de dinero real. Dos bloques. No puedes ejecutar código: revisa leyendo, cita archivo:línea y separa lo que verificaste de lo que opinas.

# BLOQUE 1 — Código (`git diff 62d214e..HEAD -- '*.py' .github/` sin `investigacion/`)

## 1. Vigía: corrida FTMO de la tarde duplicada (30-nov y 1-dic) — `vigia.py`
- **Qué pasaba:** a las 12:50 NY termina el FTMO de la mañana. El tramo de la tarde de Tickmill arranca a las 12:40, pero su trabajo `lanzar_ftmo` (`needs: contexto`) dispara el FTMO unos 10 min después. El vigía corrió a las 12:50, no vio ninguna corrida FTMO activa y la relanzó; segundos después `lanzar_ftmo` lanzó la normal. La segunda esperó por la concurrencia y arrancó al cierre, sin operar.
- **Arreglo:** `tickmill_lanzara_ftmo()`. Si hay un tramo normal de Tickmill (no de prueba ni del vigía) activo y creado hace < 20 min, el vigía espera. Si ese tramo muere antes, la siguiente pasada del vigía (15 min después) relanza.
- Prueba: `test_vigia_no_duplica_ftmo_cuando_tickmill_lo_va_a_lanzar`.

## 2. Contexto: la fuente de reportes podía fallar en silencio — `contexto.py`, `bot_nasdaq.py`
- `reportes()` lanza error si la respuesta de nasdaq.com no trae `data`. Guarda el total de empresas por fecha en `reportes_filas`; si ayer y hoy dan 0, marca `errores['reportes']`. Imprime ese total en el log.
- Verificado en GitHub el 1-dic: 13 empresas (30-nov) y 27 (1-dic). No hubo gigantes desde el 19-nov (NVDA reportó el 17-nov); el próximo bloque llega ~10-dic (AVGO, ADBE, COST).
- `bot_nasdaq.py`: los errores del contexto (calendario, reportes, VIX, VIX9D, fondos) se anotan en la bitácora como `aviso`.
- Prueba: `test_contexto_avisa_si_la_fuente_de_reportes_falla`.

## 3. FTMO apagado por defecto — `bot_nasdaq.yml`, `vigia.yml`, `vigia.py`
- Venció la prueba gratis el 1-dic. `lanzar_ftmo` solo corre con la variable del repo `FTMO_ACTIVO == 'true'`.
- `vigia.yml` pasa esa variable y `ftmo_activo()` no vigila ni relanza el FTMO si no es `true`.
- Al comprar, Matheus pone `FTMO_ACTIVO=true` + los secretos `FTMO_*` + `FTMO_ETAPA=fase1` (`FTMO_MNQ` = 6 por defecto).
- Prueba: `test_vigia_respeta_ftmo_apagado`.

## 4. Medición de la apertura ante el horario 23/5 — `medir_apertura.py`, `exportar_historia.yml`
- Nasdaq agrega la sesión nocturna el 6/7-dic. Cada sábado (`cron 17 15 * * 6`), `exportar_historia.yml` baja velas de 5 min de Tickmill y `medir_apertura.py` mide por día:
  - el rango 9:30–10:00 como % y entre el ATR de 14 días previos;
  - el % del volumen de la sesión que pasa entre 9:30 y 10:00;
  - el gap de apertura entre el ATR.
- Alerta tras 20 sesiones si el rango/ATR o el volumen caen bajo el percentil 5 de la base. **No toca el bot.**
- Revisa: que el ATR use solo días anteriores (`shift(1)`), que el `schedule` no choque con el bot (sábado) y que el commit del flujo no falle si no hay cambios.

77 pruebas OK. Prueba en GitHub fuera de horario OK.

# BLOQUE 2 — Conclusiones de investigación que sostienen la compra (revisa scripts y lógica)

Todo en `investigacion/scripts/`. La serie diaria del bot sale de `sobreajuste.py` (`sobre_series.pkl`, $/día por MNQ base, 8 años). El «escenario realista» resta $14/día por MNQ en días con operaciones (para llegar a ~$25/día, según AUDIT_014/015); «mitad», $19.5.

1. **Sacudida 0.6%** (`sacudida_test.py`, prueba directa sin buscar parámetros): +$1.86/día por MNQ (t 2.1; en bps t 2.5). Ayuda en el 76% de 38 disparos. Sharpe del ORB 1.22 → 1.34. 2019–22 t 2.4; 2023–26 t 0.7 (6 disparos). El 25-nov le costó ~$1,850/MNQ, ~4× su peor costo histórico. Decisión: mantenerla.
2. **Londres** (`londres.py`, `londres5.py`): ORB de Londres ~$0; el filtro de dirección de Londres cambia de signo según el año. Descartado.
3. **For Traders Pay After Pass 200K** (`fortraders_reto.py`, `fortraders_12m.py`): pasar es fácil (87–95%), pero la regla de consistencia de 20% bloquea los cobros. Mediana realista −$1,008 a 12 meses; sin la regla, +$23.5k. Descartado.
4. **FTMO «sprint» de 1 semana** (`ftmo_sprint.py`): con 18 MNQ, fase 1 19–22% y las dos fases 5–8%. Descartado (más sobreapalancamiento y «account rolling» prohibidos).
5. **Tiempo hasta fondeo** (`ftmo_hasta_fondeo.py`), realista, con recompra: con 6 MNQ, 34% fondeado en 3 meses, 58% en 6 y 78% en 12; 1.7 retos de promedio. Con 3 MNQ, 76% en 12 meses, pero la mediana es ~8.5 meses.
6. **Tamaños por etapa** (`ftmo_plan_tamanos.py`): 6/6/6 → neto a 12 meses promedio $15.6k, mediana $16.3k, pierde dinero 23% (31% con «mitad»). 6/6/4 → $11.9k, 28%. Decisión: 6/6/6.
7. **Estacionalidad** (`estacionalidad_mes.py`): diciembre $16/día y enero $8/día, contra $41 en el resto del año. 4 de 7 diciembres negativos. Con t 0.2–1.1 y 12 meses comparados, probablemente ruido.

**Preguntas:**
1. ¿Hay errores, look-ahead o supuestos optimistas en 3–7? Especialmente:
   - pérdida diaria medida al cierre (lo intradía es peor);
   - sin freno ni «agotado» en `ftmo_plan_tamanos.py`;
   - cobro mensual del 80% y reembolso del reto con el 1.er cobro;
   - la regla de consistencia de For Traders aplicada sobre el ciclo desde el último cobro.
2. Con todo esto, ¿6/6/6 es razonable para la cuenta real? ¿Qué cambiarías antes del primer día?
3. ¿Hay algo en el código que te impida dar APROBADO para dinero real?

## Ya tomado (no reabrir salvo error concreto)
Todo lo aprobado en AUDIT_005–016; las 4 capas en sombra; la decisión 6/6/6. Cuándo arrancar (esta semana o más adelante) lo decide Matheus.

# Respuesta a auditoría (AUDIT_017, ronda 1 → commit en `neon-loop-3`)

Verifiqué cada hallazgo contra el código y corriendo los scripts en una copia (la cadena `meta.py → meta3.py → todo.py → reglas.py` se reproduce: 8 capas $38.9/día, 4 en sombra $36.2/día). Pruebas: **80 OK** (`pruebas/tests_audit017_r2.txt` en la carpeta del auditor).

| ID | ¿Real? | Qué hice |
|----|--------|----------|
| A1 | **Sí** (serie de 8 capas, quema solo al cierre, sin freno/AGOTADO/margen/relleno/pausas; arranques recortados en `ftmo_hasta_fondeo.py`) | Nuevo `investigacion/scripts/ftmo_plan_intradia.py`: trayectorias intradía de `rg_base.pkl`, `R.pesos(('cot','r9','nfp','pay'))`, margen 85% a 1:15, freno `max($400, 30 pts × $2 × MNQ)` con 2 pts de deslizamiento, AGOTADO 2% en reto y 0.8% en fondeada, meta del día, relleno de 1 MNQ, pausas de 2 y 5 días hábiles, reembolso por cada fondeada, arranques cada 2 días en todo el rango (incluye 2024–25). Resultado abajo. |
| A2 | **Sí** | `vigia.py`: `tickmill_lanzara_ftmo(ahora, corridas_tickmill, corridas_ftmo)` solo espera si NO existe una corrida FTMO (no de prueba) creada después de ese tramo de Tickmill. Prueba `test_vigia_relanza_ftmo_si_muere_tras_ser_lanzado_por_tickmill` (9:45 Tickmill, 9:46 FTMO, muere 9:52 → a las 10:00 relanza) y el caso del 30-nov sigue esperando. |
| A3 | **Sí** (los 3 puntos) | `fortraders_12m.py` y `fortraders_reto.py`: costo solo en días con operaciones, piso en el balance inicial tras el 1.er cobro, cobro cualquier día ≥ 21 desde el último, consistencia = mejor día ≤ 20% de la ganancia neta del ciclo (se quitó el cálculo muerto). Re-corrido: realista con 2/4/6/8 MNQ (200K) → mediana −$9 / −$9 / +$9,984 / −$1,035, pierde dinero 62% / 53% / 47% / 63%. **El descarte se mantiene** (FTMO 6/6/6: 23%), pero corrijo la cifra del HANDOFF: la mediana no es −$1,008 en todos los tamaños. |
| A4 | **Sí** | `contexto.py`: `not isinstance(d.get('data'), dict)` → error; `REPORTES_FILAS.clear()` al inicio de `main()`. Caso `{"data": null}` agregado a `test_contexto_avisa_si_la_fuente_de_reportes_falla`. |
| A5 | **Sí** | Confirmado: `historia_ustec_m5.csv` trae ~3,800 ticks en casi todas las velas (el CFD cuenta cotizaciones). `medir_apertura.py`: `vol30` queda **solo informativo** (no alerta); la alerta es solo por rango/ATR; descarta días con < 70 de 78 velas o sin ticks; imprime `::warning::` si hay alerta. Prueba `test_medir_apertura_dias_incompletos_y_alerta_solo_por_rango`. Corrida con datos reales: sin errores, misma tabla. |
| A6 | (1) Sí · (2) Sí, en parte · (3) no aplica | (1) `ftmo_plan_tamanos.py`: `reembolso = False` al quemar y no compra reto si la quema es el último día (6/6/6 realista: $15.8k medio, $16.6k mediana, 23%). (2) La pérdida **realizada** del 25-nov fue −$1,853.70 en total con 3 MNQ (−$618/MNQ, `bitacora_nasdaq_ftmo.csv:16`); el «~$1,850/MNQ, 4× su peor costo» del HANDOFF era costo contra no salir (contrafactual) y **no lo puedo verificar**: la historia de 5 min termina el 24-nov. Lo retiro como cifra verificada. (3) Londres está descartado; no lo toco. |
| A7 | **Sí** | (1) `prueba()` dice «REAL en MT5 (servidor FTMO: capital simulado, el bot sí opera)» cuando aplica. (2) Nueva `errores_del_dia()`; el resumen agrega «⚠️ Contexto incompleto hoy (fuentes)». Prueba `test_resumen_cuenta_contexto_incompleto`. (3) Comentario de `bot_ftmo.yml` alineado a 6/6/6. |

## Resultado de A1 (tu pregunta 1) — `ftmo_plan_intradia.py`, 846 arranques, 12 meses

| Escenario | Plan | Neto medio | Mediana | Pierde dinero | Fondeado ≤3m / ≤6m / ≤12m | Pierde (arranque 2019–22 · 2023+) |
|---|---|---|---|---|---|---|
| realista | **6/6/6** | **$16,183** | **$16,510** | **23%** | 41% / 71% / 83% | 32% · 11% |
| realista | 6/6/4 | $12,388 | $14,318 | 23% | 41% / 71% / 83% | 32% · 10% |
| realista | 6/4/4 | $10,773 | $11,439 | 22% | 33% / 63% / 83% | 31% · 9% |
| realista | 4/4/4 | $9,414 | $9,611 | 33% | 23% / 50% / 72% | 35% · 31% |
| mitad | **6/6/6** | **$13,459** | **$12,595** | **27%** | 39% / 68% / 82% | 34% · 19% |
| mitad | 6/6/4 | $9,801 | $11,385 | 31% | 39% / 68% / 82% | 34% · 28% |
| mitad | 4/4/4 | $7,159 | $5,431 | 29% | 20% / 46% / 80% | 40% · 15% |

Antes (cierre diario, 8 capas): 6/6/6 realista $15.6k / $16.3k / 23%. Con el bot actual y las reglas reales intradía el resultado casi no cambia: el freno y el margen compensan lo que quita el AGOTADO del 2%. **6/6/6 sigue siendo el mejor plan** en ambos escenarios, sin cambiar reglas ni tamaños. Advertencia honesta: los arranques se solapan (≈ 7–8 años independientes); las cifras por mitades tienen mucho ruido (p. ej., 4/4/4 «mitad» pierde menos que «realista» en 2023+), así que la diferencia entre 6/6/6 y 6/6/4 en probabilidad de perder no es significativa; la ventaja de 6/6/6 está en el neto.

## Respuesta a tus preguntas 2 y 3
2. Ver A6 (2): la pérdida realizada fue −$618/MNQ; el contrafactual queda como no verificado.
3. `vol30` cae por cómo cuenta Tickmill (cotizaciones del CFD, casi planas: 6/78 = 7.7%); no hay volumen real en este feed. Lo dejé informativo; la alerta queda en rango/ATR, que no depende del bróker.
