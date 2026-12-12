# Ronda 12: resultados de 50 ideas (12-dic-2026). Pre-registro: PREREGISTRO.md (commit 58e2b5e)
Salidas: `salidas.txt` (las 50) y `meseta.txt` (revisión de las aprobadas).

## Resumen
- **48 de 50 fallan.** Ninguna idea intradía, de otros mercados ni de corte transversal pasa.
- Varias salen claramente negativas, por ejemplo I5, I20, S4 y S5. En las acciones, los costos se comen todo.
- **Pasan 2, las dos de «comprar la debilidad» diaria en el NQ:**

| Idea | NQ 2019–26 $/día por MNQ (t) | 1.ª / 2.ª mitad | Costos ×2 | Corr. bot | NQ 2011–18 (t) | S&P 2019–26 | Dow 2019–26 |
|---|---|---|---|---|---|---|---|
| **D1** IBS < 0.2 → compra al cierre, vende al siguiente cierre | **+13.03 (2.62)** | +6.49 / +19.56 | +12.48 | +0.01 | +4.78 (1.37) | +3.62 (1.26) | +3.44 (1.25) |
| **D4** 3 cierres bajistas → compra; sale en el 1.er cierre alcista (máx. 5 días) | **+7.38 (2.36)** | +3.12 / +11.63 | +7.23 | −0.02 | +3.09 (1.29) | +6.04 (2.35) | +1.21 (0.48) |

## Revisión de meseta (pre-registrada: parámetro ×0.67 y ×1.5 positivos)
- **D1:** IBS 0.134 → +7.54 (t 1.91); 0.3 → +15.68 (t 2.61). ✅ Meseta pareja, positiva también en S&P, Dow y 2011–18.
- **D4:** 2 días → +6.91 (t 1.39); 5 días → +1.60 (t 1.01). ✅ Por regla, pero débil: con 4 y 5 días la 1.ª mitad es negativa.

## Controles extra (informativos, no estaban en el criterio)
- **Ejecutable**, con señal y operaciones al cierre de la vela de 15:55: D1 +11.96 (t 2.33); D4 +13.37 (t 3.30).
- **Sin fin de semana** (FTMO Estándar no deja posiciones el fin de semana en la fondeada): D1 +8.62 (t 1.82); D4 +12.25 (t 3.19).
- **No es solo «estar largo»:** siempre largo 1 MNQ deja +$15.8 por día. D1 está invertido 18% de los días y gana +$71.5 por día invertido, 4.5 veces la deriva.
- Correlación D1–D4: 0.47. Correlación con el bot: ~0, así que diversifica.

## Riesgos y advertencias
- Las dos son largas y de reversión. 2019–26 y 2011–18 fueron mercados alcistas con correcciones; no hay datos de 2008. En un mercado bajista largo, comprar la debilidad puede perder fuerte.
- Se mantienen de noche: un hueco de 5% del NQ cuesta ~$2,600 por MNQ. En una prop firm, el tamaño debe ser chico frente al límite diario de 5%.
- El efecto IBS es conocido en la literatura de índices y ETF, y pudo haberse debilitado con el tiempo.
- Con 50 pruebas se esperan 1–2 aprobadas por azar. D1 pasa la meseta, los otros dos índices y 2011–18, así que es más difícil que sea suerte, pero no imposible.

## Estado
Candidatas a «estrategia 2». No entran al bot sin auditoría de Neon, prueba de portafolio FTMO (si suman con las reglas de la firma) y el «sí» de Matheus.

---
## Corrección tras AUDIT_001 (Neon: RECHAZADO → correcciones aplicadas y todo re-corrido)
- A3: I12 corregida (la recuperación debe ser en la vela siguiente al nuevo extremo). Sigue fallando: −$2.65/día.
- A4: swap por noche calendario (fin de semana ×3).
- A5: S6 y S7 con marca diaria a mercado. Siguen fallando.
- A6: 2011–18 también con costo ×3 como sensibilidad. D1 +$3.40, D4 +$2.60: siguen positivas.
- Las cifras de las aprobadas casi no cambian: **D1 +$12.61 (t 2.54)**, **D4 +$7.14 (t 2.29)**. Ejecutables a las 15:55: D1 +$11.51 (t 2.25), D4 +$13.13 (t 3.24).

**Conclusión honesta (con A1 y A2 de Neon aceptados):**
- Ninguna pasa Bonferroni para 50 pruebas (t ≥ 3.29).
- Evidencia combinada (2019–26 + 2011–18, Stouffer): D1 z ≈ 2.68; D4 z ≈ 2.48.
- **D1** no sirve en FTMO Estándar fondeada (sin fin de semana: t 1.81). Solo en cuentas que dejan mantener el fin de semana.
- **D4** tiene meseta débil y no se ve en el Dow. Su versión ejecutable, en cambio, es la más fuerte (t 3.24, y 3.19 sin fin de semana).
- **Estado: candidatas, no aprobadas.** No se opera dinero. El siguiente paso sería medirlas en sombra (papel) sin tocar el bot en vivo.

**Neon AUDIT_002: APROBADO** (copia en `neon/`). Confirma la conclusión: 48 descartadas; D1 y D4 son candidatas sin dinero, solo para sombra.
- Lo de D4 a las 15:55 lo considera un artefacto de los últimos 5 minutos (órdenes MOC; el spread del CFD se abre). La referencia es +$7.14 por día.
- B1 no aplica: `dias()` solo deja días completos de 78 velas.
