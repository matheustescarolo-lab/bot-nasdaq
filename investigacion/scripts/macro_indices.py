"""PRE-REGISTRO (10-dic-2026, escrito ANTES de bajar los datos). Índices públicos como contexto del bot.
 M1 Salto de riesgo geopolítico (GPR diario en el 10% más alto de los 252 días previos) → el bot al día siguiente.
 M2 Incertidumbre de política económica alta (promedio de 20 días del EPU en el 20% más alto de los 252 días previos).
 M3 Liquidez neta de la Fed (WALCL − TGA − RRP) subiendo vs bajando en las últimas 4 semanas.
 Medida: $/día del bot (ORB + ruido, reglas base, 1 MNQ) en días «evento» contra el resto.
 ACEPTA como capa de tamaño solo si |t| ≥ 2 en 2019–26, mismo signo en las dos mitades y en 2011–18.
 (El código del estudio se escribe cuando los datos estén en extra/macro/; las reglas de arriba no cambian.)"""
