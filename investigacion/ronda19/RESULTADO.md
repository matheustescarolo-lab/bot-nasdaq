# Ronda 19: un bot que reconoce el contexto. RESULTADO (23-dic-2026)

Pre-registros: 9ed87c6 (Nasdaq) y 3cfc92d (otros mercados), ambos antes de correr su parte.

## Receta que sobrevive: «parecidos» (M1-D1)
Cada día busca las 250 sesiones pasadas más parecidas (7 datos conocidos antes de abrir). En esas sesiones, cada estrategia se apaga si perdió (t < 0), va normal (0 ≤ t < 1) o va a ×1.5 (t ≥ 1). Se compara a igual riesgo.

| Nasdaq, $/día contra el bot fijo | Total | 2013–18 | 2019–22 | 2023–26 | 2025–26 | Contexto equivocado |
|---|---|---|---|---|---|---|
| **M1-D1** | **+3.7 (t 1.0)** | +3.3 | +5.0 | +3.1 | +6.1 | supera al 96% |
| M2-D1 (4 regímenes) | +2.1 (t 0.7) | +10.1 | −8.3 | +0.9 | 0.0 | 74% |
| M3-D1 (racha de 60 días) | −10.3 (t −2.3) | −3.7 | −21.1 | −9.4 | −9.0 | 4% |
| Las tres que cambian de reglas (D2) | −3.6 a −5.2 | | | | | 5–51% |

- **Techo:** saber de antemano la mejor variante de cada año daría $33.4/día contra $17.7 (Sharpe 1.41 contra 0.65).
- **Vecinos** (exploratorio): 14 de 17 mejoran; falla con 100 y 150 parecidos y sin el rendimiento de 20 días. Solo con volatilidad no sirve.
- **Sobre el bot real con sus capas** (exploratorio, 2019–26): +$2.0/día (t 0.5), Sharpe 1.17 → 1.22; 2023–26 −1.5, 2025–26 +4.5. Sin sus 5 mejores días la mejora desaparece.

## Mercados que nunca vio
| | S&P | DAX | CAC | FTSE | Nikkei |
|---|---|---|---|---|---|
| z contra el contexto equivocado | +1.74 | +1.02 | −0.63 | +1.44 | +0.26 |

4 de 5 positivos y Stouffer 1.71 (mínimo 1.64). Con 500 desplazamientos, como decía el pre-registro, sale 1.637 o 1.64 redondeado: está en la raya. Corregido por la correlación entre mercados, 1.59.

## Veredicto: a papel, no al bot
- En el Nasdaq falla la t exigida (1.0 contra 2.4) y pasa todo lo demás: el pre-registro manda a papel. La prueba externa la confirma por muy poco.
- Del 18-nov al 18-dic restó: −$24.6/día contra −$7.6 del fijo.
- La mejora es pequeña: en vivo no se puede confirmar en meses. Lo que decide es más evidencia histórica, no unas semanas.
