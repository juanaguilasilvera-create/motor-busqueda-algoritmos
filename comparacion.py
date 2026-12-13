"""Métodos convencionales: recorrido lineal, prefijo y Merge Sort propio."""
from estructuras import normalizar, Monticulo


def buscar_lineal(personas, codigo):
    for p in personas:
        if p.codigo == codigo:
            return p
    return None


def prefijo_lineal(personas, prefijo):
    prefijo = normalizar(prefijo)
    return [p for p in personas if p.clave.startswith(prefijo)]


def merge_sort(a):
    if len(a) < 2:
        return
    m = len(a)//2
    izq, der = a[:m], a[m:]
    merge_sort(izq)
    merge_sort(der)
    i = j = 0
    while i+j < len(a):
        if j == len(der) or (i < len(izq) and Monticulo.clave(izq[i]) >= Monticulo.clave(der[j])):
            a[i+j] = izq[i]
            i += 1
        else:
            a[i+j] = der[j]
            j += 1


def mejores_lineal(personas,k):
    copia = personas[:]
    merge_sort(copia)
    return copia[:k]
