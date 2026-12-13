# Pasos 3 y 4 de la due diligence: resultados (12-dic-2026)

Pre-registros: `PREREGISTRO_ABLACION.md` y `PREREGISTRO_ESTRES.md`, subidos antes de correr. Bot: versión congelada (`investigacion/congelado/`). Salidas completas: `*_salida.txt`. **Ningún cambio al bot en vivo sale de aquí.**

## Paso 3: ablación (quitar una pieza a la vez)

Efecto de TENER la pieza, en $/día por MNQ base (t entre paréntesis). Bot completo:
- 2019–22: +$25.96
- 2023–26: +$46.39
- 2011–18: +$2.97 (sin gigantes, que no tiene datos)

| Pieza | 2019–22 | 2023–26 | 2011–18 | Stouffer | Veredicto |
|---|---|---|---|---|---|
| Break even ORB +$150 | +0.49 (0.3) | +7.89 (2.2) | +0.08 (0.1) | +1.52 | Aporta (justo en el límite) |
| Sacudida ORB 0.6% | +0.46 (0.6) | +0.21 (0.2) | +0.01 (0.1) | +0.50 | Dudosa |
| Sin ORB en día de Fed | +0.10 (0.1) | +2.62 (2.8) | sin datos¹ | +2.02 | Dudosa (falta un periodo) |
| Gigantes ×1.5 | +2.55 (1.7) | +5.72 (2.2) | sin datos² | +2.80 | Dudosa (falta un periodo) |
| Filtro de caída | +1.78 (0.5) | +3.38 (1.3) | +0.84 (0.7) | +1.45 | Dudosa |
| Escalera del ruido | −0.22 (−0.4) | −0.23 (−0.1) | −0.49 (−1.5) | −1.20 | No aporta |
| Tamaño por volatilidad | −3.99 (−1.3) | +1.63 (0.5) | −4.32 (−2.4) | −1.86 | No aporta (en $) |
| Tope 2× | −0.10 (−0.6) | −1.36 (−2.0) | sin datos³ | −1.79 | No aporta (en $) |

¹ El calendario de la Fed del estudio empieza en 2019: en 2011–18 la pieza no cambia ningún día.
² Los reportes de gigantes empiezan en 2019.
³ En 2011–18 los pesos nunca pasan de 1.5×, así que el tope nunca se activa.

**Nota de transparencia:** en la primera corrida, esos periodos sin días distintos salieron como «diferencia 0» y el script los contó como «≤ 0». Se corrigió según el pre-registro («donde la pieza existe»). Cambió el veredicto de «Sin ORB en día de Fed», de «no aporta» a «dudosa».

**Informativo** (no se abla; es una protección): el bot en vivo tiene un stop de emergencia de 1% en la zona de ruido que la simulación base NO incluye. Tenerlo suma un poco:
- 2019–22: +$0.08 (t 0.4)
- 2023–26: +$0.56 (t 1.3)
- 2011–18: +$0.12 (t 1.8)

Las simulaciones son, por lo tanto, ligeramente conservadoras en ese punto.

### Las 3 «no aporta» en el simulador FTMO (12 meses, 6/6/6, arranques cada 2 días)

| Caso | Escenario | Mediana | Pierde | p5 | Mediana 1.ª · 2.ª mitad |
|---|---|---|---|---|---|
| Bot congelado | realista | $16,510 | 23% | −$2,360 | $17,014 · $13,816 |
| Bot congelado | mitad | $12,595 | 27% | −$4,130 | $17,263 · $10,298 |
| Sin escalera | realista | $16,629 | 26% | −$2,360 | $17,753 · $14,029 |
| Sin escalera | mitad | $11,362 | 28% | −$3,982 | $11,909 · $11,207 |
| Sin tamaño por volatilidad | realista | $12,343 | 20% | −$2,360 | $10,170 · $13,766 |
| Sin tamaño por volatilidad | mitad | $7,481 | 29% | −$2,950 | $6,736 · $11,156 |
| Sin tope 2× | realista | $17,472 | 23% | −$2,360 | $17,530 · $13,895 |
| Sin tope 2× | mitad | $15,271 | 28% | −$4,720 | $18,469 · $10,569 |

**Lectura:**
1. **Tamaño por volatilidad:** no suma dinero por día, pero en el reto FTMO quitarlo empeora mucho la mediana (−$4k realista, −$5k mitad). Su trabajo es controlar el riesgo, no ganar más. **Se queda.**
2. **Escalera del ruido:** neutral. En $/día resta poco (nunca con t > 1.5) y en FTMO es mixto. **Candidata a simplificar en enero.** Quitar piezas que no aportan reduce el riesgo de sobreajuste, aunque el beneficio es pequeño.
3. **Tope 2×:** quitarlo sube un poco la mediana, pero empeora la cola (p5 mitad −$4,130 → −$4,720). Es una pieza de seguridad. **Se queda.**
4. **Las 5 «dudosas»** tienen signo positivo en todos los periodos, pero son débiles. Ninguna es la fuente principal de la ventaja. El bot sin ninguna capa (1 MNQ por estrategia) también gana: +$28.6/día en 2019–26 (t 3.8). En 2011–18 gana poco: +$5.1/día (t 1.0). Se mantienen y se vigilan.

