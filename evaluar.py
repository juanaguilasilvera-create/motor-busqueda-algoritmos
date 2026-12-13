"""Experimentos reproducibles. RSS: memoria residente del proceso, no del índice aislado."""
import argparse
import csv
import gc
import platform
import sys
from pathlib import Path
from time import perf_counter
import psutil
from sistema import Sistema, leer
from estructuras import Persona, NodoAVL, NodoTrie
from comparacion import buscar_lineal, prefijo_lineal, mejores_lineal

PROCESO = psutil.Process()


def rss():
    return PROCESO.memory_info().rss


def medir(funcion):
    inicio = perf_counter()
    resultado = funcion()
    return perf_counter() - inicio, resultado


def mismos(a, b, n):
    # Verificación exacta fuera de los tiempos, usando posiciones del heap.
    if len(a) != len(b):
        return False
    marcas = [False] * n
    for p in a:
        if marcas[p.pos]:
            return False
        marcas[p.pos] = True
    for p in b:
        if not marcas[p.pos]:
            return False
        marcas[p.pos] = False
    return True


def evaluar(ruta, cantidades, repeticiones, salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    (salida/'entorno.txt').write_text(
        f'Python: {platform.python_version()}\nSO: {platform.platform()}\n'
        f'Procesador: {platform.processor() or platform.machine()}\n'
        f'CPU lógicas: {psutil.cpu_count()}\nRAM total visible: {psutil.virtual_memory().total} bytes\n'
        f'Archivo: {ruta}\nRepeticiones: {repeticiones}\nVolúmenes: {cantidades}\n'
        'RSS: memoria residente real del proceso antes y después de cada fase; no es memoria exclusiva del índice ni pico.\n'
        'bytes: estimación superficial del índice (sin personas, cadenas ni atributos compartidos).\n'
        'Los tiempos de consultas excluyen impresión y comprobaciones.\n', encoding='utf-8')
    with (salida/'mediciones.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(('n','repeticion','orden','operacion','segundos','pasos','cantidad','bytes','rss_antes','rss_despues','rotaciones'))
        for n in cantidades:
            for rep in range(1, repeticiones + 1):
                gc.collect()
                orden = 'aleatorio'

                def fila(op, t, p='', c='', b='', antes='', despues='', rot=''):
                    w.writerow((n, rep, orden, op, f'{t:.9f}', p, c, b, antes, despues, rot))

                def construir(personas):
                    s = Sistema()
                    for nombre, indice in (('AVL', s.avl), ('Trie', s.trie), ('Heap', s.heap)):
                        antes = rss()
                        inicio = perf_counter()
                        for persona in personas:
                            indice.insertar(persona)
                        tiempo = perf_counter() - inicio
                        despues = rss()
                        if nombre == 'AVL':
                            bytes_indice = sys.getsizeof(indice) + n*sys.getsizeof(NodoAVL(personas[0]))
                        elif nombre == 'Trie':
                            bytes_indice = sys.getsizeof(indice) + indice.nodos*sys.getsizeof(NodoTrie())
                        else:
                            bytes_indice = sys.getsizeof(indice) + sys.getsizeof(indice.datos)
                        fila(nombre+' construir', tiempo, indice.pasos, n, bytes_indice, antes, despues,
                             s.avl.rotaciones if nombre == 'AVL' else '')
                    assert s.avl.cantidad == s.trie.cantidad == len(s.heap.datos) == n
                    return s

                antes = rss()
                t, personas = medir(lambda: leer(ruta, n))
                despues = rss()
                if len(personas) != n:
                    raise ValueError('CSV insuficiente')
                fila('carga', t, c=n, antes=antes, despues=despues)
                s = construir(personas)
                for c, etiqueta in ((personas[-1].codigo,'existente'), (-1,'ausente')):
                    t, p = medir(lambda: s.avl.buscar(c)); fila('AVL '+etiqueta,t,s.avl.pasos,int(p is not None))
                    t, q = medir(lambda: buscar_lineal(personas,c)); fila('Lineal '+etiqueta,t,n,int(q is not None))
                    assert p is q
                # Intervalo siempre contiene al menos un código, incluso en E01.
                desde = personas[0].codigo
                hasta = desde + 100
                t, p = medir(lambda: list(s.avl.intervalo(desde,hasta))); fila('AVL intervalo',t,s.avl.pasos,len(p))
                t, q = medir(lambda: [p for p in personas if desde <= p.codigo <= hasta]); fila('Lineal intervalo',t,n,len(q))
                assert mismos(p,q,n)
                t, p = medir(lambda: list(s.trie.prefijo('gar'))); fila('Trie prefijo',t,s.trie.pasos,len(p))
                t, q = medir(lambda: prefijo_lineal(personas,'gar')); fila('Lineal prefijo',t,n,len(q))
                assert mismos(p,q,n)
                t,p = medir(lambda: s.heap.mejores(10)); fila('Heap top10',t,s.heap.pasos,len(p))
                t,q = medir(lambda: mejores_lineal(personas,10)); fila('Merge top10',t,c=len(q)); assert p==q
                t,p = medir(lambda: list(s.avl.orden())); fila('AVL orden',t,c=len(p))
                ordenadas = p  # recorrido inorden propio, fuera del tiempo de construcción ordenada
                nuevo = Persona(ordenadas[-1].codigo+1,'Ana','Garay',20,'Lima',999)
                t,_ = medir(lambda: s.insertar(nuevo)); fila('Sistema insertar',t,c=s.avl.cantidad)
                t,_ = medir(lambda: s.actualizar(nuevo.codigo,'Ana','Rojas',21,'Cusco',1000)); fila('Sistema actualizar',t,c=s.avl.cantidad)
                t,_ = medir(lambda: s.eliminar(nuevo.codigo)); fila('Sistema eliminar',t,c=s.avl.cantidad)
                assert s.avl.buscar(nuevo.codigo) is None
                assert s.avl.cantidad==s.trie.cantidad==len(s.heap.datos)==n
                del s, p, q, nuevo
                # Quitar referencias del índice anterior antes de reutilizar las personas.
                for desc in (False, True):
                    for persona in personas:
                        persona.hoja = persona.anterior = persona.siguiente = None
                        persona.pos = -1
                    gc.collect()
                    orden = 'descendente' if desc else 'ascendente'
                    datos = reversed(ordenadas) if desc else iter(ordenadas)
                    # construir necesita recorrer tres veces el mismo conjunto.
                    datos = list(datos)
                    otro = construir(datos)
                    del otro, datos
                del personas, ordenadas, persona
                f.flush()
                print(f'{n:>9,} registros | repetición {rep}/{repeticiones} | 3 órdenes completos', flush=True)
    print('Mediciones guardadas en', salida/'mediciones.csv')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--archivo', default='datos/personas.csv')
    p.add_argument('--cantidades', nargs='+', type=int, default=[1000,10000,100000,500000,1000000])
    p.add_argument('--repeticiones', type=int, default=3)
    p.add_argument('--salida', default='resultados')
    a = p.parse_args()
    if min(a.cantidades) < 1 or a.repeticiones < 1:
        p.error('Cantidades y repeticiones positivas')
    evaluar(a.archivo,a.cantidades,a.repeticiones,a.salida)
