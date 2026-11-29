# Cómo contribuir

Gracias por querer mejorar el arnés. Este proyecto tiene una regla que manda sobre
todas las demás: **una capacidad se declara antes de existir y se mide antes de
publicarse**. Todo lo de abajo sale de ahí.

## Antes de escribir código

1. **Abre un issue** contando qué quieres cambiar y por qué. Para un error, incluye
   la salida de `python -m entradas.comandos.doctor` y la respuesta MCP completa
   (código de error incluido).
2. Si el cambio añade o modifica una herramienta MCP, empieza por su contrato:
   - el contrato en [`contratos/`](contratos/),
   - la especificación FASER en [`docs/faser/`](docs/faser/),
   - y el caso en el oráculo ECA de [`docs/eca/`](docs/eca/).

   El oráculo es la verdad escrita por una persona. **No se edita para convertir un
   fallo en verde.**

## Preparar el entorno

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
npm install            # Appium y UiAutomator2, solo para la campaña real
.\.venv\Scripts\python -m entradas.comandos.doctor
```

Doctor dice qué falta y cómo arreglarlo. Appium se arranca con `npm run appium`,
que solo escucha en `127.0.0.1`.

## Lo que tiene que pasar tu cambio

```powershell
# Banco unitario, sin dispositivo (es la puerta de CI)
.\.venv\Scripts\python -m unittest discover -s tests -v

# Campaña contra un emulador real, si tocas navegación, sesiones o evidencia
$env:ANDROID_MCP_RUN_EMULATOR = '1'
.\.venv\Scripts\python -m unittest tests.test_mcp_emulator_e2e -v
```

CI ejecuta el banco en Python 3.12 y 3.13 y comprueba el catálogo MCP por stdio
real. La campaña ECA con AVD es semanal y no bloquea, pero un cambio de
comportamiento sin campaña no se publica.

## Las líneas que no se cruzan

Los PR que hagan algo de esto se cierran, por útil que parezca:

- aceptar **coordenadas** como entrada del modelo;
- abrir una vía de **shell** genérica (`adb shell <lo que sea>`);
- trabajar contra **dispositivos físicos** o un Appium que escuche fuera de `127.0.0.1`;
- devolver una acción que cambia algo **sin evidencia** en disco;
- devolver errores sin código tipado o con una forma distinta a la de siempre.

## Estilo del PR

- Un PR, un propósito. Si arreglas dos cosas, son dos PR.
- Tests nuevos para el comportamiento nuevo, en `tests/`.
- Una línea en [`cambios/registro-cambios.md`](cambios/registro-cambios.md), en
  «Sin publicar».
- Si cambias la superficie pública, actualiza el README: hay tests que comprueban
  que la documentación y el catálogo dicen lo mismo.

## Licencia

Al contribuir aceptas que tu aportación se publique bajo la licencia
[ISC](LICENSE) del proyecto.
