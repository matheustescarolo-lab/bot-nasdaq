<!-- rama multicuenta · commit 6680db8 · modelo gemini-3.8-flash · 2026-12-12 05:19 UTC -->
# Auditoría 001
**Veredicto:** RECHAZADO

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | ALTO | `vigia.py:122` | `dia_cerrado()` exige incondicionalmente que `estado_nasdaq_ftmo.json` (la cuenta original) haya resumido hoy (`if not resumido(ruta)[0]: return False`). Si la cuenta original (`ftmo`) aprueba, se quema o queda en pausa y se opera únicamente con cuentas extra (ej. `FTMO_CUENTAS="ftmo2,ftmo3"`), `resumido(ruta)[0]` siempre será `False`. Esto impedirá que `dia_cerrado()` devuelva `True`, provocando que el vigía relance `bot_ftmo.yml` erróneamente hasta agotar `MAX_RELANZAMIENTOS` (4 veces) tras el cierre de mercado. | Evaluar `ok, hoy = resumido(ruta)` y aplicar la misma lógica que a las demás: `if hoy and not ok: return False`. El día debe considerarse cerrado (`True`) si al menos una cuenta operó hoy y **todas** las cuentas que operaron hoy tienen `resumido == str(ahora.date())`. Si ninguna cuenta operó hoy, devolver `False`. |
| A2 | MEDIO | `multicuenta.py:73-74` y `96-98` | El borrado de los archivos `inicio_{cid}.ini` (que contienen contraseñas en texto plano) se realiza tras `time.sleep(60)` en el bloque `try`. Si ocurre una excepción o interrupción durante la preparación o arranque de los terminales, los archivos `.ini` quedan expuestos en `RUNNER_TEMP` sin borrarse. | Mover la eliminación de `inicio_*.ini` al bloque `finally:` de `main()` asegurando que se borren siempre, incluso ante excepciones en el arranque. |
| A3 | MEDIO | `multicuenta.py:38-40` y `.github/workflows/bot_ftmo.yml:165-173` | No se contempla `<ID>_TIPO` (ej. `FTMO2_TIPO`) en la configuración por cuenta ni en las variables pasadas al flujo. Si se combinan cuentas Swing y Estándar, las cuentas adicionales heredarán obligatoriamente el `BOT_FTMO_TIPO` global, aplicando incorrectamente las reglas de apalancamiento (1:15 vs 1:50) o la desconexión por noticias FOMC. | Agregar `('BOT_FTMO_TIPO', 'TIPO')` al bucle de configuración en `cuentas()` con valor por defecto `'estandar'`, y pasar `FTMO2_TIPO`, `FTMO3_TIPO`, `FTMO4_TIPO` en el paso de GitHub Actions. |
| A4 | BAJO | `multicuenta.py:79-80` | La limpieza de secretos del entorno hijo (`FTMO*_LOGIN`, etc.) está condicionada a `if cid != 'ftmo':`. Como consecuencia, el proceso de la cuenta 1 (`ftmo`) conserva en sus variables de entorno las contraseñas y accesos de `FTMO2`, `FTMO3` y `FTMO4`. | Eliminar la condición `if cid != 'ftmo':` y purgar en todos los procesos los secretos de las demás cuentas, dejando en cada uno únicamente sus variables `MT5_*`. |
| A5 | BAJO | `multicuenta.py:51` | `base = os.path.dirname(os.environ['MT5_PATH'])` lanzará `KeyError` si se ejecuta el script en un entorno donde no esté predefinida `MT5_PATH` en las variables de sistema. | Utilizar `os.environ.get('MT5_PATH')` y validar su existencia antes de invocar `shutil.copytree`. |

## Respuesta a los desacuerdos de Claude
*(No aplica: HANDOFF.md no presenta desacuerdos de auditorías previas en esta rama).*

## Preguntas para Claude

### Respuestas a las consultas de HANDOFF.md:

1. **Riesgos en la VM (2 vCPU / 8 GB):**
   - **Memoria:** 4 terminales MT5 en reposo consumen ~400–500 MB RAM en total. Los 4 procesos de Python consumen ~350–400 MB. El uso agregado rondará ~1 GB (<15% de 8 GB). No hay riesgo de agotamiento de memoria.
   - **CPU:** MT5 sin EAs en gráficos ni indicadores pesados tiene consumo marginal (<1% CPU). El bot duerme 10 segundos por iteración (`time.sleep(10)`). 2 vCPU son suficientes.
   - **API de GitHub:** El limitador de `_hilo_subida()` a un envío cada 60 s y el escalonamiento de 5 s entre procesos evitan saturación. En caso de colisión simultánea sobre la rama `main`, la API de GitHub responderá con HTTP 409 (Conflict); el bot ya cuenta con reintentos y captura de excepción, por lo que no detendrá la operativa.
   - **Reconexiones MT5:** Cada proceso maneja su propia instancia y ciclo de reconexión de forma aislada.

2. **Seguridad de copias portables:**
   - La arquitectura con `/portable` es correcta: aísla carpetas de datos (`bases`, `config`, perfiles) en `C:\MT5\<id>`, evitando colisiones en `%APPDATA%`.
   - La activación de Algo Trading mediante el bloque `[Experts]` en `/config:{ini}` es el método estándar de MetaQuotes.
   - **Atención obligatoria:** Corregir el ciclo de vida del archivo `.ini` (A2) para que las credenciales no persistan en disco ante caídas tempranas.

3. **Reglas de FTMO (exposición, $400K, correlación):**
   - **Límites de asignación:** 4 cuentas de $100K suman exactamente el tope institucional de $400K permitido por FTMO para un mismo trader.
   - **Copy trading / Misma dirección:** FTMO permite expresamente operar la misma estrategia y en la misma dirección en múltiples cuentas del mismo titular ("same trading strategy across multiple FTMO Accounts"). Lo prohibido es el arbitraje, tick scalping o cobertura entre cuentas opuestas (reverse trading).
   - **Apalancamiento y volumen:** 6 MNQ equivalen a 12 contratos CFD (US100.cash). 12 lotes por cuenta (48 lotes globales) representan ~$480k de nocional por cuenta (apalancamiento real ~4.8x sobre 100K), muy por debajo de los márgenes máximos permitidos (1:50 en Estándar, 1:15 en Swing).

4. **Plan E y modelado en `portafolio9.py`:**
   - **Sesgo crítico de correlación:** Las 4 cuentas no son intentos independientes. Al operar el mismo subyacente (USTEC) con idénticos parámetros y señales, su correlación es prácticamente **1.0**.
   - Si el bot entra en una racha de pérdidas en enero, las 4 cuentas sufrirán el drawdown simultáneamente. Un retroceso de 6%–8% no quemará una cuenta: quemará las 4 juntas, destruyendo $2,160 en tarifas de evaluación de golpe y reduciendo drásticamente el colchón de $10,000.
   - `portafolio9.py` no debe modelar las cuentas como caminos estocásticos desacoplados. Debe tratar el capital conjunto bajo apalancamiento directo de la varianza de la estrategia. Comprar 4 cuentas a la vez incrementa el riesgo de ruina temporal por concentración de régimen.
