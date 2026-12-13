# HANDOFF MAESTRO: Bot Nasdaq + FTMO (13-dic-2026)

**Para:** cualquier sesión nueva de Claude (chat o Claude Code). Léelo completo antes de responder.
**Fuentes:** repositorio `matheustescarolo-lab/bot-nasdaq` y documentos del proyecto «IBKR PORTFOLIO» (sección 9). Todas las cifras salen de ahí; si falta algo, se le pregunta a Matheus.

---

## 0. Reglas permanentes (no se negocian)
1. **Nada de llaves ni contraseñas en el chat ni en el repo** (es público). Matheus las pone directo en los secretos de GitHub.
2. **El bot en vivo no se toca durante la fase 1 del reto.** El código nuevo va en ramas y se fusiona después.
3. **Ningún cambio al bot sin:** pre-registro + auditoría de Neon (Gemini) + que Claude audite la auditoría de Neon con datos + el «sí» de Matheus.
4. **Método de investigación:** pre-registro subido ANTES de correr. Criterios:
   - t ≥ 2 en 2019–26;
   - las dos mitades > 0;
   - costos ×2 > 0;
   - |correlación| < 0.3 con el bot;
   - 2011–18 > 0 (o t ≥ 2.5 si no hay datos);
   - meseta de parámetros.
5. **No inventar datos.** Si algo no se puede verificar, se dice.
6. **Nunca se lanza el bot a mano en horario de bolsa. Nunca se entra a MetaTrader de FTMO desde una IP de EE. UU.**
7. No usar datos anteriores a 2011 (decisión de Matheus: «el mercado nunca será como entonces»).
8. No crear automatizaciones nuevas sin su OK. Las autorizadas son: exportación semanal, sombra de D4, medición 23/5 y monitoreo semanal.
9. **Solo se quita lo que resta.** Lo que es neutral se queda (decisión del 13-dic).
10. Matheus prefiere respuestas cortas, listas para usar y con opinión basada en datos. Escribe en español o portugués; se le contesta en el idioma de su último mensaje.

## 1. Estado hoy (13-dic-2026)
- **Reto FTMO 2-Step 100K Estándar** (MT5, cuenta …449), fase 1 desde el 2-dic.
  - Equity $99,301.92 (−$698) al 11-dic.
  - Meta de la fase: +$10,000. Pérdida máxima: −$10,000.
  - Días mínimos cumplidos. Modo rescate si la equity baja de $92,000.
- **Servidor:** VM de Azure en México (`azure-mx`). Crédito ~$95 hasta ~mayo de 2027.
- **Clon en demo Tickmill** con reglas FTMO (GitHub Actions).
- **Monitoreo semanal** (`investigacion/monitoreo/informe.md`): VERDE.
- **Medición 23/5:** desde el 7-dic el Nasdaq opera de noche (9 pm–4 am NY). La sesión 9:30–16:00 sigue igual, con subasta de apertura.
  - Primeros 5 días: rango de apertura/ATR 0.45 (normal 0.50); hueco de apertura/ATR 0.26 (normal 0.48).
  - Alerta pre-registrada a las 20 sesiones (~9-ene).
