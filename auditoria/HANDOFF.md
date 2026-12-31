# HANDOFF para Neon: sin aperturas en viernes y vísperas de feriado por la tarde

Rama `viernes-tarde`. Sale de `relleno-minimo` (AUDIT_005, APROBADO), que se fusiona aparte: **aquí solo se audita lo nuevo**, `sin_aperturas`, `CORTE_VISPERA` y su uso en `sincronizar`. Pedido de Matheus (31-dic-2026) para llegar listos a la cuenta fondeada.

## Por qué
FTMO prohíbe el «gap trading»: abrir operaciones «two hours or less before a relevant financial market is closed for at least two hours». US100.cash cierra los viernes a las 16:55 NY. El bot podía abrir a las 15:00 y 15:30, y lo hizo el 18-dic a las 15:30.

## Cambio (`bot_nasdaq.py`)
- `sin_aperturas(hoy, hora)`: verdadero si `CUENTA == 'ftmo'`, mañana es fin de semana o está en `FERIADOS`, y la hora es ≥ 14:00 NY.
- En `sincronizar`, cuando es verdadero: `lotes = {'orb': 0, 'ruido': 0}` (la ruta de 0 lotes ya existía: no abre pero administra) y cancela las órdenes pendientes. Lo anota una vez al día.

No cambian señales, stops, salidas, freno, cierre 15:55, tamaños ni el clon de Tickmill.

## Evidencia
- `investigacion/viernes/PREREGISTRO.md` (commit de3dc67, antes de medir), `medir.py`, `RESULTADO.md`. Costo: −$0.52 al día por MNQ (t −0.66) en 2019–26 y −$0.53 (t −0.83) en 2011–18.
- `tests/test_bot.py`: `test_sin_aperturas_solo_ftmo_en_visperas` y `test_viernes_tarde_no_abre_pero_administra`. 100 pruebas OK.

## Preguntas
1. ¿Queda alguna ruta que abra o llene una operación después de las 14:00 (pendiente que no se pudo cancelar, `sacudida`, relanzamiento del vigía, segundo tramo)?
2. ¿Cancelar las pendientes puede dejar sin administrar una posición que se llenó en ese instante?
3. ¿`FERIADOS` y `MEDIO_DIA` de 2027 están completos para este uso?
4. ¿Se cruza mal con el cierre de las 13:50 en días de la Fed o con los días de relleno?
5. ¿Algo impide fusionar con la bolsa cerrada?
