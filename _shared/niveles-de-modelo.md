# Niveles de modelo

Un pipeline nunca nombra un modelo concreto: nombra un nivel. Este archivo es el único sitio donde un nivel se traduce a un modelo. Cambiar de modelo es editar una celda aquí.

## Niveles

| Nivel | Para qué |
|---|---|
| rápido | Tareas mecánicas con reglas cerradas: reformatear, resolver un empate con criterios escritos, clasificar con pocas categorías. |
| medio | Interpretación con reglas claras: clasificar notas, resumir, extraer con formato fijo, buscar y verificar recursos. |
| potente | Tareas largas donde la literalidad o el juicio pesan: extracción de verbatims extensos, redacción que se publica. |

## Modelo por proveedor

| Nivel | Claude | OpenAI | Google | xAI |
|---|---|---|---|---|
| rápido | `claude-haiku-4-5-20251001` | TODO | TODO | TODO |
| medio | `claude-sonnet-5` | TODO | TODO | TODO |
| potente | `claude-opus-5-5` | TODO | TODO | TODO |
| potente+ (opcional) | `claude-fable-5-1` | — | — | — |

Los TODO no se rellenan de memoria: se verifican contra la documentación del proveedor el día que se use.

## Dónde tiene efecto

- Al lanzar una etapa como subagente: el parámetro de modelo se rellena con la celda del nivel que la etapa declara en su `CONTEXT.md` (`Nivel de modelo:`).
- En ejecuciones programadas, cuando existan.
- Un script que necesita un modelo lo recibe por flag (`--model`) con el valor de esta tabla; un script no lee markdown.

No cambia el modelo de la sesión interactiva: ese lo decide quien la abre.

## Proveedores distintos de Claude

Usar un modelo de otro proveedor dentro de un pipeline requiere un script que llame a su API y una credencial en `_shared/credentials/`.
