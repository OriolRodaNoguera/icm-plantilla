# Credenciales

Esta carpeta guarda los archivos de credenciales que los scripts leen. Todo lo que hay aquí salvo este README está excluido de git. Los valores nunca se escriben en un chat, en un commit ni en un archivo de configuración.

## Archivos

| Archivo | Variables | Servicio y cómo se lee |
|---|---|---|

Una fila por archivo, cuando un script lo necesite. Patrón: el script lo lee desde la raíz del repo; si no existe, usa las variables de entorno del shell; una variable `<SERVICIO>_ENV_FILE` cambia la ruta del archivo, por ejemplo para ejecutar sin credenciales reales.

## Cómo se rellena

La persona copia el archivo a mano desde donde lo tenga. A otra máquina se pasa por un canal que no sea el chat ni git. Formato: una línea `VARIABLE=valor` por variable, sin comillas.

## Lo que no va aquí

Cuentas personales ni contraseñas de servicios.
