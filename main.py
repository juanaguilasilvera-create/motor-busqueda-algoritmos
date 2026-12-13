from time import perf_counter
from sistema import Sistema, leer
from estructuras import Persona
from itertools import islice


def mostrar(registros, limite=20):
    cantidad = 0
    for p in registros:
        if limite == 0 or cantidad < limite:
            print(p)
        cantidad += 1
    print(f'Total recuperado: {cantidad}. Filas mostradas: {cantidad if limite == 0 else min(cantidad, limite)}.')


def campos():
    return (input('Nombres: '), input('Apellidos: '), int(input('Edad: ')),
            input('Ciudad: '), int(input('Puntaje (0–1000): ')))


def main():
    s = Sistema()
    limite = 20
    while True:
        print("\n" + "="*65)
        print(f" MOTOR DE INDEXACIÓN Y BÚSQUEDA | {s.avl.cantidad:,} registros")
        print("="*65)
        print(" 1. Cargar CSV                 7. Insertar persona")
        print(" 2. Buscar código              8. Actualizar persona")
        print(" 3. Buscar por intervalo       9. Eliminar persona")
        print(" 4. Buscar por apellido       10. Rendimiento")
        print(" 5. Mejores puntajes          11. Guardar CSV")
        print(" 6. Recorrido ordenado        12. Límite de pantalla")
        print(" 0. Salir")
        op = input('Opción: ').strip()
        try:
            if op == '0':
                break
            if op == '12':
                nuevo_limite = int(input('Límite de filas (0 = todas): '))
                if nuevo_limite < 0:
                    raise ValueError('Límite negativo')
                limite = nuevo_limite
                continue
            if op == '1':
                ruta = input('Ruta [datos/prueba.csv]: ').strip() or 'datos/prueba.csv'
                inicio = perf_counter()
                personas = leer(ruta)
                carga = perf_counter() - inicio
                nuevo = Sistema()
                tiempos = nuevo.construir(personas)
                s = nuevo
                print(f'Registros indexados: {s.avl.cantidad:,}')
                print(f'Carga: {carga:.6f} s; AVL: {tiempos[0]:.6f} s; Trie: {tiempos[1]:.6f} s; Heap: {tiempos[2]:.6f} s')
                continue
            # Los tiempos no incluyen la escritura por teclado.
            if op in ('2','9'):
                c = int(input('Código: '))
            elif op == '3':
                a,b = int(input('Desde: ')),int(input('Hasta: '))
                if a > b:
                    raise ValueError('Intervalo invertido')
            elif op == '4':
                pref = input('Prefijo: ').strip()
                if not pref:
                    raise ValueError('Escribe un prefijo no vacío')
            elif op in ('5','6'):
                k = int(input('Cantidad: '))
                if k < 0:
                    raise ValueError('Cantidad negativa')
                if op == '6':
                    desc = input('Descendente (s/n): ').lower() == 's'
            elif op in ('7','8'):
                c = int(input('Código: '))
                datos = campos()
            elif op == '11':
                ruta = input('Archivo de salida: ')
            inicio = perf_counter()
            if op == '2':
                p = s.avl.buscar(c)
                print(p if p else 'No encontrado', '| nodos visitados:',s.avl.pasos)
            elif op == '3': mostrar(s.avl.intervalo(a,b), limite); print('Nodos visitados:',s.avl.pasos)
            elif op == '4': mostrar(s.trie.prefijo(pref), limite); print('Pasos del trie:',s.trie.pasos)
            elif op == '5': mostrar(s.heap.mejores(k), limite); print('Comparaciones heap:',s.heap.pasos)
            elif op == '6': mostrar(islice(s.avl.orden(desc),k), limite)
            elif op == '7': s.insertar(Persona(c,*datos)); print('Insertado')
            elif op == '8': print('Actualizado' if s.actualizar(c,*datos) else 'No encontrado')
            elif op == '9': print('Eliminado' if s.eliminar(c) else 'No encontrado')
            elif op == '10': print('AVL:',s.avl.cantidad,'altura:',s.avl.altura(s.avl.raiz),'rotaciones:',s.avl.rotaciones,'| Trie:',s.trie.cantidad,'personas,',s.trie.nodos,'nodos | Heap:',len(s.heap.datos))
            elif op == '11': s.guardar(ruta); print('CSV guardado')
            else: print('Opción inválida'); continue
            print(f'Tiempo de operación (incluye salida en consola): {perf_counter()-inicio:.6f} s')
        except (ValueError, OSError, KeyError) as e:
            print('Error:',e)

if __name__ == '__main__':
    main()
