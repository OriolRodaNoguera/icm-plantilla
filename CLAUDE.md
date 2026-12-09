@AGENTS.md

## Notas solo para Claude Code

- **No uses tu memoria entre sesiones para este proyecto.** Cualquier hecho, convención o corrección sobre este espacio se escribe en un archivo del repo (`AGENTS.md`, un `CONTEXT.md`, un `_config/`, `_shared/aprendizajes.md` o una skill en `.claude/skills/`). La memoria personal de una sesión es invisible para el resto de personas y máquinas que trabajan aquí.
- Las skills `icm-extend`, `icm-review`, `icm-audit`, `icm-run`, `icm-cto` e `icm-build` viven en `.claude/skills/`. Se invocan por intención según la tabla de `AGENTS.md`, siempre con la herramienta Skill, nunca leyendo el `SKILL.md` con Read.
