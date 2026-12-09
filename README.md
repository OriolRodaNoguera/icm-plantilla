# ICM — plantilla de head-quarters

Plantilla en blanco para empezar un espacio de trabajo ICM nuevo: el cerebro compartido del trabajo que se repite en un proyecto. Cada departamento es una carpeta, cada proceso recurrente es una secuencia numerada de pasos con instrucciones en texto plano, y una sesión de IA lee solo lo que el paso actual necesita y hace el trabajo. No hay código de orquestación: la numeración de carpetas es el orden, la jerarquía es el alcance, los archivos en disco son el estado.

No hace falta ser técnico para usarlo. Hace falta saber describir cómo funciona el negocio.

## Empezar un proyecto desde aquí

```
gh repo create OriolRodaNoguera/<proyecto>-hq --private --template OriolRodaNoguera/icm-plantilla --clone
cd <proyecto>-hq
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
claude
```

Después, en la primera sesión:

1. Rellenar los `TODO` de `AGENTS.md` y `_shared/business-brief.md` (nombre y qué hace el proyecto).
2. Revisar `_shared/roles.md`: quién aprueba los cambios.
3. En GitHub, proteger `main`: pull request obligatoria y el check «Presupuesto de contexto» en verde.
4. Describir el primer proceso que se repite y dejar que `icm-extend` lo convierta en el primer departamento y pipeline.

## Qué hay

| | |
|---|---|
| `AGENTS.md` | La entrada, legible por cualquier agente: qué es el proyecto, qué departamentos hay y cómo se empieza una sesión. |
| `CLAUDE.md`, `GEMINI.md` | Importan `AGENTS.md` y añaden solo lo específico de cada herramienta. |
| `CONTEXT.md` | Routing raíz: una fila por departamento. |
| `_shared/` | Lo estable que usan varios departamentos: roles, niveles de modelo, software necesario, incorporación, credenciales (fuera de git), aprendizajes, plantillas y el presupuesto de contexto con su script. |
| `.claude/skills/` | El método (en inglés, lo lee el modelo): `icm-extend` para añadir cualquier cosa, `icm-review` para revisar la lógica de una automatización con la persona delante, `icm-audit` para comprobar la estructura, `icm-run` para ejecuciones programadas, `icm-cto` para decidir si un cambio vale la pena y planificarlo, `icm-build` para ejecutar un sprint y cerrarlo con PR. En `.claude/skills/_shared/references/` están los principios y el flujo de git. `.agents/skills` enlaza aquí para otros agentes. |
| `_desarrollo/` | Las iniciativas de ingeniería sobre el espacio: una carpeta por iniciativa con su plan y sus sprints, y el backlog. |

## Tests

```
bash _shared/scripts/tests/run_tests.sh
python3 _shared/scripts/presupuesto_de_contexto.py
```

Sin modelos ni coste. El segundo corre también en cada pull request (`.github/workflows/`).
