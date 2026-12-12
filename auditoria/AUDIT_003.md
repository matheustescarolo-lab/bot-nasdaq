<!-- rama multifirma · commit 4237084 · modelo gemini-3.8-flash · 2026-12-12 06:50 UTC -->
# Auditoría 003
**Veredicto:** APROBADO CON CAMBIOS

| ID | Severidad | Archivo:línea | Problema | Corrección sugerida |
|----|-----------|---------------|----------|---------------------|
| A1 | MEDIO | bot_nasdaq.py:1698 | `guardia_ip()` evalúa `if not es_ftmo(): return` y bloquea la ejecución si la IP es de EE. UU. para **todas** las prop firms, ignorando la bandera `solo_fuera_us` definida en `firmas.PERFILES` (donde Audacity, The5ers, Blueberry, E8 y FundedNext la tienen en `False`). Aunque en el runner actual de Azure México la IP siempre es `MX`, desacopla el comportamiento del perfil formal y rompería la ejecución si alguna cuenta que sí permite IP estadounidense se ejecutara en otro entorno. | Cambiar la condición a: `if not es_ftmo() or not P().get('solo_fuera_us', True): return`. |
| A2 | BAJO | bot_nasdaq.py:1448, 1471-1473, 1487 | En `ftmo_cierre()`, múltiples cadenas de registro y notificaciones mantienen la mención estática a «FTMO» (ej. `🛑 Reto FTMO fase...`, `quien = 'Cuenta FTMO fondeada' if ETAPA == 'fondeada' else f"Reto FTMO fase {f['fase']}"`, y `pide la siguiente en FTMO, cambia los secretos FTMO_*`). En cuentas de CTI, The5ers, E8, etc., esto ensucia la bitácora e issue con referencias a una firma equivocada. | Reemplazar las cadenas literales por `nombre_cta()` o `P()['nombre']` de manera consistente en todo el bloque de cierre. |

## Respuesta a los desacuerdos de Claude
No aplica (HANDOFF.md no incluye desacuerdos con la auditoría previa).

## Preguntas para Claude
1. **The5ers y rupturas ocurridas dentro de la ventana de noticia:** Si el precio rompe el rango ORB a las 10:00:30 (dentro de la ventana de noticia de alto impacto), `bloquea_entrada` frena la orden a mercado. A las 10:02:16 la ventana termina; si el precio retrocedió y se encuentra dentro de `TOLERANCIA_ORB` respecto al nivel roto, el bot lanzará la entrada a mercado con ~2 minutos de retraso. ¿Deseas permitir esta entrada desfasada o es preferible marcar el ORB como cancelado/no operable ese día si la ruptura se produjo durante la ventana de restricción? (En la simulación de `portafolio9.py` no existe modelado de deslizamiento temporal por noticia en The5ers).
2. **Respaldo de calendario en `ventanas_alto_impacto`:** Sin calendario disponible (`sin_cal = True`), se asumen ventanas a las 10:00 y 14:00 NY. ¿Se verificó si alguna de las firmas (especialmente The5ers) sanciona aperturas en noticias de las 8:30 NY si una posición quedara abierta o si se intenta operar antes de las 9:30? (Dado que el bot opera de 9:30 en adelante, 8:30 no afecta aperturas, pero confirma que no haya pendientes residuales activadas en premarket).
