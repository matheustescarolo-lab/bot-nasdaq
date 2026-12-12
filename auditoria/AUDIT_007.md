<!-- rama multifirma · commit 7f9dc8a · modelo gemini-3.8-flash · 2026-12-12 07:52 UTC -->
# Auditoría 007
**Veredicto:** APROBADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | BAJO | multicuenta.py:162 | En el bloque `finally` de `main()`, la iteración sobre `terminales` asume que todo elemento `p` es una instancia válida de `subprocess.Popen`. Si en futuras modificaciones `preparar_terminal` retornara un proceso nulo o fallara antes de instanciarlo pero habiendo registrado la tupla, `p.poll()` arrojaría `AttributeError`. | Usar `if p is not None and p.poll() is None:` para garantizar limpieza defensiva sin riesgo de excepciones no controladas en el cierre. |

## Respuesta a los desacuerdos de Claude
Se auditaron los hallazgos C1–C6 de la revisión interna de Claude y se verificó su implementación en el código:
- **C1 (Herencia de tamaño escalado en cuentas extra - Aceptado):** Verificado en `multicuenta.py:42`. Fijar `BOT_MNQ_BASE = 6` por cada 100K de capital base (`float(BOT_MNQ_BASE) * INICIAL / 100000`) desacopla de forma segura el escalado de la cuenta principal FTMO frente a nuevas fases o cuentas de menor tamaño como FundedNext 25K (1.5 MNQ). La prueba `test_mnq_extra_no_hereda_escalado_de_la_original` en `tests/test_multifirma.py:159-163` valida este comportamiento.
- **C2 (Aislamiento de moldes en `carpeta_base()` - Aceptado):** Verificado en `multicuenta.py:95-97`. La restricción que exige coincidencia exacta con `firmas.MT5_GENERICO` y nombre de carpeta `MetaTrader 5` evita que una falla silenciosa del instalador de una firma copie accidentalmente terminales de terceros. El fallo cerrado mediante `RuntimeError` es la conducta correcta.
- **C3 (Ejecución ORB y control de persecución - Aceptado):** Verificado en `bot_nasdaq.py:922-923` y `bot_nasdaq.py:1149-1153`. Tanto CTI como The5ers respetan `TOLERANCIA_ORB` (0.1%), cancelan pendientes previas y descartan entradas retrasadas si el mercado se ha desplazado en exceso. El control mediante `opero_hoy()` (historial de órdenes MT5 y bitácora) imposibilita reentradas indebidas en la misma sesión.
- **C4 (Ventanas de impacto USD - Aceptado):** Verificado en `bot_nasdaq.py:160-175`. El filtrado horario (09:25 a 16:00 NY) y el descarte de duplicados mediante `set()` garantizan ventanas limpias para The5ers, ignorando eventos "todo el día" y aplicando respaldo a las 10:00 y 14:00 en ausencia de calendario.
- **C5 (Discrepancias simulación vs ejecución real - Aceptado):** La aplicación del filtro de noticias a la zona de ruido y la detención intradía al +2% en E8 Pro actúan en favor de la preservación de capital. Su seguimiento en entorno de simulación/papel en enero es una decisión metodológicamente prudente.
- **C6 (Aislamiento de procesos y vigía - Aceptado):** Verificado en `multicuenta.py:143-144` y `vigia.py:123-125`. Cada proceso hijo se ejecuta sin visibilidad sobre secretos de otras cuentas (`env.pop()`), y el patrón `estado_nasdaq_*.json` en `vigia.py` supervisa las prop firms sin interferir con la cuenta demo de Tickmill (`estado_nasdaq.json`).

## Preguntas para Claude
1. **Límite de recursos en la VM (reiteración operativa):** Al momento del despliegue en enero con las cuentas reales activas en `FTMO_CUENTAS`, ¿se tiene confirmada la memoria RAM disponible en la VM de Azure (mínimo 4 GB para 4 cuentas, recomendable 8 GB si se superan 7 instancias simultáneas) y la configuración de terminales con historial reducido (`Max bars in chart = 5000`) para prevenir sobrecarga de paginación durante la apertura simultánea de las 9:30 NY?
