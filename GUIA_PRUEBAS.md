# Guía para obtener las evidencias del proyecto

## Preparación

Abrir la carpeta extraída en VS Code. Ejecutar `python --version` y `python main.py`. Crear una carpeta `capturas` en el proyecto (ya se incluye una vacía). Guardar capturas con Win + Shift + S; no recortar resultados, mensajes de error ni cantidades. No hace falta tomar fotos del código; el código fuente ya está disponible.

## Capturas de funcionamiento

| Archivo | Qué ejecutar / qué debe verse |
|---|---|
| 01_menu.png | `python main.py`: menú inicial. |
| 02_carga_prueba.png | Opción 1, Enter: 1.000 registros y tiempos de AVL, trie y heap. |
| 03_busqueda.png | Opción 2, código 100001: persona localizada y nodos visitados. |
| 04_intervalo.png | Opción 3, desde 100001 hasta 100010: 10 registros. |
| 05_prefijo.png | Opción 4, `gar`: apellidos coincidentes y total. |
| 06_mejores.png | Opción 5, cantidad 5: cinco puntajes en orden. |
| 07_orden.png | Opción 6, cantidad 5, descendente `s`: códigos en orden descendente. |
| 08_insertar.png | Opción 7: código 9000001, nombres Ana, apellidos Garay, edad 24, ciudad Andahuaylas, puntaje 999. |
| 09_actualizar.png | Opción 8: código 9000001, Ana, Rojas, 25, Cusco, 1000. Opción 2 y mismo código para mostrar el cambio. |
| 10_eliminar.png | Opción 9, 9000001. Opción 2 y mismo código: no encontrado. |
| 11_indicadores.png | Opción 10: cantidades iguales, altura, rotaciones y nodos. |
| 12_pruebas.png | Resultado final de las 17 pruebas unitarias, incluyendo `OK` o el error si aparece. |
| 13_generacion.png | `python generar.py --cantidad 1000000`: confirmación de generación. |
| 14_carga_millon.png | `python main.py`, opción 1, `datos/personas.csv`: 1.000.000 registros y tiempos. |
| 15_experimentos.png | Final de `python evaluar.py`: último escenario y ruta de mediciones. |

Si una captura no alcanza para una operación, enviar otra con sufijo `a` o `b`. No repetir capturas idénticas. Las pruebas automatizadas también generan un registro detallado que permite verificar casos sin tomar una imagen de cada uno.

## Registrar pruebas y experimentos (PowerShell, en VS Code)

Salir del menú con 0. Ejecutar en este orden:

```powershell
python -m unittest discover -s pruebas -v 2>&1 | Tee-Object -FilePath resultados/pruebas.txt
python demostrar.py
python -m pip install -r requirements.txt
python generar.py --cantidad 1000000
python main.py
```

En el menú, cargar `datos/personas.csv`, hacer captura 14 y salir con 0 para liberar memoria antes de medir.

```powershell
python evaluar.py
python graficos.py
```

La evaluación completa es más lenta que una consulta: construye 45 veces cada índice (5 volúmenes × 3 repeticiones × 3 órdenes). No abrir programas pesados mientras se ejecuta. No interrumpir si sigue trabajando. Si falla por memoria, enviar el error; se conservarán solo los escenarios terminados y se decidirá cómo completar las mediciones sin inventarlas.

## Enviar para redactar el informe

Enviar un ZIP con las carpetas `resultados` y `capturas`. En PowerShell:

```powershell
Compress-Archive -Path resultados,capturas -DestinationPath Evidencias.zip -Force
```

Contiene `mediciones.csv` (datos brutos), `resumen.csv` (medianas), `entorno.txt` (equipo y método), `pruebas.txt`, `demostracion.txt`, gráficos PNG y capturas. No se necesita enviar el CSV de un millón de personas. Las capturas no sustituyen los CSV de mediciones.

Enviar también los datos reales para la carátula: escuela profesional, curso, docente, integrantes y códigos, ciclo/sección y fecha de entrega. Enviar enlace del repositorio cuando esté publicado. Las cinco interacciones de IA deben documentar consultas reales, resultados y tu valoración crítica: por ejemplo, probar los algoritmos, revisar un error, comparar resultados o modificar una validación. No inventar interacciones.

## Preparación para la sustentación

Ejecutar `python demostrar.py` y revisar `resultados/demostracion.txt`. Explicar las cuatro rotaciones AVL, buscar `gar` en el trie, comparar padre/hijos en heap, actualizar un apellido y puntaje, y justificar por qué el código se mantiene único. Practicar cambiar el prefijo experimental en `evaluar.py`, modificar el K en `demostrar.py` o agregar una validación de edad en `Persona` (y ajustar pruebas si cambia el requisito). No modificar las restricciones sin informar al docente. El informe, manual técnico y guía de sustentación definitivos se redactan con las evidencias locales.
