# ¿Los días de gigantes siguen en ×1.5 o pasan a ×1? PRE-REGISTRO (22-dic-2026, antes de tener los datos nuevos)

Pedido por Matheus el 23-dic (hora de Corea). No toca el bot. Fecha límite de la decisión: 19-ene-2027 (el primer reporte de enero fue de Netflix entre el 20 y el 23 en 2024–26).

## Lo que ya se vio (no cuenta como prueba nueva)
Con fricción de $14, la capa suma en $/día por MNQ base: 2019–26 +3.40 (t 2.3); 2019–22 +1.91 (t 1.3); 2023–26 +4.91 (t 1.9); 2025–26 +0.50 (t 0.1). La regla se diseñó con esos años. En la ablación del 12-dic quedó «dudosa» porque le faltaba un periodo: 2011–18.

## Dato nuevo
Fechas y horas de los reportes de 2011 a 2018, de la SEC (8-K con punto 2.02; 6-K para ASML). Nadie las ha cruzado con el bot. Formato: `reportes_sec.csv` con simbolo, forma, puntos, aceptado_utc. La descarga espera la autorización de Matheus.

## Reglas fijas
- Mismas reglas que el bot en vivo (`contexto.py` y `factor_evento`): cuenta el día si un gigante reportó la sesión anterior desde las 16:00 NY o ese día antes de las 9:30. Excepciones de Tesla y ASML iguales.
- **Lista principal:** la del bot (NVDA, MSFT, AAPL, AMZN, GOOGL, META, AVGO, TSLA, NFLX, COST, AMD, PLTR, ASML, ADBE), cada una desde que cotiza; Google y Broadcom con sus registros anteriores en la SEC.
- **Lista de época (secundaria):** AAPL, MSFT, GOOGL, AMZN, META, INTC, CSCO, QCOM y ORCL. La lista del bot tiene sesgo de futuro: Nvidia, Tesla o AMD no eran gigantes en 2011. La de época sale del conocimiento de Claude, no de una fuente oficial de pesos.
- Bot de referencia: reglas completas, volatilidad, filtro de caída y tope 2×, base 6 con redondeo. 2011–18: `reglas_2011.py` (NSX ×3), sin ORB en los días de decisión de la Fed. 2019–26: serie congelada.

## Medida principal
Diferencia diaria (bot con ×1.5 menos bot con ×1), $/día por MNQ base, con fricción de $14 en todos los periodos.

## Criterio (decide la lista principal)
| Resultado | Condición | Recomendación |
|---|---|---|
| **Aporta** | > 0 en 2011–18, 2019–22 y 2023–26, Stouffer de las tres t ≥ 1.5 y percentil del placebo en 2011–18 ≥ 80% | Sigue ×1.5 |
| **Resta** | 2011–18 con t ≤ −1 y percentil del placebo ≤ 10%, o Stouffer ≤ 0 | Proponer ×1 |
| **Neutra** | Todo lo demás | Sigue ×1.5 (regla del proyecto: solo se quita lo que resta) |

Si las dos listas dan signos opuestos en 2011–18, se dice y «aporta» baja a «neutra». 2025–26 no decide solo: son 79 días, y la ronda 16 mostró que elegir reglas con lo reciente no mejora.

**Por qué el placebo:** en 2011–18 el bot casi no gana tras la fricción, así que agrandar días al azar ya resta (−$0.31/día). El percentil compara la capa contra 2,000 calendarios al azar con el mismo número de días.

**Calibración del criterio (ensayo con calendarios al azar, sin datos reales):** si la capa fuera puro azar en 2011–18, diría «neutra» 70%, «aporta» 20% y «resta» 10%. Sin el placebo serían 39%, 32% y 29%. Si esos días ganaran $15 más por operación (en 2019–26 fueron $17–24 más, con más volatilidad), diría «aporta» el 86% de las veces.

## Secundarias (informan, no deciden)
1. Sin capas, ¿el bot gana más en días de gigantes que en los demás? 2011–18, diferencia y t.
2. ×1.25 en los mismos periodos.
3. Fricción $0 y $7 en 2011–18.
4. Placebo también en 2019–26.
5. Reto FTMO desde +$3,314.52, 6 meses, días de 2019–26 y de 2025–26: pasa y se quema con ×1.5, ×1.25 y ×1.

## Límites conocidos de antemano
- En 2011–18 el bot tiene ventaja débil: una capa que agranda días buenos puede no verse aunque sirva. Una «neutra» no prueba que la capa sirva.
- Si falta algún reporte en la SEC, se dice cuántos.
- Pasar a ×1 sería un cambio al bot: necesita Neon y otro «sí» de Matheus.
