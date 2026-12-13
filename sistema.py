import csv
from time import perf_counter
from estructuras import AVL, Trie, Monticulo, Persona


class Sistema:
    def __init__(self):
        self.avl = AVL()
        self.trie = Trie()
        self.heap = Monticulo()

    def insertar(self, p):
        self.avl.insertar(p)  # valida duplicados antes de tocar los otros índices
        self.trie.insertar(p)
        self.heap.insertar(p)

    def eliminar(self, codigo):
        p = self.avl.buscar(codigo)
        if p is None:
            return False
        self.avl.eliminar(codigo)
        self.trie.eliminar(p)
        self.heap.eliminar(p)
        return True

    def actualizar(self, codigo, nombres, apellidos, edad, ciudad, puntaje):
        nuevo = Persona(codigo, nombres, apellidos, edad, ciudad, puntaje)
        if self.avl.buscar(codigo) is None:
            return False
        self.eliminar(codigo)
        self.insertar(nuevo)
        return True

    def construir(self, personas):
        if self.avl.cantidad or self.trie.cantidad or self.heap.datos:
            raise ValueError("Construir requiere un sistema vacío")
        tiempos = []
        for indice in (self.avl, self.trie, self.heap):
            inicio = perf_counter()
            for p in personas:
                indice.insertar(p)
            tiempos.append(perf_counter() - inicio)
        return tiempos

    def guardar(self, ruta):
        with open(ruta, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f)
            w.writerow(('codigo','nombres','apellidos','edad','ciudad','puntaje'))
            for p in self.avl.orden():
                w.writerow((p.codigo,p.nombres,p.apellidos,p.edad,p.ciudad,p.puntaje))


def leer(ruta, limite=None):
    personas = []
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        r = csv.reader(f)
        if next(r, None) != ['codigo','nombres','apellidos','edad','ciudad','puntaje']:
            raise ValueError('Cabecera CSV incorrecta')
        for fila in r:
            if limite is not None and len(personas) >= limite:
                break
            try:
                c,n,a,e,ci,p = fila
                personas.append(Persona(int(c),n,a,int(e),ci,int(p)))
            except ValueError as e:
                raise ValueError(f"CSV, línea {r.line_num}: {e}") from e
    return personas
