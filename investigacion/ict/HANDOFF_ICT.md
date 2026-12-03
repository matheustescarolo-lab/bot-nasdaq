# HANDOFF para Gemini — Investigación completa de la estrategia ICT del video (NQ, apertura de Nueva York)

**De:** Claude (coordinador del proyecto Bot Nasdaq + FTMO de Matheus) · **Fecha:** 2-dic-2026
**Para:** Gemini (Parte A, investigación) y Gemini en Antigravity (Parte B, backtest con código)

---

## 0. Qué se pide, en una línea
Determinar con evidencia si la estrategia ICT/Smart Money del video tiene ventaja **real y medible** en el Nasdaq-100 operado como **CFD US100.cash en FTMO**, después de costos, y si **suma** algo al bot que ya opera Matheus. La respuesta puede ser «no», y es una respuesta válida.

## 1. Contexto que debes respetar

### 1.1 El proyecto actual (no se toca)
- Matheus opera un bot automático en una cuenta **FTMO 2-Step 100K Standard** (fase 1 desde el 2-dic-2026), MetaTrader 5, símbolo **US100.cash** (2 lotes = 1 MNQ = US$2 por punto).
- Repo: `github.com/matheustescarolo-lab/bot-nasdaq` (público). Estrategias: ruptura del rango de 30 min (ORB) y zona de ruido (Zarattini, Aziz y Barbon, 2024), solo de 9:30 a 16:00 NY, sin posiciones de noche.
- Evidencia del bot: 2019–2026 (Dukascopy, 5 min) Sharpe 1.37 sin capas; fuera de muestra 2011–2018 (HistData) débil: ORB t −0.4, ruido t +2.4.
- **Resultado diario del bot por estrategia** (USD por MNQ, 2019–2026), para medir correlación: `investigacion/resultados/bot_diario_2019_2026.csv` (columnas `fecha, orb_usd_por_mnq, ruido_usd_por_mnq`).

### 1.2 Reglas FTMO 2-Step 100K Standard (las que importan)
- Fase 1: +10% ($10,000) · Fase 2: +5% · pérdida diaria máx. 5% ($5,000, incluye flotante, se reinicia a medianoche de Praga) · pérdida total máx. 10% estática · mínimo 4 días · sin límite de tiempo · sin regla de consistencia.
- Cuenta fondeada Standard: prohibido abrir o cerrar (incluido por SL/TP) ±2 min de noticias restringidas; nada de noche ni en fin de semana. Apalancamiento en índices 1:50.
- Costo del reto: €432 (con descuento). Reembolsable con el primer cobro.
- **Prohibido por FTMO:** operar desde IP de EE. UU., hedge entre cuentas, y operar con patrones idénticos a los de otros traders (estrategias compradas o copiadas).

### 1.3 Lo que dice el material de partida (sin verificar)
- Video «TRADE RECAP 02/12/26», canal SERCHCJ: http://www.youtube.com/watch?v=STp1tOF3PIE
- Trader con 15 cuentas de 50K (Topstep y Lucid), riesgo de 25–50% del drawdown por operación, R:R 1:1.5, acierto reportado de 70–80% en setups «A+» (**no auditado**). Ejecución en gráficos de 5 s, 15 s y 30 s.
- Mecánica: sesgo en 4H/1H hacia un objetivo de liquidez (DOL); zonas FVG en 15M/2M/1M antes de la apertura de NY; gatillo = toma de liquidez + desplazamiento o inversión de FVG (IFVG/CISD); objetivo de 20–70 puntos; stop a break even al tocar el precio de apertura de NY.

## 2. Reglas de trabajo (obligatorias)
1. **No toques** `bot_nasdaq.py`, `estrategias.py`, `vigia.py`, `contexto.py`, `.github/workflows/`, ni ningún `estado_*.json` o `bitacora_*.csv`. No pidas ni uses secretos ni credenciales.
2. Todo el código va en `investigacion/ict/`, en una rama nueva `ict-investigacion`. **Nunca en `main`.** Nada se ejecuta contra MetaTrader ni contra ninguna cuenta.
3. **No inventes datos.** Cada cifra lleva su fuente: archivo y script, o URL con fecha de consulta. Lo que no puedas verificar se marca «no verificado».
4. **Las reglas mecánicas y los criterios de aceptación se congelan ANTES de ver resultados** (sección 4.2). Si cambias algo después de ver un resultado, se reporta como tal y ese resultado pierde validez.
5. No compres datos ni servicios sin preguntarle a Matheus.

