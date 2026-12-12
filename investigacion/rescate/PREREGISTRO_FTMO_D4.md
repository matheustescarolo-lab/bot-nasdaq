# D4 dentro del simulador FTMO (12-dic-2026). PRE-REGISTRO (antes de correr)

**Simulador:** `ftmo_plan_intradia.py`, el mismo de suma_chica/P8: freno diario, quema, agotado, metas, relleno, pausas, cobros, 12 meses y arranques cada 2 días, 2019–26.

**D4 (versión estricta, sin fin de semana):**
- Señal con el cierre de las 15:50; entra a las 15:55 y sale a las 15:55 del día de salida.
- Trayectoria intradía real, marcada contra el precio de las 15:55 del día anterior; el hueco de la noche cae en la vela 9:30.
- Peor punto = mínimo de la vela. Costo $1.5 por lado. Swap 6%/360 por noche.
- Si el freno, la quema o la meta del día cierran todo, D4 también se cierra y esa operación termina.
- Días de pausa o de reto nuevo: D4 no entra.

**Variantes:** bot solo; bot + D4 con 1 MNQ (ventaja completa, mitad, cero); bot + D4 con 2 MNQ. Escenarios realista ($14) y mitad ($19.5) del bot.

**Pasa si,** con 1 MNQ y ventaja completa, en los dos escenarios:
1. La mediana neta a 12 meses sube.
2. «Pierde dinero» no empeora más de 1 punto.
3. La mediana sube en los arranques de las dos mitades.

Se reporta también qué pasa con D4 a mitad de ventaja y en cero, para separar la ventaja de la estructura del reto.
