# Ronda 11: pistas nuevas de internet (12-dic-2026). PRE-REGISTRO (escrito antes de correr)

Fuentes:
- Chuk (SSRN 7609644, oct-2026): banda de ruido en el NQ, 2020–jul 2026. Dice que hay impulso y reversión según el signo del día anterior y de la noche.
- Alqaydi (SSRN 7546200, sep-2026): «área de valor». Rechazo del borde del área de valor del día anterior, con objetivo en el POC.
- Moreira y Muir (2017) y Harvey y otros (2018): tamaño inverso a la volatilidad.

Descartadas sin correr:
- Marx (SSRN 7740185): falla en 2015–19.
- Subastas del Tesoro: no hay fechas en el repo.
- LDC: la definición no es accesible.

Datos: NQ 5 min RTH Dukascopy 2019–26 (×1) y NSX 2011–18 (×3). 1 MNQ = $2/punto; costo $3 por operación completa. Días FOMC sin operación en H2 (como el bot). El volumen de Dukascopy no sirve para perfiles, así que H2 usa el perfil por tiempo (TPO, Market Profile clásico): cuántas velas de 5 min tocan cada nivel de precio.

Criterio general (igual que rondas 4–10): t ≥ 2 en 2019–26; > 0 en 2011–18; > 0 con costos ×2; |corr| con el bot < 0.3 (solo estrategias aparte); los vecinos también funcionan.

## H1. Tamaño por volatilidad para el bot (capa de tamaño, no estrategia nueva)
- σ_t = desviación estándar de los retornos diarios del NQ (cierre a cierre), con 20 días hasta t−1.
- σ̄_t = mediana de σ en los 250 días previos (sin ver el futuro).
- m_t = clip(σ̄_t / σ_t, 0.5, 1.5). P&L nuevo = m_t × P&L del bot (ORB + ruido, 1 MNQ).
- Métrica: Sharpe diario anualizado. Se compara con el bot igual y se reporta la exposición media.
- **Pasa si:** la mejora de Sharpe es > 0 en las dos mitades de 2019–26 y en 2011–18, y el IC 90% (bootstrap por bloques de 20 días) de la mejora en 2019–26 es > 0. Además, la peor caída de 20 días no empeora.
- Central 20 días; vecinos 10 y 40.

## H2. Área de valor del día anterior (TPO)
- Perfil del día anterior (RTH): niveles de 0.05% del precio; cada vela de 5 min suma 1 a cada nivel que toca. POC = nivel con más conteo. Área de valor = 70% del conteo alrededor del POC.
- **H2a, rechazo:** entre 10:00 y 15:00, si el máximo del día ya pasó el VAH y una vela cierra de vuelta dentro (bajo el VAH), venta. Objetivo POC; stop máximo del día + 0.05%; salida 15:55. Espejo en VAL. 1 operación al día.
- **H2b, regla del 80%:** abre fuera del área de valor y dos medias horas seguidas (6 velas) cierran dentro. Entra hacia el borde opuesto; stop en el extremo del día; salida 15:55.
- Central 70%; vecinos 60% y 80%.

## H3. Signo de ayer × signo de la noche (Chuk)
- Celdas: signo del retorno RTH de ayer (cierre vs apertura) × signo del hueco (cierre de ayer → apertura de hoy). 4 celdas.
- La peor celda para ORB y para ruido (por separado) se elige SOLO en la 1.ª mitad de 2019–26.
- Regla: no operar esa componente en esa celda.
- **Pasa si:** mejora la 2.ª mitad de 2019–26 Y 2011–18, y la t de la mejora sumando ambas es ≥ 2.
