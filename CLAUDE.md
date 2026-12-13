# CLAUDE.md: bot-nasdaq (léelo al empezar cada sesión)

Proyecto de Matheus Tescarolo: un bot autónomo del Nasdaq (ORB de 30 min + zona de ruido) que opera un reto FTMO 2-Step 100K desde una VM de Azure en México.

**Antes de responder, lee `HANDOFF_MAESTRO.md`**: estado, qué sirve, qué está en duda, qué no sirve, escenarios y decisiones de enero.

## Reglas (no se negocian)
- Nunca pidas ni escribas llaves o contraseñas en el chat ni en el repo (es público). Matheus las pone directo en los secretos de GitHub.
- No toques el bot en vivo (`bot_nasdaq.py`, `bot_ftmo.yml`, `main`) durante la fase 1. Lo nuevo va en ramas.
- Cambios al bot: pre-registro → auditoría de Neon (subir `auditoria/HANDOFF.md` a una rama que no sea `main`) → auditar la auditoría de Neon con datos → «sí» de Matheus.
- Investigación: pre-registro subido antes de correr. Criterios: t ≥ 2 en 2019–26, mitades > 0, costos ×2 > 0, |corr| < 0.3 con el bot, 2011–18 > 0, meseta.
- No inventes datos; las cifras salen del repo o de los docs del proyecto. Si falta algo, pregunta.
- No se usan datos anteriores a 2011. Los datos crudos de Databento/CME no se suben.
- No lances el bot a mano en horario de bolsa. No te conectes a FTMO desde una IP de EE. UU.
- No crees automatizaciones nuevas ni gastes dinero sin el OK de Matheus.
- Solo se quita del bot lo que resta; lo neutral se queda.
- Los commits terminan con la línea `Co-Authored-By` de Claude.

## Estilo
- Respuestas cortas y listas para usar, con opinión basada en datos.
- Español o portugués, según el último mensaje de Matheus.
- Matheus no programa: dale pasos concretos cuando él tenga que hacer algo.
