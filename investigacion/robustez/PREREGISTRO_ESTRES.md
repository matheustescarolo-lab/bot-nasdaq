# Paso 4: prueba de estrés. PRE-REGISTRO (12-dic-2026, antes de correr)

Pedido por la due diligence (puntos «orden de los días» y «fricción»), autorizado por Matheus. Simulador: `ftmo_plan_intradia.py` (reto FTMO 100K, 12 meses, 6/6/6 MNQ, días reales con su trayectoria de 5 min) y bot congelado (`investigacion/congelado/`).

## A. Orden de los días (bootstrap por bloques)
- Se arma un año ficticio de 252 días pegando bloques de días reales consecutivos de 2019–2026, elegidos al azar.
- Tamaños de bloque: 5, 10, 20 y 60 días. 2,000 años por tamaño, para realista (fricción 14) y mitad (19.5).
- Se reporta: promedio, mediana, % que pierde dinero, percentil 5 y % que llega a fondeada en ≤12 meses.
- **Criterio:** el plan es «robusto al orden» si con TODOS los bloques:
  - realista: mediana > 0 y pierde ≤ 35%;
  - mitad: mediana > 0.

## B. Fricción (cuánto costo aguanta)
- Fricción extra por contrato por día: 14 (realista), 19.5 (mitad), 25, 30, 37 (ventaja ≈ 0: la media del bot es \$36.2) y 45 (ventaja negativa).
- Orden real de los días, arranques cada 2 días (como el simulador oficial).
- Se reporta lo mismo que en A y la mediana por mitad del periodo.
- **Criterio:**
  - Se identifica la fricción donde la mediana pasa a ≤ 0 («punto de quiebre»).
  - Se mide la pérdida típica cuando NO hay ventaja (37 y 45). Debe quedar acotada al costo de los retos comprados, porque en FTMO no se puede perder más que eso.
- Lo que sale se reporta tal cual, sea bueno o malo.
