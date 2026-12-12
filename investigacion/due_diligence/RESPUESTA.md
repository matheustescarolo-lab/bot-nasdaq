# Auditoría del dictamen de due diligence (12-dic-2026)
Dictamen externo (PDF de 13 páginas, sin acceso al repo). Se revisó punto por punto con datos completos. Corre en la carpeta del estudio (rg_base.pkl, todo_pesos.pkl).

**Estadísticas reales** (`stats_dd.py`; serie exacta del simulador FTMO, 1 MNQ base, 1,944 días 2019–26):
- Media +$37.23/día; desviación $356.6; Sharpe 1.66; sesgo +2.28; curtosis 15.3.
- 1,691 días con operación; ganan 41%; ganancia media +$340; pérdida media −$165; profit factor 1.44.
- Peor día −$1,617; peor ventana de 20 días −$4,029.
- Realista (−$14/día operado): media +$25.06; Sharpe 1.12; profit factor 1.27.

**Sharpe deflactado** (Bailey y López de Prado 2014; varianza anual del Sharpe entre pruebas 0.5):

| Pruebas contadas | DSR |
|---|---|
| 5 | 0.994 |
| 10 | 0.955 |
| 20 | 0.837 |
| 50 | 0.559 |
| 145 | 0.245 |
| 250 | 0.140 |

Las estrategias base (literatura) aguantan; las capas encontradas con escaneos no.

**Tamaño 2–6 MNQ en el simulador FTMO** (`tam_dd.txt`): 6/6/6 domina en realista, mitad y ventaja débil (−$30). El «4 domina a 6» del dictamen viene de su simulación paramétrica simétrica y sin stops.

**Gasto propio > reserva:** los gastos fijos (17/21 por día desde el día 100, ~$17/mes) se restan de la caja sin el chequeo de LIM. El exceso es ~$700 en 5 años.

**Muestra necesaria para confirmar la ventaja** (iid, unilateral 5%, potencia 80%, σ = $357): $25/día → ~1,260 sesiones; $19/día → ~2,180.
