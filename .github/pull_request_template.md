## Qué cambia y por qué

<!-- Enlaza el issue: Closes #… -->

## La promesa

- [ ] Si toca una herramienta MCP: contrato, FASER y oráculo ECA actualizados antes del código.
- [ ] El oráculo no se ha editado para convertir un fallo en verde.
- [ ] Ninguna entrada nueva acepta coordenadas ni abre una shell.
- [ ] Toda acción que cambia algo sigue dejando evidencia en disco.

## Verificación

- [ ] `python -m unittest discover -s tests -v` en verde.
- [ ] Campaña real (`ANDROID_MCP_RUN_EMULATOR=1`) si cambia navegación, sesiones o evidencia.
- [ ] Una línea en `cambios/registro-cambios.md`.
