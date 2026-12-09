# TODO: nombre del proyecto — head-quarters

Espacio de trabajo compartido de TODO: nombre del proyecto. Lo lee cualquier agente de IA; `CLAUDE.md` importa este archivo y solo añade lo específico de Claude Code. Qué es y cómo funciona, para una persona: [README.md](README.md).

## Qué hace TODO: nombre del proyecto

TODO: tres o cuatro frases sobre el negocio o el proyecto: qué produce, para quién, con qué cadencia, quién lo lleva. Detalle en [_shared/business-brief.md](_shared/business-brief.md).

## Departamentos

| Departamento | Qué hace | Entrada |
|---|---|---|

Todavía no hay ninguno. El primero se crea con `icm-extend`.

Lo compartido (roles, modelos, software, credenciales, aprendizajes, plantillas): [_shared/CONTEXT.md](_shared/CONTEXT.md).

## Empezar una sesión

Quien abre esta carpeta normalmente no conoce la estructura. Si el primer mensaje no trae una tarea clara, saluda y ofrece un menú corto en lenguaje llano, sin jerga ("pipeline", "stage", "ICM"), construido desde lo que hay en disco: la tabla de arriba y los `CONTEXT.md` de departamentos y pipelines.

En este orden: lo que se puede pedir ahora, bajo demanda (cada pipeline de cadencia manual); lo que ya corre solo; preguntas sobre cómo o por qué funciona algo, que se responden solo desde lo escrito en este espacio: lo que no está escrito es desconocido, se dice así y no se inventa; proponer una mejora, crear o ampliar una automatización, o preguntar en qué punto está el desarrollo; comprobar que la lógica de una automatización es correcta; una revisión general de la estructura.

Con el espacio vacío, el menú se reduce a una cosa: describir el primer proceso que se repite, para que `icm-extend` lo convierta en el primer departamento y pipeline.

Luego enruta por intención, antes de crear o editar nada. Un cambio a una automatización empieza por su skill:

| La intención suena a... | Haz esto |
|---|---|
| "propongo mejorar X", "¿vale la pena hacer X?", "¿en qué punto está el desarrollo?" | Invoca `icm-cto`: evalúa, decide y planifica en `_desarrollo/` |
| "añade / crea / amplía X", "dale más contexto" | Invoca `icm-extend` primero; no construyas a mano. Si toca scripts, tests o no cabe en una sesión, `icm-cto` lo planifica |
| "continúa el sprint", "sigue con la iniciativa X" | Invoca `icm-build` |
| "¿esto funciona bien?", "revisa la lógica" | Invoca `icm-review` |
| "¿la estructura está bien?", "revisión general" | Invoca `icm-audit` |
| Una tarea concreta de un departamento | Routing en [CONTEXT.md](CONTEXT.md) |

## Cómo llega un cambio

Todo cambio, sin excepción, sigue [.claude/skills/_shared/references/git-workflow.md](.claude/skills/_shared/references/git-workflow.md): rama, pull request, aprobación de quien nombra [_shared/roles.md](_shared/roles.md), fusión. Nada es real hasta fusionarse.
