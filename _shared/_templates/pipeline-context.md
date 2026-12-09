# <nombre-pipeline> — <propósito en una línea>

## Propósito
<Qué mantiene verdadero o qué produce este pipeline, en 1 o 2 frases.>

## Cadencia
<Cada cuánto corre y qué dispara una ejecución. Si el pipeline está programado, el Prompt de su
`_config/schedule.md` invoca la skill compartida `icm-run`, que ya sabe encadenar todas las etapas en una
sesión: no repetir aquí esa lógica. Describir solo qué dispara una ejecución y en qué se diferencia el
alcance de un modo respecto a otro (por ejemplo, qué busca un barrido programado frente a una invocación directa).>

## Etapas
1. [01_<nombre>](01_<nombre>/CONTEXT.md) — <trabajo en una línea>
2. [02_<nombre>](02_<nombre>/CONTEXT.md) — <trabajo en una línea>

## Configuración compartida
- <Enlaces a los archivos de _config/ o _shared/ que usa este pipeline.>

## Preguntas abiertas
- TODO: <lo que sigue sin decidir, o espera un valor real de una persona.>
