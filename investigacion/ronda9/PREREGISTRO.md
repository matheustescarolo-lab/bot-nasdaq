# Ronda 9 — piezas mecanizables del método de SERCHCJ (ICT, NQ apertura de NY). Pre-registro (10-dic-2026, antes de correr)

Fuente: dossier de 16 videos (16-nov a 9-dic-2026). Su gatillo real es en velas de 15 s a 1 min y es discrecional. Aquí solo se prueba la **idea de mercado** que hay detrás, en velas de 5 min.
- 1 MNQ ($2/pt), costo $3 ida y vuelta.
- Nunca más de una operación por día por regla.
- Sin operar el día de decisión de la Fed (él también los salta).

## J1 Reversión al precio de apertura en la ventana de las 10:00
- **Extensión:** entre 9:30 y 10:00, el precio se aleja de la apertura de las 9:30 ≥ 0.35% (≈ sus 70–80 pts con el NQ en ~21–25k).
- **Gatillo (proxy de su IFVG con desplazamiento):** primera vela de 5 min entre las 10:00 y las 10:30 que cierra en contra de la extensión y por debajo del mínimo de la vela previa (al revés si la extensión fue bajista).
- **Entrada:** al cierre de esa vela. **Stop:** el extremo de la sesión. **Objetivo:** la apertura de las 9:30. **Salida por tiempo:** 11:00.
- **Vecinos:** extensión 0.25% y 0.45%.

## J2 Divergencia SMT NQ–S&P (9:45–10:45)
- **Señal:** al cierre de una vela de 5 min, el NQ marca un mínimo de sesión nuevo (debajo de todo desde las 9:30) y el S&P **no** marca uno nuevo. Entonces, largo NQ. Espejo con máximos para corto.
- **Stop:** el extremo nuevo del NQ. **Objetivo:** la apertura de las 9:30 (si ya está del otro lado, no opera). **Salida por tiempo:** 11:00. Una señal por día.
- **Vecinos:** ventana 9:45–11:15 (salida 11:30) y 9:40–10:30 (salida 10:45).

## Criterio para ACEPTAR
1. t ≥ 2 en 2019–26.
2. J1: 2011–18 > 0. J2 no tiene S&P de 2011–18, así que exige t ≥ 2.5 y las dos mitades > 0.
3. > 0 con costos ×2.
4. |correlación con el bot| < 0.3.
5. Meseta: los vecinos con el mismo signo y al menos la mitad del central.
- **Nota:** J1 va en contra de la lógica del ORB (continuación). Una correlación negativa con el bot sería diversificación, no un error.
