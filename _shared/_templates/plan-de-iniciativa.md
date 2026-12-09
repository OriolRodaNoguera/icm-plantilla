# Plan — <iniciativa en una línea>

## Contexto
<Qué se quiere y por qué, en 3–5 frases. Qué existe hoy y qué cambia cuando esto esté hecho.>

## Veredicto
- **Valor:** <qué mejora y cómo se nota: calidad de la salida, tiempo de la persona, fiabilidad. Cada ejecución o casos raros.>
- **Coste y riesgo:** <qué contratos de datos, etapas con modelo o scripts compartidos toca; cuántos consumidores hay que migrar.>
- **Alternativa más simple:** <la versión con casi todo el valor y menos riesgo, o "ninguna" con el motivo.>
- **Veredicto:** hacer ahora — <por qué esta versión y no la simple, si difieren>.

<Si la iniciativa añade departamento, pipeline, etapa o config, las respuestas al gate de `icm-extend` van aquí o en un `gate.md` al lado.>

## Diseño
<Antes de cortar sprints. Toda iniciativa que construya o cambie una automatización rellena los cuatro bloques; si no toca ninguna, «no aplica» y el motivo. Un paso sin fila no entra en un sprint. Un bloque cambia como se escribió: con `icm-cto`, en la PR que lo necesita.>

**Salida y entradas.** La salida es el entregable final, no la de cada etapa; si es un estado de un sistema (una base de datos, otro repo), la fila nombra el archivo o la cuenta que lo demuestra. Las entradas con su Fuente, Ubicación, Alcance y Para qué van en `## Entradas` de cada contrato; aquí, solo la prueba de que cada una se abrió.

| Entregable final | Formato | Quién lo consume | Ejemplo aprobado por la persona (ruta) |
|---|---|---|---|
| <archivo o carpeta> | <formato> | <persona o pipeline> | <ruta, y qué se compara con él: formato, campos, extensión; en una migración, la última salida del método anterior que la persona daba por buena, como forma a la que parecerse, no como verdad de cada valor; si no hay, «no hay: S01 lo produce con <quién> delante»> |

| Entrada | Instancia real abierta en esta sesión (ruta) | Qué se comprobó en ella |
|---|---|---|
| <archivo, carpeta o conector> | <ruta real, no supuesta; de un conector, la respuesta real guardada junto a este plan; si aún no existe, «no hay: S0N la obtiene» y nada de este plan da por hecha su forma> | <el nombre, el campo o el formato que el plan da por hechos> |

**Qué hace un script y qué hace el modelo.** Un paso es del modelo solo por una de dos razones: la salida es prosa para una persona (escribir, resumir, proponer), o clasifica, casa, extrae o elige y una medida sobre entrada real (la regla de script pasada por cada caso real que hay, con sus aciertos y fallos escritos aquí), o un precedente de `_shared/aprendizajes.md` («Cuando el criterio es el significado del texto, ningún umbral lo sustituye», «Decidir si una frase cambia el estado del mundo es interpretación, no coincidencia de patrones»), enseña que ninguna regla de script separa los casos. Sin una de las dos, es de script.

| Paso | Script o modelo | Por qué no basta un script | Qué decide el modelo, y nada más | Qué lo comprueba |
|---|---|---|---|---|
| <paso> | script | — | — | — |
| <paso> | modelo: prosa | <qué lee la persona> | <la pieza> | <el validador que la mide y quién la lee en su puerta> |
| <paso> | modelo: elegir | <la medida o el precedente> | <el archivo más pequeño que contiene su decisión: una clave sobre la propuesta del script, un mapa de bordes, una categoría por tramo; nunca una copia de la entrada> | <el script que la aplica y el dato que el modelo no ve con el que la comprueba> |

**Etapas.** <N> etapas. Dos pasos seguidos son una etapa cuando comparten consumidor, herramienta y modo de fallo (qué lo rompe y quién lo arregla) y nadie mira entre ellos; son dos cuando uno de esos cambia o hay una puerta humana entre medias, no porque tengan verbos distintos.

| Frontera | Motivo |
|---|---|
| <NN → NN+1> | <puerta de <quién> / consumidor: cuál / herramienta: cuál / modo de fallo: cuál> |

Cabría en N−1 si <qué tendría que ser verdad; o «no: cada frontera tiene su motivo»>.

**Casos de prueba.** Uno o dos ya en disco, en el checkout principal, como dice `_desarrollo/CONTEXT.md`: por defecto los de referencia de ese archivo; otro solo si tiene lo que a esos les falta para este cambio, con el motivo. Cada sprint que toca una etapa corre sobre ellos y compara; la entrada de la semana no es una prueba. Una etapa que escribe en un sistema vivo se prueba con su ensayo sin escribir o sobre una copia, y el estado del sistema después lo demuestra.

| Caso | Carpeta | Salida esperada (ruta: la aprobada o la de la iteración anterior) | Cómo se compara |
|---|---|---|---|
| <nombre del caso> | <ruta de la entrada en disco> | <ruta> | <byte a byte para un script; para una etapa con modelo, las propiedades que fija el contrato (tiempos, recuentos, límites, validación), con ejecución de control si el contrato cambió; o la lectura de quién> |

## Decisiones cerradas
- <Hecho y motivo. No la conversación que lo produjo.>

## Fuentes
- <Archivos que se leen antes de tocar nada: contratos, `_config/`, scripts, tests, fixtures.>

## Sprints
<Un sprint = un objetivo, una o dos sesiones, rama propia. Ordenados por dependencia y riesgo. Cada uno con su verificación: lo que no se puede verificar no entra.>

### S01 — <nombre>
Rama `s01-<nombre>`. Entregables: <archivos o comportamientos concretos>. Diseño: <qué filas de `## Diseño` construye, si toca una etapa>.
Verificación: <comando o comprobación → resultado esperado; si toca una etapa, la ejecución sobre los casos de prueba de `## Diseño` comparada con su salida esperada>.

### S02 — <nombre>
Rama `s02-<nombre>`. Entregables: <...>. Diseño: <...>.
Verificación: <...>.

## Fixtures que cambian
- <Qué salidas congeladas o esperadas alterará legítimamente esta iniciativa y por qué. Si ninguna, decirlo.>

## Fuera de alcance
- <Lo que no se hace en esta iniciativa y por qué. Lo que merezca hacerse después va a `_desarrollo/backlog.md`.>
