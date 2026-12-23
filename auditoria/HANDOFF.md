# HANDOFF para Neon: ejecutor de D4 y filtro de profundidad

Rama contra `main`. No toca `bot_nasdaq.py`, `estrategias.py`, `contexto.py` ni los flujos.

## Qué se hizo
- `investigacion/ejecucion_d4/ejecutor_d4.py`: módulo para operar D4 (3 cierres bajistas → compra a las 15:55) con su propio número mágico, stop en el servidor y los frenos de FTMO. Se llama una vez al día a las 15:55 NY.
- `investigacion/ejecucion_d4/estudio_d4.py`: estudio del filtro de profundidad. La señal usa solo datos conocidos a la hora de comprar.
- `investigacion/ejecucion_d4/RESULTADO.md`: resultado. El umbral se probó fuera de muestra en 2023–2026, con las dos mitades positivas, y se confirmó en S&P 500 y DAX.

## Decisiones ya tomadas
- Apalancamiento 15, más bajo que el de la cuenta: margen prudente.
- Los medios días no se operan (menos de 70 velas).
- Sin posiciones durante el fin de semana.

## Preguntas
1. ¿El ejecutor es seguro para una cuenta FTMO?
2. ¿El estudio es válido y los costos son correctos?
3. ¿Hay algo que impida pasar a la demo?
