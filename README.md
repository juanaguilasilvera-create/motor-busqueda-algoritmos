# Motor de indexación y búsqueda eficiente de grandes volúmenes de datos

Proyecto integrador de Algoritmos y Estructuras de Datos. Python 3.10 o superior. Datos ficticios. El sistema usa tres estructuras propias: AVL (códigos), trie (prefijos de apellidos) y montículo máximo (puntajes). No se usan dict, set, heapq, bisect, sorted ni sort como índices o algoritmos evaluados.

## 1. Ejecutar

Extraer el ZIP, abrir la carpeta `motor_busqueda` en Visual Studio Code y elegir Terminal > Nueva terminal. En Windows, si `python` no funciona, probar `py`.

```powershell
python --version
python main.py
```

Elegir opción 1 y presionar Enter para cargar `datos/prueba.csv` (1.000 registros). Opciones: 2 exacta, 3 intervalo, 4 prefijo, 5 mejores K, 6 orden, 7 insertar, 8 actualizar, 9 eliminar, 10 rendimiento, 11 guardar CSV, 12 límite de impresión, 0 salir. Las consultas por intervalo y prefijo cuentan todos los resultados pero inicialmente muestran 20; opción 12 con 0 muestra todos. La opción 6 solicita cantidad a recuperar. Los cambios son en memoria hasta guardar. Cargar otro archivo reemplaza la sesión solo si la carga termina correctamente.

## 2. Generar un millón de datos

```powershell
python generar.py --cantidad 1000000
```

El archivo se guarda en `datos/personas.csv` y se carga con opción 1 del menú indicando esa ruta. Códigos únicos 100001–1100000, orden mezclado, semilla 42. Si descargaste el CSV grande por separado, puedes copiarlo como `datos/personas.csv` en vez de generarlo. El generador permite reproducir el archivo; no se sube el millón de registros a GitHub. Se recomienda tener varios GB de RAM libre, especialmente para los experimentos de ordenamiento.

## 3. Pruebas y mediciones

```powershell
python -m unittest discover -s pruebas -v
python demostrar.py
python -m pip install -r requirements.txt
python evaluar.py
python graficos.py
```

Las dos dependencias (psutil y matplotlib) son auxiliares; el motor, los datos y las pruebas unitarias funcionan sin ellas. `evaluar.py` realiza 3 repeticiones para 1.000, 10.000, 100.000, 500.000 y 1.000.000 registros. Cada repetición mide la construcción de las tres estructuras en tres órdenes; las consultas y las modificaciones se comparan en el orden aleatorio. La búsqueda existente usa el último registro del arreglo (caso desfavorable para el método lineal), el intervalo parte del primer código y se extiende 100 unidades, el prefijo es `gar`, y el ranking recupera diez registros. Las mediciones no incluyen la impresión ni las verificaciones. Los tiempos de construcción ordenada excluyen la preparación del orden mediante el recorrido AVL. La memoria RSS corresponde al proceso completo; se registra antes y después de cada fase, no es memoria exclusiva del índice ni su pico. Las estimaciones superficiales por índice se reportan aparte. El archivo `resumen.csv` contiene medianas.

Prueba breve, sin alterar los resultados finales:

```powershell
python evaluar.py --archivo datos/prueba.csv --cantidades 1000 --salida resultados_piloto
python graficos.py --salida resultados_piloto
```

Para la entrega ejecutar las mediciones completas. Si se interrumpen, conservar el mensaje y volver a ejecutar; no completar datos manualmente. Véase `GUIA_PRUEBAS.md` para la lista de capturas.

## 4. Archivos y relación con las clases

- `estructuras.py`: Persona, AVL (semana 11, AVLTreeMap.py), trie (extensión necesaria para prefijos), montículo máximo (semana 12, old_sorting/heap_sort.py).
- `sistema.py`: sincronización de índices, lectura y guardado CSV.
- `main.py`: menú de consola.
- `generar.py`: datos reproducibles.
- `comparacion.py`: fuerza bruta como idea de recorrido lineal (semana 13, Ejemplo_13-1.py trata búsqueda de patrones); Merge Sort propio (semana 12, Ejemplo_12-3.py).
- `evaluar.py`: experimentos y memoria RSS.
- `graficos.py`: gráficos de resultados, diagramas propios y resumen de medianas.
- `demostrar.py`: demostración funcional y seguimiento de operaciones pequeñas.
- `pruebas/`: 17 pruebas unitarias e integración.
- `datos/`: muestra de 1.000 personas.
- `resultados/`: salida de la ejecución del estudiante.

El trie se implementa con referencias hijo/hermano y listas doblemente enlazadas en cada apellido terminal. Se normalizan tildes y mayúsculas. El heap desempata por código menor. Actualizar conserva el código y reemplaza la persona en los tres índices. No hay recuperación transaccional ante falta de memoria o interrupción del proceso. Los apellidos admiten hasta 120 caracteres normalizados para mantener acotada la profundidad recursiva. Las estructuras usan listas básicas solo como almacenamiento y referencias entre objetos.

## 5. GitHub

Crear un repositorio vacío desde GitHub. Desde la carpeta del proyecto:

```powershell
git init
git add .
git commit -m "Proyecto integrador de algoritmos"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/TU-REPOSITORIO.git
git push -u origin main
```

Sustituir la URL por la propia. Si origin ya existe, usar `git remote set-url origin URL`. Si hay error 403, revisar cuenta y permisos. Los archivos grandes, caché y pruebas piloto están excluidos. Los resultados reales de la evaluación sí pueden formar parte del repositorio. No publicar datos personales reales. El informe definitivo se incorpora tras redactarlo con las evidencias locales.
