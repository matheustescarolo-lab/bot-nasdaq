# HANDOFF para Neon — Multicuenta FTMO (plan E: 4 cuentas desde enero)

Rama `multicuenta`. Objetivo: que el MISMO bot opere hasta 4 cuentas FTMO 2-Step 100K a la vez (tope de FTMO $400K), para el plan E: comprar 3 retos más en enero en vez de esperar el primer cobro. **Inerte hasta que Matheus cree la variable del repo `FTMO_CUENTAS`**: sin ella, `bot_ftmo.yml` corre exactamente los mismos pasos de hoy (una cuenta).

## Cambios
1. `bot_nasdaq.py`: `es_ftmo()` (se evalúa en cada llamada) reemplaza los 12 `CUENTA == 'ftmo'` / `!= 'ftmo'`: `ftmo`, `ftmo2`, `ftmo3`, `ftmo4` son cuentas FTMO reales con las mismas reglas. `ES_FTMO` solo para el `MODO` por defecto. `ETIQUETA` separa los issues de resumen («FTMO 2»…). Estado y bitácora ya iban por sufijo (`estado_nasdaq_ftmo2.json`). `iniciar()` pasa `portable=True` si `MT5_PORTABLE=1`.
2. `multicuenta.py` (nuevo): un runner propio solo toma un trabajo a la vez, así que NO se usa una matriz de GitHub. Un solo trabajo abre una terminal por cuenta (la original con la instalación de hoy; las extra con una copia portable en `C:\MT5\<id>`), borra cada `.ini` con la contraseña en cuanto abre y lanza un proceso `bot_nasdaq.py` por cuenta, cada uno solo con SUS credenciales. Una cuenta extra sin variables propias arranca en `fase1` con 100K: nunca hereda la etapa de la original. Falla en rojo si cualquier cuenta falla.
3. `bot_ftmo.yml`: los pasos «Abrir MetaTrader» y «Correr el bot» quedan con `vars.FTMO_CUENTAS == ''`; el paso nuevo corre `multicuenta.py` si la variable existe; el guardado sube `bitacora_nasdaq_ftmo*.csv` y `estado_nasdaq_ftmo*.json`.
4. `vigia.py::dia_cerrado()`: el día está cerrado si la cuenta original resumió hoy Y también cualquier otra cuenta FTMO que operó hoy.
5. `tests/test_multicuenta.py`: 4 pruebas (configuración, cuentas sin secretos o inválidas, etapa por defecto, vigía con varias cuentas, `es_ftmo`). Suite completa: 92 pruebas OK.

## Contexto del plan E (investigación ya en `main`, `investigacion/escala/RESULTADO.md`)
Bootstrap de `portafolio9.py` (portafolio8 aprobado + escalado aprobado en AUDIT_001 (a)): +3 FTMO desde el inicio y reserva de recompras de $10k. Probabilidad de ≥$50k en 2027: 41% contra 20% del plan aprobado; pierde dinero en 2027: 30% contra 37%; bolsillo máximo mediano $6.5k (peor $10.2k). Sin DAX (descartado en AUDIT_002).

## Preguntas
1. ¿Algún riesgo en correr 4 procesos del bot a la vez en la misma VM (2 vCPU / 8 GB): API de GitHub (subidas de estado con sufijos distintos), reconexiones de MT5, memoria?
2. ¿La copia portable de la terminal es segura (sesiones separadas, Algo Trading activado por cuenta)?
3. Las 4 cuentas abren las mismas operaciones en la misma dirección. ¿Ves alguna regla de FTMO (exposición combinada, «account rolling», tope de $400K) que esto pueda romper con 6 MNQ por cuenta?
4. ¿El plan E (comprar 3 retos en enero con reserva de $10k) te parece razonable como uso de capital, o ves un sesgo en cómo lo modela `portafolio9.py` (las 4 cuentas comparten las mismas trayectorias del bot)?
