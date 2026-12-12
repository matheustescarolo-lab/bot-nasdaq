# Versión congelada del bot (12-dic-2026)

Paso 1 de la due diligence. Esta es la «foto» oficial: código del bot en vivo, datos y serie diaria con la que se hicieron todas las simulaciones. Cualquiera puede verificarla con `sha256sum`.

- **Referencia oficial:** commit `31fbfa0` de main (31fbfa086bc3fc5080149aaf709ccedf621abd3f). La etiqueta `bot-congelado-2026-12-12` existe en la copia de trabajo, pero el entorno no permitió subirla a GitHub; se sube en enero desde la laptop (`git tag -a bot-congelado-2026-12-12 31fbfa0 && git push origin bot-congelado-2026-12-12`).
- **Último cambio del código del bot en vivo:** commit 430e4ed (2026-12-02).
- **Configuración en vivo:**
  - ORB 30 min con órdenes pendientes, break even +$150/MNQ, sacudida 0.6%, sin ORB en día de Fed.
  - Zona de ruido con escalera y stop de 1%.
  - Capas activas: tamaño por volatilidad (0.5–1.5×), gigantes ×1.5, filtro de caída (ayer < −1% sin ruido; < −2% sin ORB), tope 2×.
  - Capas en sombra (apagadas): COT, VIX9D, NFP, cierre de ayer.
  - Base 6 MNQ por $100K; freno diario; cierre 15:55 NY.
- **Serie diaria completa** (`serie_diaria_2019_2026.csv`): por día, P&L de ORB y ruido por 1 MNQ, peor punto intradía, pesos de las capas, MNQ con base 6 y P&L del bot por contrato de base.
  - Media +$36.18/día; desviación $345.4; Sharpe 1.66; sesgo +2.51.
  - 41% de días ganadores; +$322 / −$156; profit factor 1.43; peor día −$1,347; peor 20 días −$3,183.
  - Antes del ajuste «realista».
- **Serie 2011–2018 sin capas** (`serie_diaria_2011_2018_sin_capas.csv`): NSX ×3.
- Las series se regeneran con `exportar_congelado.py` desde `rg_base.pkl` / `rg_2011.pkl`, que producen `reglas.py` y `reglas_2011.py`.

## Sellos SHA-256
| Archivo | SHA-256 |
|---|---|
| `bot_nasdaq.py` | `a3020750d51e38f08c08c7b187828629c0ab49ae613b0a077560f174773f0813` |
| `contexto.py` | `d9e4f5d23bd44cef73bf8a8d10fb05498e3da62242697f8a7b56f5c3a1f4feef` |
| `estrategias.py` | `b373b02d15fffc07a5437c1d1f39cca479bdefff764f0096e8662ae1aa6f3a2a` |
| `vigia.py` | `dbdbd5ff6f0c2aa366694285630bd99cb3c0b1616ae219fe84ea1f0f0227de38` |
| `rasgos.py` | `1c4389d679c0f6f7625b0a5b2b279a510f58fd88b32270e48444b624eccad23d` |
| `exportar_historia.py` | `f7a0f0da6a6618e3425e17af8fad8ee3d903e196080bc02a0949555edc2e9702` |
| `medir_apertura.py` | `662de0e7cbcf83403dcc5d4a64c16c1fc48e8de199e77717d09d072fa7605226` |
| `.github/workflows/bot_ftmo.yml` | `aa613fa1a684d95235fdd68a932f2c22a1381e3b17c73a4c59a9edd94a913c2f` |
| `historia_nas_dukascopy.csv` | `f2c5e3b64a75bad36c5d613931c88799f4d50a814833aaaf87bdabf6d01bcc97` |
| `extra/nsx_m5_2011_2018.csv` | `25079dc9183b43c07b7ae12f1c757e09471a6734b52759ba749ba93f4555c68c` |
| `investigacion/scripts/calendario.py` | `727e759858cf01a4b1075633227ccf5ffc48d1263bc4829616fa8be53ace3c28` |
| `reportes_gigantes.csv` | `e6d97642e1fc67a1888a8bab4e456b5e8616519a3f8850f6b3249a7e846adbb1` |
| `investigacion/scripts/reglas.py` | `dc14dea3c85941fabb5b705d31271f5cb2faae9a9cd4771c9af587a40c24348a` |
| `investigacion/scripts/reglas_2011.py` | `c8103e3d94523972e04498cf2b64ddddedb5c7fc083700d1737b9d6b6b5f4e96` |
| `investigacion/scripts/ftmo_plan_intradia.py` | `228ff983d5be8d7ada269ef1ba6471e27451063c478d07fac2b2c2ee6d4306db` |
| `investigacion/scripts/agresivo.py` | `4a3fa291c5d54881383e8d4d8a6af1bab15ee3bbda5cf968b6df510033688cc2` |
| `investigacion/scripts/todo.py` | `a2f231f81c4171e66f314ca95f43d644cfeebf503fb9f3f4b105c8c6f0a51b8e` |
| `investigacion/congelado/serie_diaria_2019_2026.csv` | `90c78e5f3774acd9d410f9f314d2385ab03b47212e3c23449930e72cd474d421` |
| `investigacion/congelado/serie_diaria_2011_2018_sin_capas.csv` | `c0a5e62bce155ad20acf388cfe24bdb39887d938d901aff45eb08cb026a2eb89` |
| `investigacion/congelado/exportar_congelado.py` | `6a65c995474f544caaef6b5efdba06d81a6f055d810ecc435be39e92d22bbf62` |
| `rg_base.pkl` (generado, no versionado) | `458484de475af4c4b3e22b9819998eda2c492d1209394043d6e358423ff547be` |
| `rg_2011.pkl` (generado, no versionado) | `8368c8f751a32705b0b8738dbe9c8b7434d7b7522203d0d3f1b3e08ec9012031` |
| `todo_pesos.pkl` (generado, no versionado) | `506ac1ba6cb8aeb58e08e44a55a7d9326603d8930b3dc31f2501a60e8ad417de` |

Regla: ningún cambio al bot en vivo ni a estos archivos sin un nuevo pre-registro, la auditoría de Neon y el «sí» de Matheus. Cualquier versión nueva lleva su propia etiqueta y manifiesto.
