# Ronda 10 — El bot en otros mercados, con parámetros propios de cada mercado (pre-registro, 12-dic-2026)

Pregunta: ¿la idea del bot (ruptura del rango de apertura + zona de ruido de Zarattini) funciona en otros mercados si se ajustan los parámetros a cada uno?
Antes se probaron las MISMAS reglas del Nasdaq en S&P (+$11.7/día, t 2.1), Dow (−$4.0), oro COMEX, EURUSD/GBPUSD y bitcoin (todos ❌). Ahora se eligen los parámetros por mercado y se validan en años que no se usaron para elegirlos.

## Mercados (apertura de su sesión de contado, hora local de la bolsa)
DAX, CAC, Euro Stoxx 50 (9:00–17:30 CET) · FTSE 100 (8:00–16:30 Londres) · Nikkei 225 (9:00–15:00 Tokio) · Hang Seng (9:30–16:00 HK) · ASX 200 (10:00–16:00 Sídney) · S&P 500 y Dow (9:30–16:00 NY) · WTI y Brent (9:00–14:30 NY, apertura NYMEX) · plata (8:25–13:25 NY) · índice dólar (8:20–15:00 NY) · oro (8:20–13:30 NY) · bitcoin (9:30–16:00 NY) · Nasdaq como control (debe salir positivo).
La hora de cada archivo se verifica con el pico de volatilidad de la apertura en invierno y en verano antes de usarlo.

## Estrategias (versión genérica en % del precio, 1 unidad de nocional)
- **ORB(m, b):** rango de los primeros m minutos; entrada al romper el máximo o el mínimo (primera ruptura), stop en el otro lado del rango, break even cuando la ganancia llega a b × ancho del rango; salida al cierre de la sesión. Si una vela rompe los dos lados, cuenta como pérdida del rango completo.
- **Ruido(k):** bandas = max/min(apertura, cierre de ayer) × (1 ± k·σ(t)), con σ(t) = promedio de 14 días de |precio(t)/apertura − 1| a esa hora. Revisión cada 30 min desde la apertura + 30: compra si cierra arriba de la banda, vende si cierra abajo; sale si vuelve dentro de la banda o al cierre de la sesión.
- Malla: m ∈ {15, 30, 60} × b ∈ {0.5, 1, sin BE}; k ∈ {0.75, 1.0, 1.5}.
- Costo por operación (ida y vuelta, % del precio): índices 0.02%, petróleo y plata 0.04%, oro y dólar 0.02%, bitcoin 0.06%.

## Método
- Datos de 2011–2026 (HistData): parámetros elegidos en **2011–2018** por Sharpe; prueba en **2019–2026**.
- Datos solo de 2019–2026 (Dow, bitcoin): elegidos en 2019–2022, prueba en 2023–2026.

## Criterio para que un mercado/estrategia pase (todo en el periodo de prueba)
1. t ≥ 2 con los parámetros elegidos.
2. > 0 con costos ×2.
3. Meseta: la mediana de toda la malla de esa estrategia > 0 en el periodo de prueba.
4. Las dos mitades del periodo de prueba > 0.
Se reporta la correlación diaria con el bot del Nasdaq (no es filtro: iría en cuentas aparte, pero define cuánto diversifica).
Ojo con las pruebas múltiples: ~16 mercados × 2 estrategias → por azar se esperan ~0.7 falsos t ≥ 2. Un pase aislado se toma como candidato, no como certeza, y después pasa por el simulador de FTMO y por Neon.

## Enmiendas registradas durante la corrida (antes de ver cada mercado afectado)
- Control del Nasdaq: la primera versión genérica no reproducía al bot. Se portaron sus reglas exactas en % (lado más cercano si rompe los dos, sacudida 0.6%, escalera, stop 1%, VWAP) y se fijaron costos realistas por mercado. El port correlaciona 0.89 con el bot real (ORB y ruido). Solo se había corrido el control.
- Verificación de hora: el pico se busca ±1 h alrededor de la apertura (antes tomaba picos de otras sesiones, p. ej. el dato de las 8:30 en el oro).
- Hang Seng: solo la sesión de la mañana (9:30–12:00) por la pausa del almuerzo.

## Chequeos extra para cualquier ✅ (definidos al ver el primer ✅, DAX ORB, antes de correrlos)
1. Malla completa en prueba (los 9 pares m × b) y vecinos fuera de la malla (m 10/20/25, BE 0.15/0.35).
2. Resultado por año (2011–2026): ≥ 70% de los años positivos.
3. Sin la sacudida y sin el break even (que la ventaja no dependa de una regla).
4. Positivo en las dos eras por separado: 2011–18 y 2019–26.
5. Con costo de 0.016% (×2).
Si pasa, se mide en el simulador de FTMO junto al bot del Nasdaq en las mismas cuentas.
