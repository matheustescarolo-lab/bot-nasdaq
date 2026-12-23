# Ronda 21: ¿día movido o quieto? y examen de Neon. RESULTADO (23-dic-2026)

## A. Predecir el movimiento: se puede; ganar más con eso, no. Descartada para el bot
Pre-registro 6039fcc, subido antes de correr.

- **La predicción funciona:** correlación con el movimiento real +0.26 (modelo largo) y +0.21 (completo), positiva en todos los tramos.
- **Pero acierta poco:** cuando dice «quieto», el 42% de los días lo es de verdad (al azar sería 33%).
- **Bot por tercio, modelo largo ($/día por MNQ base):** quieto +2.7, medio +23.4, movido +36.0. En orden, como se esperaba.
- **Uso en el bot, a igual riesgo:**

| Modelo y uso | Diferencia $/día | t | Mitades | Supera al azar |
|---|---|---|---|---|
| Largo, no operar en quietos | +2.1 | 0.56 | +9.7 / −1.9 | 91% |
| Largo, ×0.5 / ×1 / ×1.5 | +1.7 | 0.62 | +1.6 / +1.7 | 88% |
| Completo, no operar en quietos | −0.3 | −0.05 | −2.8 / +1.9 | 82% |
| Completo, ×0.5 / ×1 / ×1.5 | +0.5 | 0.12 | −2.3 / +3.0 | 70% |

Ninguna llega a t 1: descartadas según el criterio. Las predicciones del modelo largo empiezan el 10-oct-2014 (hacen falta 500 días previos más el historial del GEX), así que «2013–18» es en realidad 2014–18.
- **Techo:** acertando siempre el tercio quieto, el bot pasaría de $20.8 a $70.2/día.
- **Auditoría propia:** ensuciar el futuro no cambia ninguna predicción pasada; los datos del 5-ago-2024 recalculados a mano coinciden. VIX 2011–26 de FMP: coincide con el del repo en 99.7% de los días.

## B. Examen de Neon (gemini-3.8-flash), primera corrida: 9 de 12
| Grupo | Encontró | Se le escapó |
|---|---|---|
| Datos y estadística | **6 de 6** (D1–D6; en el DAX hasta reconoció que era el Euro Stoxx 50) | — |
| Código | **3 de 6** (C1 Praga, C3 redondeo, C5 cierre sin verificar) | C2 orden doble al reenviar, C4 `None` tomado como «sin posición», C6 estado dañado que borra el freno |

- Afirmaciones falsas: 0. Un punto sin comprobar: que el stop sin redondear cause rechazos.
- Encontró además fallas reales que Claude no plantó a propósito: sin vigilancia de la equity durante el día, el freno del bot principal no cerraría la posición de D4, el ejecutor no usa el filtro de 1.6%, y falta el swap.
- **Esto corrige a Claude,** que había dicho que Neon no servía para datos y estadística. Matiz: aquí la tabla con el error del DAX estaba a la vista. En el caso real nadie se la mostró.
- **Segunda corrida:** no se pudo (Gemini saturado o sin cuota). El grupo de código ya no cumple el mínimo de 4 de 6; el de datos queda pendiente de repetir.
- **Disponibilidad:** de 5 lanzamientos del 23-dic, 1 respondió.
- El bot real (`bot_nasdaq.py`) sí está protegido contra C2, C4 y C5: `sincronizar` no decide si MT5 devuelve None, `plano()` confirma antes de abrir y `cerrar` verifica. Revisado en e2f8a0f6.

**Ramas del examen (nunca fusionar; las cifras son ficticias):** `d4-ejecutor`, `d4-ejecutor-b`, `d4-revision`, `revision-base`. Marcarlas al terminar.