- **Correo a FTMO** enviado el 13-dic, desde matheustescarolo@gmail.com y en inglés (bot, servidor en México, especificaciones de US100.cash, noticias, varias cuentas). Falta la respuesta.
- **Viaje:** Matheus solo tiene celular hasta enero; enero y febrero está en Brasil, con laptop.
- **Revisión externa:** en enero la gente del banco revisa que el proyecto no sea fraude. Después su papá decidiría si lo fondea. Documento para ellos: «Proyecto Bot Nasdaq + FTMO: documento completo» (https://claude.ai/artifact/MPRDnQ6bvhVxbJ4oGJv2RY).

## 2. El bot (la única ventaja comprobada del proyecto)
- **Estrategias:**
  - ORB de 30 min con órdenes pendientes (break even +$150/MNQ; sacudida 0.6%; sin ORB en día de Fed);
  - zona de ruido (Zarattini et al.) con escalera y stop de emergencia de 1%;
  - todo cerrado a las 15:55 NY.
- **Capas activas:** tamaño por volatilidad (0.5–1.5×), gigantes ×1.5, filtro de caída, tope 2×.
- **Capas en sombra (apagadas):** COT, VIX9D/VIX, NFP, cierre de ayer.
- **Tamaño:** 6 MNQ base por cada $100K en todas las fases (6/6/6).
- **Versión congelada:** commit 31fbfa0. Manifiesto SHA-256 y serie diaria en `investigacion/congelado/`.
- **Serie 2019–26** (1,944 días, por MNQ base):
  - media $36.18/día, desviación $345, Sharpe 1.66, sesgo +2.5;
  - 41% de días ganadores; ganancia media +$322, pérdida media −$156, PF 1.43;
  - peor día −$1,347; peor racha de 20 días −$3,183.
- **Escenarios:** «realista» = −$14/día de fricción → $23.4; «mitad» = −$19.5 → $18.4.
- **Fuera de muestra 2011–18:** positivo pero débil (+$5–6/día, t ~1). **Es el principal riesgo:** el ORB del Nasdaq funcionó 2020–26 y no 2015–19 (réplica externa en QuantConnect).
- **Evidencia externa:** Zarattini 2024 (banda de ruido), Chuk 2026 (réplica en NQ, +$10.26/día, 1 de 2 sobrevivientes entre 144 pruebas), Gao 2018 y Baltussen 2021 (impulso intradía). Todo son backtests; nadie publica resultados en vivo largos.

## 3. Lo que SÍ sirve (comprobado y auditado)
| Qué | Evidencia |
|---|---|
| ORB + ruido en el Nasdaq | Única ventaja intradía tras ~96 ideas probadas; sin capas, 2019–26 +$28.6/día (t 3.8) |
| Tamaño por volatilidad | En $/día no suma, pero en el reto FTMO sube la mediana $4–5k (ablación del 12-dic) |
| Tope 2× | Protege las peores pérdidas |
| Break even ORB | «Aporta» justo en el límite (Stouffer 1.52) |
| Tamaño 6/6/6 | Domina a 4/4/4 en todos los escenarios. 7/7/6 se descartó |
| FTMO 2-Step Estándar | Plan base; 12 meses realista: mediana $16.5k (orden real) o $8.8–11.1k (bootstrap prudente) |
| Código multicuenta (4 FTMO) | Rama `multicuenta`, Neon APROBADO; inerte hasta crear `FTMO_CUENTAS` |
| Código multifirma (7 firmas) | Rama `multifirma`, Neon APROBADO (AUDIT_006); 107 pruebas |
| Escalado proporcional de FTMO (6 MNQ por cada $100k) | Certificado: +$15.0k a 3 años (realista), +$8.5k (mitad), +$3.1k (costos ×2). Neon APROBADO. Falta programarlo antes del primer escalado |
| Ejecución real ≈ simulación | Deslizamiento medio 1.56 pts (~$3/MNQ). Tickmill vs Dukascopy: correlación 0.977 |

## 4. Lo que queda en DUDA (vigilar o decidir)
| Qué | Estado | Qué lo resuelve |
|---|---|---|
| Ventaja real en vivo | Solo 8 días; hacen falta ~1,180 sesiones para probar $25/día | Monitoreo semanal y revisión a ~60 sesiones (finales de febrero) |
| Régimen tipo 2011–18 | Peso ~25–30% | Señal en vivo: ORB ≤ 0 con ruido > 0 a las ~60 sesiones |
| Efecto del 23/5 en la apertura | 5 días sin alerta | Alerta pre-registrada a las 20 sesiones (~9-ene) |
| **D4** (3 cierres bajistas → compra 15:55) | En sombra desde el 14-dic | NQ 2019–26 t 3.45; 2011–18 t 1.67; S&P t 2.36. Falló en el simulador FTMO. Su lugar es una cuenta propia (IBKR). Evaluar con ~6 meses de sombra (~junio 2027) |
| R1 martes de rebote; R7 RSI(2) de Connors | En observación (t 2.18 / 2.34) | Más datos |
| Capas «dudosas» (sacudida, Fed, gigantes, caída) | Positivas pero débiles | Se quedan, porque no restan |
| Escalera del ruido | Neutral | Se queda (decisión del 13-dic) |
| Capas en sombra (COT, VIX9D, NFP, cierre de ayer) | Apagadas | Revisión a ~60 sesiones en vivo |
| «Manga» P8 (reversión de las últimas 3 h) | Baja «pierde» de 23% a 16–18%, pero no es pareja entre épocas | Decisión de Matheus + Neon |
| Delta real del NQ (Databento) | Laboratorio listo; falta la cuenta | Solo si pasa su pre-registro |
| Reglas de otras firmas | The5ers (VPS, drawdown, ±2 min), CTI («bracketing»), Audacity (Nasdaq, varias cuentas), Blueberry (aprobación del EA), FundedNext (precio de complementos) | Preguntas por escrito antes de comprar |
| Respuesta de FTMO al correo | Pendiente | Agregarla al documento como confirmación oficial |
| La tarea de los sábados no corrió el 12-dic | Se lanzó a mano y funcionó | Revisar el 19-dic |

## 5. Lo que NO sirve (descartado con datos; no reabrir sin algo nuevo)
- **~96 ideas en 12 rondas.** Las principales:
  - reversión a la media intradía en el Nasdaq (H1, H2, H3, rROD);
  - 48 de 50 ideas de la ronda 12 (intradía, otros mercados, acciones: los costos se comen todo);
  - D1 IBS (muere con la barra de contado);
  - R12 «hueco y sigue» (le resta Sharpe al bot);
  - P8 mediodía, vela de expansión, EMAs, día interior, D5, D6, D10, D13;
  - ORB y ruido en oro;
  - DAX (AUDIT_002; solo queda la prueba en papel hasta ~junio 2027).
- **Cambios al bot descartados:**
  - 7/7/6;
  - 3 MNQ en la fondeada;
  - sprint de una semana / apostar grande;
  - cerrar a las 16:00 o dejar posiciones de noche;
  - más peso a la zona de ruido;
  - datos 2000–2010.
- **Firmas descartadas:**
  - en futuros: Lucid (resta en el portafolio), FundedNext Futures, MFFU, Topstep (sin VPS), Apex y Take Profit Trader (sin bots), Tradeify (exclusividad);
  - en CFD: FundedNext ≥$50K, Goat, FundingPips, Alpha Capital, FXIFY, Fintokei, RZR, OANDA Prop, BrightFunded.

## 6. ESCENARIOS para enero (cifras simuladas: realista / mitad)
**Advertencias que siempre van con estas cifras:**
- Salen de los mismos datos 2019–26 con que se diseñó el bot: son optimistas.
- El formato FTMO da mediana positiva AUN SIN ventaja (pérdida topada a la cuota): **pasar retos no prueba la ventaja**.
- Todas las cuentas corren el mismo bot (correlación 1.0): más cuentas = más capital sobre la misma ventaja, no diversificación.

### 6.1 ¿Una cuenta y esperar el pago, o varias a la vez? (5 años, `investigacion/firmas/k10/RESULTADO.md`)
| Opción | Dinero extra | 2027 mediana | P(≥$50k en 2027) | 5 años (mediana) | Pierde dinero |
|---|---|---|---|---|---|
| **A. Solo la cuenta actual; las demás con los cobros** | $0 | $5.4k / $1.1k | 20% / 14% | $476k / $147k | 23% / 33% |
| **B. +3 FTMO en enero (4 en total) + reserva** | $10k | $33.0k / $15.9k | 42% / 33% | $649k / $276k | 21% / 31% |
| C. +3 FTMO + top 3 firmas en enero | $10k | $43.9k / $13.1k | 48% / 38% | $580k / $150k | 31% / 42% |
| D. +3 FTMO + las 6 firmas en enero | $10k | $31.7k / −$0.2k | 46% / 37% | $442k / $9k | 39% / 48% |

- **C y D son peores que B:** comprar todo a la vez aumenta la probabilidad de perder.
- Las otras firmas se compran con los primeros cobros. Lo que más suman: CTI +$33k, The5ers +$27k y Audacity +$25k a 3 años (realista).

### 6.2 Tamaño de la reserva (plan B, 5 años)
| Reserva | 5 años (realista / mitad) | Pierde (realista / mitad) |
|---|---|---|
| $5k | $476k / $147k | 23% / 33% |
| $10k | $649k / $276k | 21% / 31% |
| $20k | $790k / $479k | 8% / 15% |
| $30k | $821k / $534k | 3% / 8% |
| $40k | $826k / $555k | 1% / 4% |
| $60k | $827k / $564k | 0% / 2% |

- **Probabilidad de perder ≤5% en el escenario «mitad»:** hace falta ~$40k de reserva.
- El dinero que realmente sale del bolsillo es menor que la reserva: mediana $11.3k / $16.3k con $30k / $40k.
- La reserva solo sirve para recomprar retos; un bot sin ventaja la consume.

### 6.3 Plan E año por año (`portafolio9`, bootstrap; invertido → ganado, probabilidad de cerrar el año ganando)
| Año | Realista | Mitad |
|---|---|---|
| 2027 | $9.5k → $34.7k (72%) | $9.5k → $18.3k (62%) |
| 2028 | $9.3k → $67.0k (73%) | $9.9k → $24.5k (61%) |
| 2029 | $9.4k → $69.8k (70%) | $8.8k → $12.8k (56%) |

### 6.4 Prueba de estrés (12-dic)
- Mezclando el orden de los días, la mediana de un reto a 12 meses baja:
  - realista: $16.5k → $8.8–11.1k;
  - mitad: $12.6k → $5.4–7.3k.
- Fricción en el reto a 12 meses:

| Fricción | Mediana | Pierde |
|---|---|---|
| 25 | $8.5k | 30% |
| 30 | $5.4k | 35% |
| 39.6 (ventaja cero) | $4.2k | 39% |
| 45 | $1.0k | 49% |

## 7. DECISIONES PENDIENTES (las toma Matheus, con su papá cuando aplica)
| # | Decisión | Opciones | Recomendación de Claude |
|---|---|---|---|
| 1 | **Presupuesto máximo de pérdida (paso 5)** | Cuánto se puede perder completo antes de parar | Definirlo antes que todo lo demás: decide cuántos retos se pueden comprar (~$590 cada uno) |
| 2 | **¿1 cuenta o 4?** | A (esperar el cobro) o B (+3 FTMO en enero + reserva) | **B solo si pasa la Puerta 1 y el presupuesto alcanza ≥ ~$10k.** Si no, A |
| 3 | Tamaño de la reserva | $5k–$60k | Según el presupuesto. $30–40k baja «pierde» a ≤8% / ≤4%, pero solo si hay dinero que se pueda perder |
| 4 | Otras firmas (CTI, The5ers, Audacity…) | Ahora o con cobros | **Con cobros** (Puerta 2) y con respuestas por escrito |
| 5 | Dinero propio o del papá (cuenta propia IBKR o futuros) | Cuándo | **Puerta 3**: ≥6 meses en vivo, ≥$20k cobrados, promedio en vivo ≥ nivel «mitad» y sin ROJO |
| 6 | D4 en IBKR | Activar o no | Después de ~6 meses de sombra (~junio 2027) |
| 7 | «Manga» P8 | Sí / no | Hoy no: no es pareja entre épocas |
| 8 | Delta NQ con Databento | Abrir la cuenta ($125 de crédito) o no | Opcional, solo como investigación |

### Puertas (cuándo hacer algo más que lo de hoy)
- **Puerta 1, «funciona la máquina» (revisar ~9–15 de enero):** se cumplen TODAS:
  1. FTMO confirma por escrito el bot, el servidor y lo de varias cuentas;
  2. el monitor no está en ROJO;
  3. deslizamiento ≤ 3 pts con ≥15 entradas;
  4. la réplica con velas de Tickmill coincide con lo real;
  5. la medición 23/5 sin alerta a las 20 sesiones;
  6. cero errores graves.

  Si pasa: opción B. Si no pasa: se queda A y se revisa a las 60 sesiones.
- **Puerta 2, «FTMO paga»:** pasar las fases 1 y 2 y cobrar. Desde ahí, las otras firmas se pagan con cobros; programar el escalado proporcional.
- **Puerta 3, dinero propio:** los requisitos de la decisión 5.
- **Reglas para parar (siempre):**
  - 3 retos quemados seguidos (tope de 4);
  - monitor en ROJO;
  - llegar al presupuesto de pérdida;
  - deslizamiento del ruido > 3 pts con ≥15 entradas → ruido a la mitad y revisar.

## 8. Pendientes técnicos de enero (con laptop)
1. Subir la etiqueta git: `git tag -a bot-congelado-2026-12-12 31fbfa0 && git push origin bot-congelado-2026-12-12`.
2. Réplica diaria del bot con las velas reales de Tickmill (`historia_ustec_m5.csv`) para comparar simulado contra real.
3. Mover el clon de Tickmill a la VM; después volver privado el repo.
4. Si se elige B:
   - fusionar `multicuenta` (y luego `multifirma`) a `main` después de la fase 1;
   - crear los secretos FTMO2–4 y `FTMO_CUENTAS`;
   - probar con `prueba=true` fuera de horario;
   - medir la RAM de la VM.
5. Programar el escalado proporcional antes del primer escalado.
6. Preguntas por escrito a The5ers, CTI, Audacity, Blueberry y FundedNext.
7. Revisar el crédito de Azure, el token de cron-job.org y sacar `faceless-render` de Actions.
8. Contador en México antes del primer cobro.

## 9. Dónde está todo
**Repo `bot-nasdaq`:**
- `bot_nasdaq.py` (bot en vivo).
- `investigacion/congelado/` (versión congelada).
- `investigacion/robustez/` (ablación y estrés).
- `investigacion/monitoreo/` (informe semanal).
- `investigacion/sombra/` (D4).
- `investigacion/rescate/`, `ronda11/`, `ronda12/` (ideas probadas).
- `investigacion/firmas/` (multifirma, escenarios $10k y planes).
- `investigacion/escala/` (escalado).
- `investigacion/due_diligence/` (respuesta al análisis independiente).
- `medicion_apertura.md` (23/5).
- `auditoria/` (Neon: se dispara subiendo `auditoria/HANDOFF.md` a una rama que no sea `main`).

**Simuladores (estudio):** `reglas.py`, `reglas_2011.py`, `ftmo_plan_intradia.py`, `portafolio9.py`. Los pickles se regeneran; están en `investigacion/scripts/` y en el manifiesto.

**Docs del proyecto «IBKR PORTFOLIO»:**
- `claude/MAESTRO-enero-2027.md` (este documento);
- `claude/robustez-dic2026.md`, `claude/plan-escalamiento.md`, `claude/propfirms-bots-dic2026.md`, `claude/rescate-descartadas.md`, `claude/ronda12-50-ideas.md`, `claude/evidencia-externa.md`, `claude/plan-ftmo-enero.md`, `claude/handoff-completo-dic2026.md` (historia hasta el 9-dic).

**Documentos de Claude (artifacts):**
- «Proyecto Bot Nasdaq + FTMO: documento completo» (para el banco y el papá).
- «Checklist enero (Brasil)».
