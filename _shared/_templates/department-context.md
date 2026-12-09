# <Departamento> — routing

Todavía sin pipelines. Este es el punto de entrada compartido para todo el trabajo de <departamento> en este espacio: peticiones sueltas ("escríbeme un email a este cliente", "revisa este texto") y, más adelante, pipelines recurrentes.

## Fábrica compartida

<Enlace al _shared/CONTEXT.md de este departamento, si lo tiene, o al _shared/CONTEXT.md de la raíz.>

## Peticiones sueltas

<Solo si este departamento también atiende peticiones sin pipeline. Si todo pasará por pipelines, quitar esta sección.>
Para "ayúdame a redactar / preparar / resumir X para Y": leer este archivo y `_shared/CONTEXT.md`, traer los datos que la petición necesite y responder directamente. No hace falta pipeline.

| Área | Propósito | Entrada |
|---|---|---|
| — | ninguna todavía | — |

No crear una carpeta de pipeline a mano. Abrir una sesión de Claude Code en este espacio, describir la tarea recurrente y dejar que corra el proceso de admisión (la skill `icm-extend`): un trabajo por etapa, entradas explícitas, una revisión humana con nombre, ninguna configuración inventada.

**Al añadir el primer pipeline real:** crear `pipelines/`, mover las filas reales de esta tabla a `pipelines/CONTEXT.md` como su propia página de routing, sustituir esta sección por una sola fila `pipelines | <propósito en una línea> | [pipelines/CONTEXT.md](pipelines/CONTEXT.md)`, y añadir aquí una sección `## Cadencia` que resuma cada cuánto corren los pipelines del departamento.
