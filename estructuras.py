"""Estructuras propias: AVL, trie y montículo máximo."""
import unicodedata


def normalizar(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', texto.strip().casefold())
                   if not unicodedata.combining(c))


class Persona:
    __slots__ = ('codigo', 'nombres', 'apellidos', 'edad', 'ciudad', 'puntaje',
                 'pos', 'anterior', 'siguiente', 'hoja', 'clave')

    def __init__(self, codigo, nombres, apellidos, edad, ciudad, puntaje):
        if codigo <= 0 or not 0 <= edad <= 120 or not 0 <= puntaje <= 1000:
            raise ValueError('Código, edad o puntaje fuera de rango')
        if not all(t.strip() for t in (nombres, apellidos, ciudad)):
            raise ValueError('Los campos de texto no pueden estar vacíos')
        if len(normalizar(apellidos)) > 120 or not normalizar(apellidos):
            raise ValueError('Apellido inválido: máximo 120 caracteres normalizados')
        self.codigo, self.nombres, self.apellidos = codigo, nombres.strip(), apellidos.strip()
        self.edad, self.ciudad, self.puntaje = edad, ciudad.strip(), puntaje
        self.clave = normalizar(apellidos)
        self.pos = -1
        self.anterior = self.siguiente = self.hoja = None

    def __str__(self):
        return f'{self.codigo} | {self.nombres} {self.apellidos} | {self.edad} | {self.ciudad} | {self.puntaje}'


class NodoAVL:
    __slots__ = ('persona', 'izq', 'der', 'altura')

    def __init__(self, persona):
        self.persona = persona
        self.izq = self.der = None
        self.altura = 1


class AVL:
    def __init__(self):
        self.raiz = None
        self.cantidad = self.pasos = self.rotaciones = 0

    def altura(self, n):
        return n.altura if n else 0

    def actualizar(self, n):
        n.altura = 1 + max(self.altura(n.izq), self.altura(n.der))

    def derecha(self, n):
        # El hijo izquierdo sube; el nodo anterior baja a la derecha.
        p = n.izq
        n.izq = p.der
        p.der = n
        self.actualizar(n)
        self.actualizar(p)
        self.rotaciones += 1
        return p

    def izquierda(self, n):
        # Rotación simétrica: el hijo derecho sube.
        p = n.der
        n.der = p.izq
        p.izq = n
        self.actualizar(n)
        self.actualizar(p)
        self.rotaciones += 1
        return p

    def balancear(self, n):
        self.actualizar(n)
        # El factor de equilibrio debe quedar entre -1 y 1.
        b = self.altura(n.izq) - self.altura(n.der)
        if b > 1:
            if self.altura(n.izq.izq) < self.altura(n.izq.der):
                n.izq = self.izquierda(n.izq)
            return self.derecha(n)
        if b < -1:
            if self.altura(n.der.der) < self.altura(n.der.izq):
                n.der = self.derecha(n.der)
            return self.izquierda(n)
        return n

    def insertar(self, p):
        def rec(n):
            if n is None:
                return NodoAVL(p)
            self.pasos += 1
            if p.codigo < n.persona.codigo:
                n.izq = rec(n.izq)
            elif p.codigo > n.persona.codigo:
                n.der = rec(n.der)
            else:
                raise ValueError('Código duplicado')
            return self.balancear(n)
        self.raiz = rec(self.raiz)
        self.cantidad += 1

    def buscar(self, codigo):
        self.pasos = 0
        n = self.raiz
        while n:
            self.pasos += 1
            if codigo == n.persona.codigo:
                return n.persona
            n = n.izq if codigo < n.persona.codigo else n.der
        return None

    def eliminar(self, codigo):
        def rec(n, c):
            if not n:
                raise KeyError(c)
            self.pasos += 1
            if c < n.persona.codigo:
                n.izq = rec(n.izq, c)
            elif c > n.persona.codigo:
                n.der = rec(n.der, c)
            else:
                if not n.izq:
                    return n.der
                if not n.der:
                    return n.izq
                # Dos hijos: reemplazar por el sucesor inorden.
                s = n.der
                while s.izq:
                    s = s.izq
                    self.pasos += 1
                n.persona = s.persona
                n.der = rec(n.der, s.persona.codigo)
            return self.balancear(n)
        self.raiz = rec(self.raiz, codigo)
        self.cantidad -= 1

    def intervalo(self, minimo, maximo):
        self.pasos = 0
        def rec(n):
            if n:
                self.pasos += 1
                c = n.persona.codigo
                if c > minimo:
                    yield from rec(n.izq)
                if minimo <= c <= maximo:
                    yield n.persona
                if c < maximo:
                    yield from rec(n.der)
        if minimo <= maximo:
            yield from rec(self.raiz)

    def orden(self, descendente=False):
        def rec(n):
            if n:
                yield from rec(n.der if descendente else n.izq)
                yield n.persona
                yield from rec(n.izq if descendente else n.der)
        return rec(self.raiz)


