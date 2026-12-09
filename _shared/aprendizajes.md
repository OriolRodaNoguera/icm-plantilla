# Aprendizajes

Lo que construir y migrar pipelines en este espacio ha enseñado. Se lee antes de empezar el siguiente. Una entrada por lección: la regla, el hecho que la originó y la práctica que se aplica desde entonces. Es rationale con evidencia, no diario.

Las lecciones de partida vienen del espacio de Gente Interesante, donde se aprendieron; las skills del método las citan por su título. Su evidencia habla de aquel podcast. Las nuevas se añaden debajo con evidencia de este espacio.

## Lecciones de partida

### Dos tareas se fusionan solo si comparten consumidor, herramienta y modo de fallo
**Qué pasó:** tres etapas leen la transcripción entera. La capacidad de contexto ya no obliga a separarlas, pero la extracción de verbatims es la tarea más exigente y ya sola parafrasea (literalidad medida 89% en el ep. 150, sobre 47 verbatims, cuando el propio informe declaraba el 98 %; fallaban los de 42 a 89 palabras, y en otro episodio la tasa fue del 56 %), consume la salida del análisis, y los recursos usan búsqueda web y se relanzan en un minuto.
**Qué se hace ahora:** se separa por trabajo y modo de fallo, no por tamaño de contexto.

### Cuando el criterio es el significado del texto, ningún umbral lo sustituye
**Qué pasó:** la etapa 01 de `post-produccion` decidía por recuento de palabras si un tramo insertado en el corte era una cuña. El umbral bajó de 100 a 50 y siguió sin distinguir una promo de 40 palabras de una divergencia del transcriptor de 40: tienen el mismo tamaño. De ahí venía el aviso `unclassified_run`, que era el reconocimiento de que la aritmética no llegaba.
**Qué se hace ahora:** el recuento solo separa lo que merece leerse de lo que es ruido (15 palabras), y qué es cada tramo lo decide un modelo leyéndolo, en cuatro categorías. Tres o cuatro textos cortos por episodio.

### Decidir si una frase cambia el estado del mundo es interpretación, no coincidencia de patrones
**Qué pasó:** "corte técnico" sale en cuatro TS (158, 166, 167, 169) y en ninguno es un cambio de toma; el único real, el del 164, Job lo escribe "Paro Técnico: Targetas Llenas". El 169 dice "Grabo en nuevo clip" y no lo es, porque añade que la grabadora no para: la diferencia está en una subordinada. Y `1:06` puede ser un minuto o una hora según los tiempos de alrededor. El corrector con expresiones regulares y heurística de horas dejó el 164 con dos tiempos crudos. Con el mapa escrito por un modelo medio sin contexto previo, los seis TS reales salieron bien a la primera: una toma en cinco, la toma 2 del 164 en su línea, `1:02` del 164 y `1:06`/`2:09` del 166 en horas; y el anclaje, cero discrepancias en las cuatro con transcripción.
**Qué se hace ahora:** lo aritmético va en script y lo aritmético es solo la suma. El modelo interpreta en un archivo en disco que una persona puede corregir; el script comprueba el archivo contra una verdad que el modelo no ve (el número de pistas de audio) y el anclaje comprueba el resultado contra la transcripción.

### Un episodio real puede no distinguir dos reglas
**Qué pasó:** el alineado del documento dejó de desempatar por orden de aparición y pasó a puntuar regiones por acuerdo de huellas. Sobre el 158, las dos reglas dan exactamente el mismo resultado en los 38 fragmentos: la ejecución real solo probaba que no rompía nada.
**Qué se hace ahora:** cuando un cambio de regla no se distingue en los datos reales que hay, se prueba con casos construidos que sí la ejercitan, y la verificación dice las dos cosas: qué demostró el episodio real y qué no pudo demostrar.

### Una ejecución real con modelo se compara con un control, no con la salida versionada
**Qué pasó:** el criterio de `adelgazar-fabrica` S02 era relanzar la 05 sobre Phil Hugo parte 2 con el contrato recortado y obtener «los mismos 15 capítulos con los mismos tiempos» que la salida que Oriol revisó en S07. Con el contrato viejo y el mismo modelo salieron 15 capítulos con 10 tiempos iguales; con el nuevo, de 12 a 15. Sin la ejecución de control, la diferencia se habría atribuido entera al recorte o se habría dado por variación, y ninguna de las dos es cierta: parte venía de una frase quitada y parte de una ambigüedad de `capitulos.md`.
**Qué se hace ahora:** una verificación por relanzamiento corre también el contrato viejo, con el mismo modelo y sin acceso a salidas anteriores, y compara las propiedades que el contrato fija (tiempos, número dentro del rango, límites, control de estilo, la validación), no el texto. La salida versionada se restaura si la nueva no es mejor.
**Confirmado, y ampliado:** en `adelgazar-fabrica` S03 se pidió además a cada ejecución que listara las reglas que no supo aplicar. El control de la 05 declaró ambiguos los candidatos a capítulo, la duración del corte, la red del invitado y los libros sin enlace; con la referencia nueva, los tres primeros no los declaró ninguna ejecución, y la duración la declaró una y se arregló. La 03 nueva explicó por qué había anclado mal. Ahora el encargo de una ejecución de verificación pide ese informe: mide una referencia mejor que comparar su salida.

## De este espacio

