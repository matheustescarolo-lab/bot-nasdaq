# Ronda 21: ¿hoy será un día movido o quieto? PRE-REGISTRO (23-dic-2026, antes de correr)

Idea de Matheus, ajustada: el bot gana en los días movidos y pierde en los quietos (ronda 20). ¿Se puede saber a las 10:00, antes de su primera entrada, cuál toca? No toca el bot.

**Honestidad previa:** VIX9D, curva del VIX, GEX, DIX, amplitud, «rango ancho», CPI y NFP ya fallaron como filtros sueltos. Lo nuevo es juntarlos en un modelo y predecir el tamaño del movimiento, no la dirección.

## Qué se predice
`y = |precio 15:55 − precio 10:00| / rango medio de 14 días` (se modela su raíz). Al dividir por el rango reciente, acertar significa saber algo que la volatilidad de ayer no dice: el bot ya ajusta su tamaño por volatilidad.

## Datos, todos conocidos a las 10:00
- **Modelo largo (2011 →; predice desde 2013):** rango de 14 días, rango de 5 contra 14, VIX de ayer contra ese rango, cambio del VIX ayer, tamaño del hueco, rango de ayer, rango de 9:30–10:00, GEX (posición en su historia), día de Fed y día siguiente.
- **Modelo completo (2019 →; predice desde 2021):** lo anterior más VIX9D/VIX, VIX/VIX3M, volumen de 9:30–10:00 contra 14 días, CPI, NFP, reporte de un gigante la noche anterior, % de las 34 acciones con hueco hacia el mismo lado, amplitud de ayer y dispersión de los huecos.

Regresión ridge (λ = 10 con datos normalizados), reentrenada cada mes solo con el pasado (mínimo 500 días). Sin buscar parámetros.

## Usos (4 pruebas: 2 modelos × 2 usos)
Se compara la predicción de hoy con las de los últimos 250 días.
- **U1:** tercio más quieto → no opera; el resto normal.
- **U2:** tercio quieto ×0.5, medio ×1, movido ×1.5.

A igual riesgo que el bot fijo (escala con el año anterior). Bot y costos como en las rondas 19 y 20.

## Criterio
Pasa a papel si: diferencia con t ≥ 2.5 (4 intentos); positiva en cada mitad de su periodo; supera al 95% de las predicciones desplazadas en el tiempo; y los tercios salen en orden (quieto < medio < movido). Con t entre 1 y 2.5 y todo lo demás cumplido: observación. Menos: descartada.
Se informa también cuánto acierta la predicción y cuánto valdría acertar siempre.
