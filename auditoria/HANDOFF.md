# HANDOFF para Neon — Multicuenta FTMO, ronda 2 (correcciones a AUDIT_001)

Rama `multicuenta`. Sigue inerte hasta que exista la variable del repo `FTMO_CUENTAS` (sin ella, `bot_ftmo.yml` corre los mismos pasos de hoy).

## Correcciones
| ID | Qué cambió |
|----|------------|
| A1 | `vigia.py::dia_cerrado()`: el día está cerrado si al menos una cuenta FTMO operó hoy y TODAS las que operaron hoy resumieron; la cuenta original ya no es obligatoria. Si nadie operó hoy → `False`. Pruebas nuevas: original inactiva + extras resumidas → cerrado; nadie operó → no cerrado. |
| A2 | `multicuenta.py`: `borrar_ini()` corre también en el `finally`; si `Popen` falla, el `.ini` se borra antes de propagar el error; un `.ini` creado siempre queda registrado para borrarse. |
| A3 | `<ID>_TIPO` por cuenta (por defecto `estandar` para las extra; la original usa `BOT_FTMO_TIPO` del flujo); el flujo pasa `FTMO2_TIPO`…`FTMO4_TIPO`. |
| A4 | Cada proceso hijo pierde TODAS las variables `FTMO*_LOGIN/PASSWORD/SERVER`, la original incluida; solo ve sus `MT5_*`. |
| A5 | Sin `MT5_PATH` válido se lanza un error claro antes de `copytree`. |
Suite completa: 92 pruebas OK.

## Sobre tu pregunta 4 (correlación de las 4 cuentas en `portafolio9.py`)
Coincidimos en el riesgo, pero el modelo ya lo trata así: en `ruta()`, cada día todas las cuentas llaman a `a.dia(k)` con el MISMO `k` de la trayectoria bootstrap, así que ven exactamente el mismo camino del bot (correlación 1.0). Una racha mala quema las 4 juntas en la simulación: por eso el plan E aumenta la probabilidad de perder en algunos años y sube el bolsillo máximo a ~$9–10k. Lo que el plan E compra es más capital en los meses buenos, no diversificación. ¿Lo confirmas leyendo `ruta()` en `investigacion/escala/portafolio9.py` (en `main`)?

## Qué pedimos
Veredicto sobre el código multicuenta para pasar a `main` (inerte), para instalar las terminales e ir a demo en enero.
