# Registro de cambios — android-mcp-harness

Este archivo resume cambios técnicos relevantes del proyecto. Los detalles internos del proceso de desarrollo no forman parte de la documentación pública.

## Sin publicar — 2026-11-28

- README: el diagrama Mermaid de «Cómo está construido» pasa a un diagrama de arquitectura en SVG, claro y oscuro, con la frontera local, las guardias, los caminos de observar y actuar, la evidencia y las dos entradas bloqueadas.
- El banco compara los módulos Python rastreados bajo `logica/` con el mapa `mapa-global/arquitectura.yaml` y falla si falta uno, si el mapa nombra uno que ya no existe o si lo declara dos veces.
- Código de conducta `CODE_OF_CONDUCT.md`: qué se espera, qué no se acepta, cómo reportarlo en privado y sus consecuencias.
- Guía `CONTRIBUTING.md`: contrato antes del código, oráculo intocable, banco y campaña, y las líneas que no se cruzan (coordenadas, shell, dispositivos físicos, acciones sin evidencia).
- Plantillas de issues (fallo con llamada, respuesta y doctor; capacidad como promesa medible) y de PR con la lista de comprobación del contrato; los fallos de seguridad van a un aviso privado.
- Política de seguridad `SECURITY.md`: qué cuenta como fallo (shell, coordenadas, dispositivo físico, escucha fuera de 127.0.0.1, bloqueo, evidencia, archivos, secretos), reporte por aviso privado y plazos.
- Actualiza Appium a 3.9.1 y UiAutomator2 a 8.7.3, manteniendo sus versiones mayores, y renueva el lockfile para retirar los avisos críticos y altos de sus dependencias.
- Doctor recomienda `npm run appium`, cuyo script limita la escucha a `127.0.0.1`, en vez de arrancar Appium con su dirección predeterminada.
- Una regresión comprueba que el remedio publicado por Doctor utiliza el script de arranque y que este conserva la escucha local.
- CI comprueba el lockfile con `npm audit --audit-level=high` para bloquear nuevos avisos altos o críticos.
- Queda pendiente el aviso moderado GHSA-g3hv-75wg-m249 de `minimatch`, propagado por 13 paquetes del árbol. No se fuerza un cambio mayor ni el retroceso a Appium 2 que propone npm; requiere revisar una actualización compatible de la pila.

## 0.8.1 — 2026-11-28

- `ui.get_tree` con `session_id` respeta el techo de tiempo: devuelve `OPERATION_TIMEOUT` y anula el arriendo en vez de `INTERNAL_ERROR` con el driver colgado aún arrendado.
- Cerrar un flujo cuya sesión Appium ya terminó responde `ok`: el hueco se libera igualmente.
- El tiempo de inactividad propio de Appium se calcula desde `ANDROID_MCP_FLOW_IDLE_TIMEOUT`, para que el arnés caduque siempre antes.
- Los tres tiempos de entorno se validan al arrancar (enteros de 1 a 3600 s) con un mensaje que nombra la variable.
- Appium se arranca en `127.0.0.1` en el README, el script npm y la campaña ECA; por defecto escuchaba en todas las interfaces.
- README: licencia ISC (decía MIT), `INVALID_UI_SESSION` en la lista de errores, techo explicado por llamada y animación del sistema completo.
- Título del README con letras de bloque en 3D, dibujadas por `scripts/titulo_readme.py` sin fuentes.
- README sin repeticiones: fuera el diagrama de texto que ya muestra la animación, y la animación deja el nombre del proyecto al título.
- Pruebas nuevas que impiden que el README vuelva a desviarse en errores, licencia y animación.

## 0.8.0 — 2026-08-14

- Catálogo MCP estabilizado en doce herramientas declaradas.
- Sesiones UI reutilizables con caducidad y cierre explícito.
- Límite temporal para llamadas Appium que retienen el emulador.
- Separación interna del resumen de pantalla y del ejecutor de acciones UI.
- Selectores semánticos con contexto `within` para desambiguación.
- Compatibilidad verificada con Android API 34 y API 36.
- Flujo de referencia contra una aplicación Android real.
- Documentación de arquitectura alineada con los límites de módulos.

## 0.7.x — 2026-08-14

- Mejoras de diagnóstico del entorno con `doctor`.
- Detección de elementos cubiertos por el teclado.
- Soporte de etiquetas accesibles con saltos de línea.
- Evidencia de captura validada para rechazar imágenes planas o inválidas.
- Comprobaciones para mantener sincronizados el catálogo MCP, los validadores y la documentación pública.

## 0.6.x — 2026-08-13

- Guardias de seguridad aplicados a todas las rutas que pueden abrir una sesión.
- Restricción explícita a emuladores Android y Appium local.
- Errores tipados y respuestas normalizadas en toda la superficie MCP.

## 0.5.x y anteriores

- Servidor MCP local por stdio.
- Observación Android mediante ADB de solo lectura.
- Navegación semántica sin coordenadas de entrada.
- Evidencia PNG por operación.
- Contratos FASER, oráculo ECA y pruebas unitarias/E2E para las capacidades publicadas.

Para conocer el estado actual, límites, instalación y verificación, consulta `README.md` y `docs/`.