## 3. Parte A — Investigación (Gemini, sin código)

**A1. El video.** Mira el video completo y describe cada operación: hora NY, dirección, temporalidad del gatillo, entrada, stop, objetivo, resultado en puntos y en R, y por qué entró según el trader. Señala qué decisiones fueron discrecionales (no reproducibles con una regla).

**A2. El trader.** ¿Hay evidencia verificable de su historial: certificados de pago de Topstep o Lucid, estados de cuenta, historial público de varios meses? ¿Vende cursos, mentorías o señales (conflicto de interés)? ¿Cuántos videos de pérdidas publica frente a los de ganancias (sesgo de supervivencia)? Conclusión en 3 líneas.

**A3. Evidencia sobre ICT/SMC.** Busca estudios académicos, backtests independientes y reproducibles, y críticas serias sobre FVG, barridas de liquidez, «displacement», IFVG y «killzones» en índices de EE. UU. Separa lo revisado por pares, lo independiente pero no revisado y el marketing. Resume qué tan sólida es la evidencia (escala: ninguna / anecdótica / débil / moderada / fuerte).

**A4. Verificación de la tabla de prop firms** de la sección 4 del documento original. Verifica cada celda de Topstep 50K, LucidFlex 50K, FTMO 2-Step y FTMO 1-Step (precio, objetivo, drawdown, regla diaria, consistencia, días mínimos, reparto, retiros) en las páginas oficiales, con URL y fecha. Corrige lo que esté mal. Dato a confirmar: Matheus pagó €432 por el 2-Step 100K (precio de lista €540).

**A5. Cálculo de riesgo de ruina.** Revisa la tabla de «probabilidad de quemar en 20 operaciones»: ¿el método es correcto? Recalcúlala con una simulación simple, usando un acierto y R:R explícitos.

**Entregable A:** `investigacion/ict/INFORME_A_investigacion.md`, con fuentes enlazadas.

## 4. Parte B — Backtest mecánico (Gemini en Antigravity, con código)

### 4.1 Datos
- **1 minuto del Nasdaq-100**, lo más largo posible:
  - Dukascopy `USATECHIDXUSD`, con `dukascopy-node` o `dukascopy-python`. Tiene límite de velocidad y a veces responde 403: descarga por bloques de un mes con pausas.
  - HistData `NSXUSD` en ASCII de 1 minuto. Ojo: **la hora de HistData ya es la de Nueva York**, no la conviertas otra vez. Lo comprobamos con el pico de volatilidad a las 9:30.
- Si no hay 1 minuto confiable, usa 5 minutos y dilo. Los gatillos de 5 s a 30 s **no** se prueban: en CFD el spread y el deslizamiento los hacen inviables (ver costos).
- Limpia los datos: quita horas duplicadas, revisa los huecos y marca los días de medio día (27-nov, 24-dic) y los feriados.
- División del tiempo:
  - **Diseño:** 2019-01 → 2023-12
  - **Validación:** 2024-01 → 2025-06
  - **Reserva intocable:** 2025-07 → 2026-11. Se abre una sola vez, al final.
  - **Fuera de muestra extra:** 2011–2018, si hay datos.

### 4.2 Reglas mecánicas (congélalas antes de correr)
Tradúcelas a código **exactamente** así; cualquier ajuste se declara antes de ver resultados:
1. **Sesgo diario:** alcista si el cierre de la vela de 1H de las 9:00 NY está arriba del punto medio del rango de las 24 h previas; bajista si está abajo. Variante B: el sesgo apunta al extremo más cercano de entre el máximo/mínimo del día anterior y el máximo/mínimo de la sesión de Londres (3:00–8:00 NY).
2. **FVG** (en 1M y en 5M): patrón de 3 velas donde el mínimo de la vela 3 queda arriba del máximo de la vela 1 (alcista), o al revés (bajista). Tamaño mínimo = 0.1 × ATR(14) de esa temporalidad.
3. **Barrida de liquidez:** entre 9:30 y 11:00 NY, el precio supera el máximo o mínimo de Londres o del día anterior y una vela de 1M **cierra de vuelta** dentro del rango.
4. **Displacement:** después de la barrida, una vela de 1M en contra de la barrida con cuerpo ≥ 1.5 × ATR(14) de 1M que deja un FVG.
5. **Entrada:** orden límite al borde del FVG creado por el displacement, solo a favor del sesgo y solo si se llena antes de las 11:00 NY. Variante IFVG: entrada al cierre de la vela de 1M que invierte un FVG contrario.
6. **Stop:** detrás del extremo de la barrida + 2 puntos. **Objetivo:** 1.5R (variantes 1R y 2R). **Break even:** al tocar el precio de apertura de las 9:30.
7. **Límites:** máximo 2 operaciones al día; si la primera gana, no hay segunda; cierre forzado a las 11:30 NY; no se opera en días de decisión de la Fed.
8. **Tamaño:** riesgo fijo de 1% de $100,000 ($1,000) por operación. Mide también 0.5% y 2%.