class NodoTrie:
    __slots__ = ('letra', 'hijo', 'hermano', 'primero')
    def __init__(self, letra=''):
        self.letra = letra
        self.hijo = self.hermano = self.primero = None


class Trie:
    """Hijos enlazados; cada apellido completo tiene una lista de personas."""
    def __init__(self):
        self.raiz = NodoTrie()
        self.nodos = 1
        self.cantidad = self.pasos = 0

    def camino(self, clave, crear=False):
        n = self.raiz
        for letra in clave:
            h = n.hijo
            while h:
                self.pasos += 1
                if h.letra == letra:
                    break
                h = h.hermano
            if h is None:
                if not crear:
                    return None
                h = NodoTrie(letra)
                h.hermano = n.hijo
                n.hijo = h
                self.nodos += 1
            n = h
        return n

    def insertar(self, p):
        n = self.camino(p.clave, True)
        p.hoja = n
        p.anterior = None
        p.siguiente = n.primero
        if n.primero:
            n.primero.anterior = p
        n.primero = p
        self.cantidad += 1

    def eliminar(self, p):
        n = p.hoja
        if p.anterior:
            p.anterior.siguiente = p.siguiente
        else:
            n.primero = p.siguiente
        if p.siguiente:
            p.siguiente.anterior = p.anterior
        p.hoja = p.anterior = p.siguiente = None
        self.cantidad -= 1
        # Quitar ramas que ya no representan ningún apellido.
        def podar(n, i):
            if i < len(p.clave):
                h, ant = n.hijo, None
                while h and h.letra != p.clave[i]:
                    ant, h = h, h.hermano
                if h and podar(h, i + 1):
                    if ant:
                        ant.hermano = h.hermano
                    else:
                        n.hijo = h.hermano
                    self.nodos -= 1
            return n.primero is None and n.hijo is None
        if n.primero is None:
            podar(self.raiz, 0)

    def prefijo(self, texto):
        self.pasos = 0
        inicio = self.camino(normalizar(texto))
        def rec(n):
            self.pasos += 1
            p = n.primero
            while p:
                yield p
                p = p.siguiente
            h = n.hijo
            while h:
                yield from rec(h)
                h = h.hermano
        if inicio:
            yield from rec(inicio)


class Monticulo:
    """Montículo máximo binario; desempate por código menor."""
    def __init__(self):
        self.datos = []
        self.pasos = 0

    @staticmethod
    def clave(p):
        return p.puntaje, -p.codigo

    def mayor(self, a, b):
        self.pasos += 1
        return self.clave(a) > self.clave(b)

    def cambiar(self, i, j):
        a = self.datos
        a[i], a[j] = a[j], a[i]
        a[i].pos, a[j].pos = i, j

    def subir(self, i):
        # Comparar con el padre hasta recuperar el orden del heap.
        while i:
            padre = (i - 1) // 2
            if not self.mayor(self.datos[i], self.datos[padre]):
                break
            self.cambiar(i, padre)
            i = padre

    def bajar(self, i):
        # Comparar con el mayor de los dos hijos.
        a = self.datos
        while 2*i + 1 < len(a):
            j = 2*i + 1
            if j + 1 < len(a) and self.mayor(a[j+1], a[j]):
                j += 1
            if not self.mayor(a[j], a[i]):
                break
            self.cambiar(i, j)
            i = j

    def insertar(self, p):
        p.pos = len(self.datos)
        self.datos.append(p)
        self.subir(p.pos)

    def eliminar(self, p):
        i = p.pos
        ultimo = self.datos.pop()
        p.pos = -1
        if i < len(self.datos):
            self.datos[i] = ultimo
            ultimo.pos = i
            self.subir(i)
            self.bajar(ultimo.pos)

    def mejores(self, k):
        # Extracción temporal y reinserción: no se pierden registros.
        self.pasos = 0
        resultado = []
        for _ in range(min(max(0, k), len(self.datos))):
            p = self.datos[0]
            self.eliminar(p)
            resultado.append(p)
        for p in resultado:
            self.insertar(p)
        return resultado
