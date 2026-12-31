# Sin aperturas en viernes y vísperas de feriado por la tarde (31-dic-2026, antes de medir)

**Por qué:** cumplimiento, no ganancia. FTMO prohíbe el «gap trading»: abrir operaciones «two hours or less before a relevant financial market is closed for at least two hours» (ftmo.com/en/forbidden-trading-practices, leído el 31-dic). US100.cash cierra los viernes 23:55 hora de plataforma = 16:55 NY: el límite estricto es 14:55. El 18-dic el bot abrió a las 15:30.

**Cambio:** en la cuenta FTMO, si el día siguiente del calendario no hay bolsa (fin de semana o feriado), desde la hora de corte no se abre nada (rango de 30 min ni zona de ruido) y se cancelan las órdenes pendientes. Lo abierto se administra y se cierra como siempre.

**Hora de corte, decidida antes de ver números:**
- 14:00 NY (margen amplio) si su costo contra el bot actual es ≤ $1 al día por MNQ base en 2019–26 y en 2011–18.
- Si no, 14:45 NY (el mínimo que cumple, con 10 minutos de margen).
- El cambio se hace aunque cueste: es una regla de la firma. Si 14:45 cuesta más de $1 al día, se le informa a Matheus antes de fusionar.

**Medición:** motor `reglas.py` con las capas activas de hoy, 2019–26 y 2011–18 a precio de 27,500, diferencia diaria pareada.
