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
