# _config/schedule.md — plantilla de un pipeline desplegado

Copiar este archivo a `<pipeline>/_config/schedule.md` solo cuando el pipeline pase a ejecutarse por programación. Sin `_config/schedule.md`, el pipeline no está desplegado: lo lanza una persona a mano.

Tres campos y nada más:

- OnCalendar: `Mon,Tue,Wed,Thu,Fri *-*-* 10:00:00` (sintaxis de calendario de systemd, o la del planificador que se use; lo que importa es que la cadencia esté en disco)
- Prompt: "Run the <departamento>/pipelines/<pipeline> pipeline's scheduled run using the icm-run skill, following this pipeline's own CONTEXT.md."
- Notify on failure: `yes` o `no`

El Prompt se copia tal cual, cambiando solo departamento y pipeline. No se improvisa una variante ni se escribe aquí cómo encadenar etapas: eso lo hace `icm-run`.

## Mientras no exista el runner

El runner que ejecuta esto por programación no forma parte del starter. Hasta que se añada, este archivo es una declaración de cadencia prevista y una persona lanza el pipeline a mano.
