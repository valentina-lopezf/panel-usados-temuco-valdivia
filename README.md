# panel-usados-temuco-valdivia
Panel Usados Zona Temuco/Valdivia

## Actualización

`herramientas/publicar.py` arma `index.html` desde la versión publicada: reemplaza los datasets que cambiaron y, si se le pasa, el código actual del panel (index.html y v2.js del artefacto en Claude).

## Qué cambió (bloque al final del Resumen)
Al terminar cada actualización: agregar la entrada nueva al inicio de `registro_cambios.json` y ejecutar `python3 herramientas/que_cambio.py index.html` (último paso, después de `fechas_pagina.py`). No va como pestaña aparte.