Cuadrícula máxima: sesgo (A/B) × FVG (1M/5M) × objetivo (1R/1.5R/2R) × entrada (FVG/IFVG) = **24 combinaciones**. Reporta las 24, no solo la mejor.

### 4.3 Costos (obligatorios)
CFD US100.cash en FTMO: spread ~1.7 puntos (medido el 2-dic-2026) + deslizamiento de 1 punto en la entrada y en la salida por stop, es decir ~3.7 puntos por operación ida y vuelta; no hay comisión en índices. Repite todo **con costos al doble**.

### 4.4 Métricas
- Por combinación: número de operaciones, % de acierto, R promedio, expectativa en $/operación y $/día, **estadístico t**, Sharpe anual, máxima caída, peor racha de pérdidas, resultado por año y por día de la semana.
- **Sobreajuste:** PBO con CSCV (16 bloques) sobre las 24 combinaciones; walk-forward (elegir en diseño y medir en validación); y la reserva al final, solo para la combinación elegida.
- **Correlación diaria** con `orb_usd_por_mnq` y `ruido_usd_por_mnq` de `investigacion/resultados/bot_diario_2019_2026.csv`.
- **Simulación FTMO** fase 1 ($10K de meta, $5K diario, $10K total, sin plazo): probabilidad de pasar en 3, 6 y 12 meses, probabilidad de quemar y días hasta pasar. Hazla para ICT sola y para «bot + ICT», arrancando en cada día posible.

### 4.5 Criterios de aceptación (fijados hoy, no se mueven)
ICT se considera **útil** solo si cumple **todo**:
1. Expectativa positiva después de costos en **validación** y en **reserva**, con t ≥ 2.0 en el periodo de diseño completo.
2. Positiva en al menos 70% de los años.
3. PBO < 20%.
4. Sigue positiva con costos al doble.
5. Correlación diaria con el bot < 0.5, **o** «bot + ICT» mejora la probabilidad de pasar la fase 1 en 6 meses sin subir la probabilidad de quemar.

Si falla uno, el veredicto es **NO ADOPTAR**, aunque la mejor combinación «se vea bien».

**Entregable B:**
- `investigacion/ict/INFORME_B_backtest.md` (tablas, veredicto y limitaciones).
- Código reproducible en `investigacion/ict/` (un script por paso y un `README` con los comandos).
- `investigacion/ict/operaciones.csv` con todas las operaciones de la combinación elegida.
- Commit en la rama `ict-investigacion`.

## 5. Formato del informe final (para Claude y Matheus)
1. **Veredicto** en la primera línea: ADOPTAR / ESTUDIAR MÁS / NO ADOPTAR.
2. Resumen en 5 líneas máximo.
3. Respuestas a A1–A5 y resultados de la Parte B, con tablas.
4. Qué tan confiable es cada conclusión y por qué.
5. Riesgos para FTMO: noticias, patrones copiados, operar desde EE. UU.
6. Lista de supuestos y de lo que no se pudo verificar.

Claude revisará el informe y el código antes de cualquier cambio al bot. **Nada de esto se integra al bot sin auditoría y sin el «sí» de Matheus.**

## 6. Calendario
- **Parte A:** puede hacerse ya desde el celular, en la app de Gemini.
- **Parte B:** requiere la PC (Antigravity). Matheus viaja del 5-dic a enero sin laptop. Si no se termina antes del viernes 4-dic, queda para enero. No hay prisa: el bot actual sigue operando.
