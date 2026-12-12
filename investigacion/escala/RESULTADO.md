# Camino a $200k/año solo con prop firms — Scaling Plan de FTMO y tamaño en fondeada (12-dic-2026)

Simulador: `portafolio9.py` = `portafolio8.py` aprobado + Scaling Plan oficial de FTMO (≥4 meses, ≥10%, ≥2 cobros → +25% del capital, reparto 90%, tope $2M) + tamaño en fondeada configurable (`TAMF`). Bootstrap por bloques (2019–26), 2000 rutas (1500 a 8 años), mismas rutas en todas las variantes (semilla 42). Reto actual en −$698. Firmas: FTMO ×4 + T5 + CTI (plan vigente). "Realista" = penalización $14, "mitad de ventaja" = $19.5. Cifras netas antes de impuestos personales, en dólares.

| Variante (realista) | Año 5: mediana | Año 5: ≥$200k | Año 8: mediana | Año 8: ≥$200k | 5 años: total mediano | Pierde |
|---|---|---|---|---|---|---|
| Hoy: 6 MNQ en fondeada, sin escalado | $43.8k | 23% | $56.5k | 30% | $364k | 22% |
| 6 MNQ + escalado | $48.8k | 25% | — | — | $391k | 22% |
| 4 MNQ sin escalado | $75.0k | 26% | — | — | $403k | 19% |
| 4 MNQ + escalado | $85.8k | 31% | — | — | $469k | 19% |
| **3 MNQ + escalado** | **$111.6k** | **32%** | **$162.6k** | **46%** | **$475k** | **15%** |

Mitad de ventaja, 5 años: hoy $149k total → 3 MNQ + escalado $276k (pierde 32% → 24%).
Más firmas (Fintokei + FXIFY): ❌ (mitad de ventaja: total mediano $7k, pierde 39%).

Conclusiones:
1. El escalado solo suma poco (+$27k en 5 años) porque con 6 MNQ la cuenta fondeada casi nunca dura 4 meses: a fin de año la mediana del capital fondeado es $0.
2. La palanca real es sobrevivir: con 3–4 MNQ en la fondeada las cuentas duran, cobran todos los meses y luego escalan. Mejora en los dos escenarios y de forma constante de 6 → 5 → 4 → 3 (meseta).
3. Ni así la mediana llega a $200k/año en 8 años con solo prop + cuenta propia alimentada por cobros. En el año 8 llega a $163k, con 46% de probabilidad de ≥$200k ese año. Para pasar de $200k hace falta que la cuenta propia crezca (en el año 8 ya aporta $90k de los $163k).
4. Estado: PROPUESTA. Cambiar el tamaño en la fondeada es cambiar el bot, así que necesita el «sí» de Matheus, la auditoría de Neon y una validación con la historia secuencial (`ftmo_plan_intradia.py`). Las fases 1 y 2 quedan en 6 MNQ.

---
## Verificación (12-dic, `verificar_fondeada.py`, criterios pre-registrados en el encabezado del script)
Simulador secuencial (historia en orden), 1 cuenta, 3 años, margen y límites escalados con el capital. Diferencia media a 3 años contra hoy (6 MNQ sin escalado), con IC90 por bloques:

| Variante | Realista | Mitad de ventaja | Costos ×2 | 2011–18 | 1.ª · 2.ª mitad (realista) |
|---|---|---|---|---|---|
| **6 MNQ + escalado** | **+$15.0k [+11.4k, +20.4k]** | **+$8.5k [+7.3k, +11.0k]** | **+$3.1k [+2.5k, +3.8k]** | $0 (nunca fondea) | +$10.7k · +$19.3k |
| 5 MNQ + escalado | +$17.4k | −$1.6k | −$3.5k | ≈ 0 | +$22.3k · +$12.6k |
| 4 MNQ + escalado | +$13.5k | −$2.5k | −$3.3k | +$1.4k | +$23.3k · +$3.6k |
| 3 MNQ + escalado | +$14.2k [+9.3k, +22.5k] | −$1.4k [−7.3k, +5.9k] | −$3.4k [−10.1k, +3.9k] | +$1.1k | +$8.1k · +$20.3k |
| 2 MNQ + escalado | −$19.4k | −$26.6k | −$20.3k | +$0.6k | — |
| 3 MNQ sin escalado | −$20.6k | −$26.3k | −$18.0k | +$1.0k | — |

Veredicto:
- ✅ **Escalado con tamaño proporcional al capital (6 MNQ por cada $100k)**: pasa los criterios 1–4 (el 5 no aplica). Es lo que se certifica.
- ❌ **Bajar a 3 MNQ en la fondeada**: falla el criterio 3 (pierde con mitad de ventaja y con costos ×2) y el criterio 5 fuera del escenario realista. Además los dos simuladores no coinciden: en el bootstrap gana mucho y en la historia secuencial empata con 6 MNQ + escalado. Su ventaja real es que se quema ~5 veces menos (0.57 contra 3.0 quemas en 3 años), es decir, un ingreso más estable, pero no más dinero seguro. Se revisa con datos en vivo de la fondeada.
- Sin escalado, bajar el tamaño siempre resta.

## Año 1 ($50k en 2027), `portafolio9.py` 2 años, 6 MNQ + escalado
| Plan | ≥$50k en 2027 (realista / mitad) | Pierde dinero en 2027 | Mediana 2027+2028 | Bolsillo máx. mediano / peor |
|---|---|---|---|---|
| A. Plan actual (bolsillo $5k) | 20% / 14% | 37% | $73k | $3.1k / $5.2k |
| A10. Plan actual, bolsillo $10k | 21% | 36% | $86k | $3.1k / $10.1k |
| B. +3 FTMO desde el inicio, bolsillo $5k | 34% / 27% | 42% | $63k | $4.7k / $5.1k |
| C. +3 FTMO + T5 + CTI, bolsillo $5k | 34% / 28% | 48% | $11k | $4.6k / $5.1k |
| D. C con bolsillo $10k | 46% / 38% | 33% | $131k | $7.5k / $10.1k |
| **E. +3 FTMO desde el inicio, bolsillo $10k** | **41% / 33%** | **30%** | **$118k** | **$6.5k / $10.2k** |

- Lo que más pesa es la reserva para recomprar retos quemados. Sin ella, más cuentas al inicio solo agregan más apuestas iguales (las 4 cuentas corren el mismo bot).
- D necesita T5 (filtro de noticias) y CTI (módulo híbrido) listos desde el día 1, y no lo estarán antes de febrero. E solo necesita la infraestructura multicuenta.
