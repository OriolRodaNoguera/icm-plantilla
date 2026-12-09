# Presupuesto de contexto

Cuánto puede pesar cada archivo de fábrica, qué frase merece quedarse en él y qué frase no se puede aplicar. Lo cuenta `scripts/presupuesto_de_contexto.py`, que lee de aquí cada tope por la frase que lo dice: cambiar una cifra aquí cambia la guarda sin tocar código.

## Cómo se cuenta

Palabras, como `wc -w`: `len(texto.split())`, con tablas, rutas y comentarios, sin descuentos, porque es lo que el modelo lee. Las cifras salen de los presupuestos por capa del método (`../.claude/skills/_shared/references/core.md`) a 0,66 palabras por token; la de la cadena de entrada, 3.000 tokens, es propia.

En una celda «Ubicación», los grupos separados por « o » (la palabra sola, entre espacios) son alternativas de las que una ejecución carga una, como las referencias de una etapa con modos: la carga cuenta el grupo más pesado y el informe lo nombra. Dentro de un grupo los archivos se citan como en cualquier celda y suman; un grupo que apunta a `output/` no cuenta. Un archivo que no existe es error en cualquier grupo. Fuera de eso, una celda «Ubicación» no lleva « o »: partiría en dos lo que se carga junto.

## Presupuesto por clase

| Clase | Qué archivos | Tope |
|---|---|---|
| `entrada` | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | hasta 530 palabras |
| `routing` | `CONTEXT.md` raíz, de departamento, de índice de pipelines y de pipeline; `_shared/CONTEXT.md` y el `_shared/CONTEXT.md` de cada departamento | hasta 330 palabras |
| `contrato` | `stages/*/CONTEXT.md` | hasta 330 palabras |
| `referencia` | `stages/*/references/*.md` | hasta 1.320 palabras |
| `config` | `_config/*.md` de cada pipeline | hasta 1.320 palabras |
| `compartido` | `_shared/*.md` del espacio y de cada departamento, y las fichas de `_shared/external-systems/*.md` | hasta 1.320 palabras |

La carga de una etapa cabe en 5.280 palabras: su contrato más cada `references/`, `_config/` y `_shared/` que cita la columna «Ubicación» de su tabla de Entradas, archivo entero, porque es lo que se carga. Cada archivo se cita por su ruta relativa; una celda que apunta a `output/` no cuenta.

La cadena de entrada cabe en 1.980 palabras: `AGENTS.md` y los cuatro routing hasta el `CONTEXT.md` de un pipeline, medida por pipeline.

**Externo**, sin tope, se cuenta y suma en la carga: `_shared/estilo-oriol.md` y `_shared/copywriting-oriol.md`, si el espacio los trae. Son de Oriol y se sustituyen enteros.

**Fuera**, no se mide como archivo porque no es fábrica; si una tabla de Entradas cita uno, cuenta en esa carga: `README.md`, `_shared/aprendizajes.md`, `_shared/business-brief.md`, `.claude/**`, `_desarrollo/**`, `_shared/_templates/**`, `_shared/credentials/**`, `**/output/**` y `**/fixtures/**`.

Un archivo que cae en dos clases es de la más específica: «Fuera» y «Externo» antes que cualquier otra, `routing` antes que `compartido`. Un `.md` que no cae en ninguna clase es error. Una carpeta nueva se declara al nacer, aquí y en `CLASES` del script.

## Qué se queda

Una frase se queda solo si cambia lo que el modelo hace en esta ejecución. Grasa, en cinco clases:

1. Evidencia o historia: cifras de una ejecución, «en la del día 12…», «desde S03…», por qué se decidió. Va a `aprendizajes.md` o al sprint.
2. Comandos con rutas completas dentro de un contrato. El contrato dice «el script X con la entrada Y»; el comando vive en la tabla de comandos del pipeline.
3. La misma regla en dos archivos. Se queda en uno y el otro lo cita.
4. Explicaciones que no cambian lo que hace el modelo: cómo funciona un script por dentro, qué pasaría si.
5. Texto para la persona donde ya tiene otro sitio: el recibo, el README, el informe del validador.

Dos límites. El porqué real de una regla, con su evidencia en una línea, se queda. Una regla de plataforma más estricta que la guía de escritura no es un duplicado: se queda y dice qué prohíbe que la guía permite.

Lo que el script no ve se juzga con esta lista. El script avisa de dos cosas que apuntan a grasa: una frase de 8 o más palabras igual, dentro de una línea, en dos archivos de fábrica cuando uno es contrato, referencia o `_config/` (no mira tablas, bloques de código ni encabezados, así que una regla repetida en dos tablas no la ve), y, de una referencia, `_config/` o compartido que está sobre tope, cuál es su sección `##` más gorda.

## Qué confunde

Una lectura en frío, por un agente sin memoria del espacio que camina desde `AGENTS.md` hasta las etapas que un cambio tocó, lista lo que no pudo aplicar o no pudo responder; la lista y lo que se arregló van a la verificación del sprint. Cada hallazgo es un defecto del archivo, no del lector, en seis formas:

1. Dos archivos que una etapa carga juntos se contradicen y ninguno dice cuál manda.
2. Una regla sin cifra: «corto», «orientativo», «si hace falta».
3. Un ejemplo escrito en otra forma que la salida, sin decir en qué forma está.
4. Una parada que no dice quién decide ni qué puede corregir el modelo.
5. Un archivo o dato con dos nombres, o sin camino hasta quien lo consume.
6. Un conjunto o un valor que ningún archivo fija y el modelo tiene que elegir: qué candidatos, qué tiempo, cuántos.

La evidencia de cada forma está en `aprendizajes.md`. El encargo de una ejecución real con modelo pide además la lista de reglas que no supo aplicar; va a la misma verificación y se juzga con esta misma lista.

## Si falla

- «sobre tope», «sobre su tope temporal»: se recorta con «Qué se queda». Un error de carga o de cadena nombra también los archivos que la suman.
- «excepción caducada»: el archivo ya cabe; se quita su fila y se baja «Como mucho N». «tope temporal alto» es aviso: se baja la cifra de la fila a la de hoy.
- «entrada que no existe», «entrada que no se puede medir», «sin tabla de Entradas»: la tabla de Entradas del contrato cita mal; se corrige la ruta.
- «excepción sin medida», «excepción sin iniciativa», «demasiadas excepciones»: una fila de la tabla de abajo apunta a una ruta movida o a una iniciativa que no existe, o sobran filas.
- «sin clase»: se declara la carpeta aquí y en `CLASES` del script.
- El script se para con código 2: este archivo ha perdido la frase de un tope o lo dice con dos cifras; el mensaje cita la frase buscada.

## Excepciones vigentes

Un trinquete: el tope temporal es el tamaño del archivo el día que entró, solo baja, y la fila se quita cuando cabe. «Quién la quita» es una iniciativa con carpeta en `_desarrollo/`, o `aceptada` cuando Oriol decide que se queda: no la quita ninguna iniciativa, pero tampoco puede crecer. Una fila con `(carga)` tras la ruta de un contrato cubre la carga de su etapa; con `(cadena)` tras el `CONTEXT.md` de un pipeline, su cadena de entrada.

Como mucho 3 excepciones vigentes.

| Ruta | Tope temporal | Quién la quita |
|---|---|---|
