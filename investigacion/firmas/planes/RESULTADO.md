# Comparación de planes a 5 años: $5k, $10k y $20k (12-dic-2026)
Simulador: `portafolio9.py` (rama multifirma), 1,500 rutas, 5 años, ESCALA=1, sin futuros. Realista: $14/día; mitad: $19.5/día. Ganancias antes de impuestos (el modelo aparta 25% de cada cobro). Archivos: `v2_*.txt` aquí y `../k10/k10_*.txt`.

| Plan | Archivo | 2027 | Acum. 2 años | 5 años | Pierde | $100k acumulados |
|---|---|---|---|---|---|---|
| Inicial: 1 FTMO, $5k, sin otras firmas | v2_P0_inicial | $8.6k / $2.7k | $71k / $35k | $291k / $146k | 19% / 29% | 2.4 / 3.6 años |
| Plan E: 4 FTMO, $10k, sin otras firmas | v2_P1_planE | $35.3k / $19.9k | $109k / $66k | $388k / $214k | 18% / 28% | 1.9 / 2.8 |
| **Nuevo: 4 FTMO + firmas con cobros, $10k** | k10_B_reserva | $33.0k / $15.9k | $149k / $81k | $649k / $276k | 21% / 31% | 1.6 / 2.3 |
| $5k: 1 FTMO + firmas con cobros | k10_A_sin10k | $5.4k / $1.1k | $90k / $25k | $476k / $147k | 23% / 33% | 2.1 / 3.5 |
| $5k: 4 FTMO + firmas con cobros | v2_K5_3ftmo | $10.5k / −$1.2k | $78k / $0.2k | $244k / $0.3k | 39% / 50% | — |
| $20k: 4 FTMO + firmas con cobros | v2_K20_3ftmo | $38.4k / $21.4k | $176k / $111k | $790k / $479k | 8% / 15% | 1.4 / 1.9 |
| $20k: 4 FTMO + top 3 en enero | v2_K20_top3 | $68.4k / $39.6k | $232k / $148k | $860k / $496k | 12% / 21% | 1.2 / 1.6 |
(realista / mitad; medianas)

## Probabilidad de perder según el dinero disponible (12-dic-2026; `v2_K30000/40000/60000_3ftmo_*.txt`)
Mismo plan: 3 FTMO en enero + firmas con cobros. LIM = tope de dinero propio que se puede gastar.

| Disponible | Pierde (realista / mitad) | Gasto propio mediano | Gasto en el peor caso | 5 años (realista / mitad) |
|---|---|---|---|---|
| $20k | 8% / 15% | $11.3k / $16.3k | $20.7k | $790k / $479k |
| $30k | 3% / 8% | $11.3k / $16.3k | $30.7k | $821k / $534k |
| $40k | 1% / 4% | $11.3k / $16.3k | $40.5k | $826k / $555k |
| $60k | 0% / 2% | $11.3k / $16.3k | $60.3k | $827k / $564k |

Para llegar a ≤5% hacen falta ~$30k disponibles (realista) o ~$40k (mitad). Todo supone que el bot conserva al menos la mitad de su ventaja: con ventaja cero, más reserva = más pérdida, por eso hace falta una regla de paro.
