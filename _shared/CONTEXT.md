# _shared — configuración de fábrica común a todo el espacio

Un trabajo: guardar lo estable que usan varios departamentos o pipelines, con una sola casa en vez de una copia en cada `_config/`.

## Qué vive aquí

- `_templates/` — las formas en blanco de `CONTEXT.md` (departamento, pipeline, etapa), `schedule-context.md`, el plan y el sprint de una iniciativa. Lo nuevo se estampa desde aquí.
- `business-brief.md` — el negocio entero; se lee cuando una decisión depende de él y no del pipeline.
- `roles.md` — quién aprueba cambios, quién revisa cada pipeline, a quién preguntar.
- `niveles-de-modelo.md` — qué modelo es cada nivel (rápido, medio, potente) por proveedor.
- `software-necesario.md` e `incorporacion.md` — qué necesita una máquina para ejecutar un pipeline y una persona nueva para empezar.
- `credentials/` — credenciales que leen los scripts; fuera de git salvo su README.
- `aprendizajes.md` — lo que construir pipelines ha enseñado; se lee antes de construir el siguiente.
- `presupuesto-de-contexto.md` — cuántas palabras puede tener cada archivo de fábrica y qué frase se queda o confunde; lo cuenta `scripts/presupuesto_de_contexto.py`.

Cuando un pipeline lea o escriba en un sistema externo, su ficha va en `external-systems/<sistema>.md`. Nada se crea aquí por adelantado: solo cuando un pipeline lo referencie.

## Reglas

- Un pipeline referencia un archivo de aquí por ruta relativa y no guarda copia; lo que solo usa un pipeline se queda en su `_config/`.
- **Las referencias apuntan del consumidor a lo compartido.** Un archivo compartido nunca lista quién lo usa.
