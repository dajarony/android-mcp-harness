# Política de seguridad

Este arnés deja que un modelo de lenguaje maneje un Android. Por eso su seguridad
no es un extra: es lo que promete.

## Qué cuenta como fallo de seguridad

Cualquier forma de que un cliente MCP consiga algo que el contrato le niega. Por
ejemplo:

- ejecutar comandos arbitrarios en el host o en el dispositivo (una shell por la
  puerta de atrás);
- pulsar por **coordenadas** o saltarse el selector semántico;
- actuar sobre un **dispositivo físico** o sobre un emulador distinto del
  configurado;
- que Appium o el servidor queden escuchando fuera de `127.0.0.1`;
- que dos operaciones compartan el emulador saltándose el bloqueo;
- que una acción que cambia algo termine sin evidencia, o con una evidencia falsa;
- leer o escribir archivos fuera de las carpetas de evidencia;
- filtrar credenciales, variables de entorno o rutas privadas en una respuesta.

## Cómo reportarlo

**No abras un issue público.** Usa un aviso privado:
[Security → Report a vulnerability](https://github.com/dajarony/android-mcp-harness/security/advisories/new).

Incluye la llamada MCP exacta, la respuesta completa, la salida de
`python -m entradas.comandos.doctor` y, si puedes, la versión (etiqueta o commit).

## Qué puedes esperar

- Acuse de recibo en un plazo de **7 días**.
- Si se confirma, un arreglo con su test de regresión, una línea en el registro
  de cambios y una nueva versión. Se te cita en el aviso, salvo que prefieras no
  aparecer.

## Versiones con soporte

Solo la última versión publicada en
[Releases](https://github.com/dajarony/android-mcp-harness/releases) y la rama
`main`.

## Fuera de alcance

- Usar el arnés contra dispositivos físicos o con Appium expuesto a la red: el
  proyecto no lo soporta y `doctor` lo desaconseja.
- Avisos de dependencias ya listados en el registro de cambios como pendientes,
  como el aviso moderado de `minimatch`.
