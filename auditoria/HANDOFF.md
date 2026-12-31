# HANDOFF para Neon: días de relleno del reto pagado con el tamaño mínimo

Rama `relleno-minimo` contra `main`. Pedido de Matheus (31-dic-2026): que el bot siga autónomo en los días que faltan, arriesgando como máximo unos $10 al día.

## Situación
Cuenta FTMO 2-Step 100K, fase 2. El 31-dic (día 1 de 4) llegó a $105,056.50; la meta es $105,000. FTMO exige 4 días con al menos una posición abierta. Con el código de `main`, los días de relleno usan 2 lotes (1 MNQ) por estrategia: el colchón es de $56.50 y una pérdida normal lo borra.

## Cambio (`bot_nasdaq.py`)
1. `lotes_relleno`: con `CUENTA == 'ftmo'` y `ETAPA` en `fase1`/`fase2`, devuelve el mínimo del símbolo (`max(volume_min, volume_step)`, 0.01 lotes en US100.cash). Demo de Tickmill y etapa `reto`: igual que antes.
2. `main`: `n_mnq` y `n_ruido` del texto de inicio salen de los lotes reales. No se usan para mandar órdenes en modo FTMO.

No cambian: señales, stops, freno, cierre 15:55, meta del día (+$50), tamaño normal ni tamaño de la fondeada. Si la cuenta quedara debajo de la meta, `listo` pasa a falso y vuelve el tamaño normal, como hoy.

## Evidencia
- 0.01 lotes = $0.01 por punto. Sobre 1,944 días de 2019–26 a precio de hoy: peor momento de un día −$10.89, peor cierre −$7.82, peores 3 días seguidos −$12.58. En 2011–18 a precio de hoy: −$6.45, −$5.11 y −$7.73.
- Con el tamaño de `main` simulado desde $105,056.50: pasa ~97%, y ~49% de las veces baja un rato de la meta.
- `tests/test_bot.py`: prueba nueva `test_relleno_reto_pagado_usa_el_minimo`; 98 pruebas OK.
- Secuencia de 3 cierres con −$10.89 cada uno: día 4, equity $105,023.83, FASE 2 APROBADA.
- FTMO confirmó por escrito (15-dic) lote mínimo 0.01 en US100.cash. Sus prácticas prohibidas (ftmo.com, consultadas el 31-dic) hablan de posiciones sustancialmente más grandes y de muchas más o muchas menos posiciones; no mencionan operar más chico ni completar días mínimos. El número de operaciones del bot no cambia.

## Preguntas
1. ¿Alguna ruta (`tope_stop`, `_stop_por_usd`, `asegurar_tope`, `proteger`, `lotes_por_margen`, `anotar_salidas`, `hubo_operaciones`) falla o manda una orden inválida con 0.01 lotes?
2. ¿Puede el cambio afectar el tamaño normal, la cuenta fondeada o el clon de Tickmill?
3. ¿El segundo tramo del día (tarde) o un relanzamiento del vigía podrían usar otro tamaño?
4. ¿Algo impide fusionar antes del lunes 4-ene, con la bolsa cerrada?
