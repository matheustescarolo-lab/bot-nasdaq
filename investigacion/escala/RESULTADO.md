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
