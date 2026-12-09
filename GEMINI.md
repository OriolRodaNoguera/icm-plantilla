@AGENTS.md

## Notas solo para Gemini

- **No uses tu memoria entre sesiones para este proyecto.** Cualquier hecho, convención o corrección sobre este espacio se escribe en un archivo del repo (`AGENTS.md`, un `CONTEXT.md`, un `_config/`, `_shared/aprendizajes.md` o una skill). La memoria personal de una sesión es invisible para el resto de personas y máquinas que trabajan aquí.
- Las skills `icm-extend`, `icm-review`, `icm-audit`, `icm-run`, `icm-cto` e `icm-build` se han enlazado desde `.claude/skills/` hacia el directorio `.agents/skills/` para que Gemini pueda utilizarlas de forma nativa. Se invocan por intención según la tabla de `AGENTS.md`, siempre ejecutando lo que dicen, no solo leyéndolas.
