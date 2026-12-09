# _desarrollo — iniciativas de ingeniería sobre este espacio

Una carpeta por iniciativa: un cambio a las automatizaciones que no cabe en una sesión o que toca contratos, scripts y tests a la vez. Cada una tiene `<slug>/plan.md` y `<slug>/sprints/S0N-<nombre>.md`, estampados de [../_shared/_templates/plan-de-iniciativa.md](../_shared/_templates/plan-de-iniciativa.md) y [../_shared/_templates/sprint.md](../_shared/_templates/sprint.md). El estado es lo que hay en disco: un sprint está en el estado que dice su archivo; una iniciativa está hecha cuando todos sus sprints lo están y sus PR están fusionadas.

| Iniciativa | Estado | Qué es | Plan |
|---|---|---|---|

[backlog.md](backlog.md): propuestas evaluadas que no se hacen ahora, con veredicto y motivo.

Para decidir si algo se hace y planificarlo: la skill `icm-cto`. Para ejecutar el siguiente sprint de una iniciativa: `icm-build`. Un cambio de un archivo sin lógica no necesita carpeta aquí: rama y pull request, con las mismas reglas de verificación.

## Principios

- **Una conversación por sprint.** Cada sprint es una sesión nueva que lee su archivo de sprint y no empieza hasta que la PR del anterior está fusionada, salvo que el plan diga que dos son independientes.
- **Tokens.** Los agentes no leen salidas grandes enteras: `grep`, `head` y los tests. Los traspasos se borran al consumirse para que nadie los vuelva a leer.
- **Verificación antes de dar por hecho:** cada sprint termina con su comprobación escrita en el archivo de sprint y una PR que el aprobador de `_shared/roles.md` aprueba con una palabra en el chat y la sesión fusiona. Nada es real hasta `main`.
- **Casos de prueba, no la ejecución de la semana.** Un desarrollo se prueba sobre entradas reales ya en disco y se compara con la salida aprobada o con la de la iteración anterior. Los casos de referencia de este espacio: TODO, se fijan con el primer pipeline. Correr un pipeline sobre una entrada nueva es operativa, no un sprint.
