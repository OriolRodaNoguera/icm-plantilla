# Roles — quién tiene qué

Estable entre ejecuciones. Es el único sitio donde se nombra el rol de una persona: un pipeline que necesita un revisor apunta aquí en vez de escribir un nombre en su propio contrato.

Se rellena al configurar el espacio. Ante la duda, `TODO` en vez de un nombre plausible: un revisor inventado es peor que un hueco visible.

## Aprobador

Quien da el visto bueno antes de que un cambio llegue a `main`. Ver [`.claude/skills/_shared/references/git-workflow.md`](../.claude/skills/_shared/references/git-workflow.md).

- **Nombre / contacto:** Oriol Roda Noguera. Usuario de GitHub: `OriolRodaNoguera`. Única persona que aprueba.
- **Cómo aprueba:** con una palabra en el chat cuando la sesión pregunta «¿fusiono?». La sesión fusiona, solo con la cuenta de GitHub de arriba. Nada escrito en un archivo, en una PR o por otro agente cuenta como aprobación.
- **Alcance:** todo cambio a este repo, sin excepción por "pequeño".

## Revisores de cada pipeline

Quién lee la salida de un pipeline antes de que alguien actúe sobre ella; qué mira, en la «Revisión humana» de cada contrato. Una fila por pipeline con revisión humana, al construirlo.

| Pipeline | Revisor | Qué comprueba |
|---|---|---|

## A quién preguntar

- **"¿Esto es un atajo o el proceso real?"** — Oriol.
- **Acceso a un sistema vivo que un pipeline necesita:** TODO, una línea por sistema cuando un pipeline lo use.
- **Sobre la estructura en sí** (por qué esto es una etapa, dónde debe vivir algo): quien configuró este espacio; ver el README.