**Conclusión del paso 3:** la ventaja no depende de ninguna pieza en particular. Ninguna pieza resultó dañina con fuerza. La única simplificación razonable (escalera) se propondría en enero con Neon y el «sí» de Matheus.

## Paso 4: prueba de estrés

### A. Orden de los días (bootstrap por bloques, 2,000 años ficticios por fila)

| Escenario | Bloque | Mediana | Pierde | p5 | Fondeada ≤12m |
|---|---|---|---|---|---|
| realista | 5 días | $11,147 | 22% | −$3,540 | 97% |
| realista | 10 | $10,270 | 24% | −$3,540 | 96% |
| realista | 20 | $9,842 | 24% | −$3,540 | 96% |
| realista | 60 | $8,801 | 26% | −$3,540 | 94% |
| mitad | 5 | $7,342 | 30% | −$4,130 | 95% |
| mitad | 10 | $7,171 | 31% | −$4,130 | 96% |
| mitad | 20 | $5,753 | 32% | −$4,130 | 94% |
| mitad | 60 | $5,391 | 34% | −$4,130 | 93% |

- **Criterio pre-registrado: CUMPLE.** Realista: mediana > 0 y pierde ≤ 35% con todos los bloques. Mitad: mediana > 0.
- **Pero hay una corrección importante:** con el orden real de los días, la mediana a 12 meses era $16.5k (realista) y $12.6k (mitad). Al mezclar el orden baja a **$8.8–11.1k (realista)** y **$5.4–7.3k (mitad)**. La probabilidad de perder sube 1–7 puntos.
- El orden histórico fue algo favorable. **Las cifras de 12 meses del documento deben leerse como el lado optimista.** Las del bootstrap son la estimación prudente.
- El p5 es igual en todos los bloques porque equivale al costo de 6 o 7 retos comprados: en FTMO no se puede perder más que eso.

### B. Fricción (orden real)

Equivalencia de fricción a ventaja ($/día por MNQ base, con 91.3% de días operados):

| Fricción | Ventaja | Mediana | Pierde | p5 | Fondeada ≤12m |
|---|---|---|---|---|---|
| 14 (realista) | +$23.4 | $16,510 | 23% | −$2,360 | 83% |
| 19.5 (mitad) | +$18.4 | $12,595 | 27% | −$4,130 | 82% |
| 25 | +$13.4 | $8,515 | 30% | −$4,130 | 81% |
| 30 | +$8.8 | $5,440 | 35% | −$4,720 | 79% |
| 37 | +$2.4 | $5,892 | 33% | −$4,720 | 79% |
| 39.6 (cero exacto)⁴ | $0 | $4,165 | 39% | −$4,720 | 81% |
| 45 | −$4.9 | $1,019 | 49% | −$5,310 | 77% |

⁴ Añadido después del pre-registro: el pre-registro dijo que 37 era «ventaja ≈ 0», pero el cálculo exacto da +$2.4. La ventaja cero exacta está en 39.6.

**Hallazgo clave, y es una ADVERTENCIA, no una buena noticia:** aun con ventaja cero o negativa, el simulador FTMO da mediana positiva. La razón es el formato del reto:
- la pérdida está topada al costo del reto;
- la ganancia de la cuenta fondeada se cobra cada 21 días;
- con días muy sesgados (sesgo +2.5), un bot sin ventaja a veces pasa por suerte y cobra.

Por eso:
1. **Los resultados del simulador FTMO NO prueban que el bot tenga ventaja.** La prueba de ventaja es la serie diaria (t, mitades, 2011–18, costos ×2), no el reto.
2. **Este efecto solo existe en FTMO.** Con capital propio (cuenta de IBKR o del papá), un bot sin ventaja pierde dinero de forma lineal. Por eso el presupuesto máximo de pérdida (paso 5) y el monitoreo (paso 6) son indispensables antes de poner capital propio.
3. **El «punto de quiebre» pre-registrado no se alcanza en la rejilla:** la mediana sigue > 0 hasta 45. Lo relevante es que «pierde» sube de 23% a 49%.
4. **Pérdida máxima cuando no hay ventaja:** acotada al costo de los retos (p5 −$4.7k a −$5.3k en 12 meses).

## Qué cambia en el documento
- Las cifras a 12 meses se presentan como rango: orden real (optimista) y bootstrap por bloques (prudente).
- Se añade la advertencia de que el formato FTMO favorece incluso a un bot sin ventaja: la evidencia de ventaja es la serie diaria.
- Capital propio solo con presupuesto de pérdida definido y monitoreo activo.

## Decisión de Matheus (13-dic-2026)
«Si algo no cambia nada, no hace daño dejarlo; solo elimina cosas que resten.» Con esa regla **no se quita ninguna pieza**:
- La escalera del ruido es neutral: no resta de forma comprobable (t entre −0.1 y −1.5; en FTMO, señales mixtas).
- Volatilidad y tope 2× restan un poco de dinero por día, pero protegen en el reto, así que en neto no restan.
- El bot queda igual a la versión congelada.
