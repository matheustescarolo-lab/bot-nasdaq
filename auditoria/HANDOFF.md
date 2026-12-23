# HANDOFF para Neon: rondas 18 y 19 (investigación; no cambia el bot)

Rama `ronda19` contra `main`. Pedidos de Matheus (23-dic-2026). No se tocan `bot_nasdaq.py`, `estrategias.py`, `contexto.py` ni los flujos.

## Ronda 18 (`investigacion/ronda18/`): un bot hecho para 2025–26 → descartado
La mejor de ~42,000 versiones gana eligiendo y midiendo en los mismos días (+$71/día) y pierde en días que no vio (−$23/día; bot actual +$15).

## Ronda 19 (`investigacion/ronda19/`): un bot que reconoce el contexto → a papel
Ver `RESULTADO.md`. Los scripts tienen rutas locales a propósito: se corren en la carpeta del estudio.

## Preguntas
1. ¿Hay fuga de futuro en `run.py`? Revisa `Z.shift()`, la normalización con `expanding`, los días candidatos `H = arange(S0, t)` y el escalado a igual riesgo (`shift` del año anterior).
2. ¿El placebo (desplazar las decisiones en el tiempo) es justo? ¿Y en `mundo.py`?
3. Fueron 6 recetas y 1 sobrevivió. ¿La prueba en 5 mercados basta para mandarla a papel? ¿Exageramos con un Stouffer de 1.71 (1.59 corregido por correlación)?
4. ¿Alguna trampa en la búsqueda de la ronda 18 (`run.py`, bloques de entrenamiento y prueba)?
5. ¿Qué prueba histórica adicional daría más información antes de tocar el bot?
