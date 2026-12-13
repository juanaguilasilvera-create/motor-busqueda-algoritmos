"""Demostración reproducible de los RF y seguimiento de las tres estructuras."""
import argparse
from pathlib import Path
from contextlib import redirect_stdout
from time import perf_counter
from sistema import Sistema, leer
from estructuras import Persona, AVL, Trie, Monticulo


def mostrar(titulo, datos):
    print('\n'+titulo)
    for p in datos:
        print(p)


def consistencia(s):
    print('AVL:',s.avl.cantidad,'| Trie:',s.trie.cantidad,'| Heap:',len(s.heap.datos))
    assert s.avl.cantidad == s.trie.cantidad == len(s.heap.datos)


def demo(ruta, salida):
    salida.mkdir(parents=True,exist_ok=True)
    s = Sistema()
    inicio = perf_counter()
    personas = leer(ruta)
    carga = perf_counter()-inicio
    tiempos = s.construir(personas)
    print('RF01 - CARGA E INDEXACIÓN')
    consistencia(s)
    print(f'CSV: {carga:.6f} s | AVL: {tiempos[0]:.6f} s | Trie: {tiempos[1]:.6f} s | Heap: {tiempos[2]:.6f} s')
    c = personas[0].codigo
    mostrar('RF02 - BÚSQUEDA EXACTA EXISTENTE', [s.avl.buscar(c)])
    print('Código 1:',s.avl.buscar(1))
    mostrar('RF03 - INTERVALO', list(s.avl.intervalo(c,c+10)))
    pref = list(s.trie.prefijo('gar'))
    mostrar('RF04 - PREFIJO GAR (primeras 5 coincidencias)', pref[:5])
    print('Total:',len(pref))
    mostrar('RF05 - CINCO MEJORES PUNTAJES',s.heap.mejores(5))
    from itertools import islice
    mostrar('RF06 - ASCENDENTE',islice(s.avl.orden(),5))
    mostrar('RF06 - DESCENDENTE',islice(s.avl.orden(True),5))
    codigo = 9000001
    print('\nRF07 - INSERCIÓN Y RECHAZO DE DUPLICADOS')
    s.insertar(Persona(codigo,'Ana','Garay',24,'Andahuaylas',999))
    print(s.avl.buscar(codigo)); consistencia(s)
    try:
        s.insertar(Persona(codigo,'Ana','Garay',24,'Andahuaylas',999))
    except ValueError as e:
        print('Duplicado rechazado:',e)
    print('\nRF08 - ACTUALIZACIÓN')
    assert s.actualizar(codigo,'Ana','Rojas',25,'Cusco',1000)
    print(s.avl.buscar(codigo))
    assert all(p.codigo != codigo for p in s.trie.prefijo('gar'))
    assert any(p.codigo == codigo for p in s.trie.prefijo('roj'))
    print('Retirado de prefijo gar e incorporado a roj.'); consistencia(s)
    print('\nRF09 - ELIMINACIÓN')
    assert s.eliminar(codigo)
    assert s.avl.buscar(codigo) is None
    assert all(p.codigo != codigo for p in s.trie.prefijo('roj'))
    assert all(p.codigo != codigo for p in s.heap.datos)
    print('Código retirado de los tres índices.'); consistencia(s)
    print('\nRF10 - INDICADORES')
    s.avl.buscar(c); print('Nodos visitados en búsqueda:',s.avl.pasos)
    print('Altura AVL:',s.avl.altura(s.avl.raiz),'| Rotaciones acumuladas:',s.avl.rotaciones)
    print('Nodos Trie:',s.trie.nodos,'| Elementos Heap:',len(s.heap.datos))
    s.guardar(salida/'modificados.csv')
    print('CSV guardado. DEMOSTRACIÓN COMPLETADA.')


def seguimiento():
    print('SEGUIMIENTO MANUAL (conjunto reducido)')
    a = AVL()
    for c in (30,20,10):
        a.insertar(Persona(c,'Ana','Garay',20,'Cusco',c))
        print('Insertar AVL',c,'| raíz:',a.raiz.persona.codigo,'| rotaciones:',a.rotaciones)
    print('AVL final: raíz 20; hijo izquierdo 10; hijo derecho 30.')
    t = Trie()
    for c,apellido in ((1,'Garay'),(2,'García'),(3,'Rojas')):
        t.insertar(Persona(c,'Ana',apellido,20,'Cusco',500))
        print('Insertar Trie:',apellido)
    mostrar('Prefijo gar: solo las ramas garay y garcia',t.prefijo('gar'))
    h = Monticulo()
    for c,puntaje in ((1,500),(2,900),(3,700),(4,950)):
        h.insertar(Persona(c,'Ana','Rojas',20,'Cusco',puntaje))
        print('Insertar Heap',puntaje,'->',[p.puntaje for p in h.datos])
    print('Top 2:',[p.puntaje for p in h.mejores(2)])
    print('Heap restaurado:',[p.puntaje for p in h.datos])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--archivo',default='datos/prueba.csv')
    p.add_argument('--salida',default='resultados')
    a = p.parse_args()
    salida = Path(a.salida)
    salida.mkdir(parents=True,exist_ok=True)
    import io
    texto = io.StringIO()
    with redirect_stdout(texto):
        demo(a.archivo,salida)
        print('\n'+'='*60+'\n')
        seguimiento()
    contenido = texto.getvalue()
    (salida/'demostracion.txt').write_text(contenido,encoding='utf-8')
    print(contenido)
