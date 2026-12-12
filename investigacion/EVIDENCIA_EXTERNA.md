# Evidencia externa que respalda el bot (actualizado 12-dic-2026)

Lo que otros investigadores, con sus propios datos y su propio código, encontraron sobre las dos piezas del bot. Se guarda para presentarlo, por ejemplo a un banco o a un inversionista, y para no depender solo de nuestro backtest.

## Zona de ruido (componente «ruido»)
| Fuente | Qué encontraron | Por qué importa |
|---|---|---|
| Zarattini, Aziz y Barbon, «Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)», Swiss Finance Institute 24-97 (may-2024, rev. feb-2025), SSRN | Inventaron la banda de ruido alrededor de la apertura. Al romperla se entra a favor, con stops dinámicos. Sharpe alto y significativo en el SPY | El bot copia esta regla (escalera, stop 1%) |
| Chuk, «Noise-band Intraday Momentum in Nasdaq-100 Futures», SSRN 7609644 (oct-2026) | En el NQ con 1 micro y datos de 1 min, 2020–jul 2026: **+$10.26 por día neto**, IC95 [+$3.27, +$17.25], Sharpe 1.14, positiva los 7 años. Fue **1 de 2 sobrevivientes entre 144 pruebas pre-registradas**. Un punto de deslizamiento le quita ~22% | Réplica independiente en el mismo mercado que operamos, con otros datos y otro código |

## Impulso de la apertura (componente ORB)
| Fuente | Qué encontraron | Por qué importa |
|---|---|---|
| Gao, Han, Li y Zhou, «Market Intraday Momentum», Journal of Financial Economics (2018) | La primera media hora predice la última en los índices de EE. UU. | Respaldo académico de que la apertura trae información de dirección |
| Baltussen, Da, Lammers y Martens, «Hedging Demand and Market Intraday Momentum», JFE (2021) | El impulso intradía existe en más de 60 índices; lo explica la cobertura de opciones (gamma) | Mecanismo económico detrás del impulso |
| Zarattini, Barbon y Aziz, «A Profitable Day Trading Strategy For The U.S. Equity Market», SFI 24-98 (2024) | El ORB funciona con costos en acciones con noticias. Los marcos de 5, 15, 30 y 60 min dan resultados distintos | El ORB tiene base publicada; nuestro marco es de 30 min |
| Marx, SSRN 7740185 (dic-2026) | En el NQ, la ruptura del rango de apertura solo gana en días amplios | Va con nuestra regla de «sacudida» y con la ventaja débil en días quietos |

## Nuestros propios controles (repo)
- Pre-registro de cada prueba y criterio congelado. Van ~48 ideas descartadas: solo el ORB + ruido del NQ sobrevive.
- Fuera de muestra 2011–18: positiva pero débil. Con costos ×2 sigue positiva. Correlación 0.89 entre el bot real y su copia.
- Auditorías independientes (Neon/Gemini) del código y de la investigación.

## Lo que NO respalda la evidencia (decirlo siempre)
- Todos los estudios son backtests. Nadie publica resultados en vivo largos.
- Chuk advierte que todo es dentro de muestra y que no operó contratos reales.
- La ventaja depende del régimen: fue débil en 2011–18.
