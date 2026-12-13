import unittest
import random
import tempfile
from pathlib import Path
from sistema import Sistema, leer
from estructuras import Persona
from comparacion import mejores_lineal


def persona(c, apellido='García', puntaje=500):
    return Persona(c,'Ana',apellido,25,'Cusco',puntaje)


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.s = Sistema()
        for c,a,p in [(30,'García',800),(20,'Garay',900),(10,'Rojas',900),(40,'Garrido',1000),(50,'López',0)]:
            self.s.insertar(persona(c,a,p))

    def verificar(self):
        s = self.s
        def revisar(n, minimo, maximo):
            if not n: return 0
            self.assertTrue(minimo < n.persona.codigo < maximo)
            i = revisar(n.izq,minimo,n.persona.codigo)
            d = revisar(n.der,n.persona.codigo,maximo)
            self.assertEqual(n.altura,1+max(i,d))
            self.assertLessEqual(abs(i-d),1)
            return n.altura
        revisar(s.avl.raiz,float('-inf'),float('inf'))
        self.assertEqual(s.avl.cantidad,s.trie.cantidad)
        self.assertEqual(s.avl.cantidad,len(s.heap.datos))
        for i,p in enumerate(s.heap.datos):
            self.assertEqual(p.pos,i)
            self.assertIs(s.avl.buscar(p.codigo),p)
            if i: self.assertGreaterEqual(s.heap.clave(s.heap.datos[(i-1)//2]),s.heap.clave(p))
        self.assertCountEqual(list(s.avl.orden()),list(s.trie.prefijo('')))

    def test_busqueda(self):
        self.assertEqual(self.s.avl.buscar(30).codigo,30)
        self.assertIsNone(self.s.avl.buscar(99))

    def test_intervalo_y_orden(self):
        self.assertEqual([p.codigo for p in self.s.avl.intervalo(20,40)],[20,30,40])
        self.assertEqual([p.codigo for p in self.s.avl.orden(True)],[50,40,30,20,10])
        self.assertEqual(list(self.s.avl.intervalo(40,20)),[])

    def test_prefijo(self):
        self.assertCountEqual([p.codigo for p in self.s.trie.prefijo('GÁR')],[20,30,40])
        self.assertEqual(list(self.s.trie.prefijo('xyz')),[])

    def test_top(self):
        self.assertEqual([p.codigo for p in self.s.heap.mejores(3)],[40,10,20])
        self.assertEqual(self.s.heap.mejores(0),[])
        self.assertEqual(len(self.s.heap.mejores(20)),5)
        self.verificar()

    def test_duplicado(self):
        with self.assertRaises(ValueError): self.s.insertar(persona(30))
        self.verificar()

    def test_actualizar(self):
        self.assertTrue(self.s.actualizar(20,'Ana','Pérez',40,'Lima',1000))
        self.assertNotIn(20,[p.codigo for p in self.s.trie.prefijo('gar')])
        self.assertEqual(self.s.heap.mejores(1)[0].codigo,20)
        self.assertFalse(self.s.actualizar(99,'Ana','Pérez',40,'Lima',1000))
        self.verificar()

    def test_eliminar(self):
        for c in (30,10,50,20,40):
            self.assertTrue(self.s.eliminar(c)); self.verificar()
        self.assertFalse(self.s.eliminar(30))
        self.assertEqual(self.s.trie.nodos,1)

    def test_csv(self):
        with tempfile.TemporaryDirectory() as d:
            ruta=Path(d)/'datos.csv'; self.s.guardar(ruta)
            nuevo=Sistema(); nuevo.construir(leer(ruta))
            self.assertEqual([p.codigo for p in nuevo.avl.orden()],[10,20,30,40,50])

    def test_invalido(self):
        with self.assertRaises(ValueError): persona(0)
        with self.assertRaises(ValueError): persona(99,puntaje=1001)
        with self.assertRaises(ValueError): self.s.actualizar(20,'Ana','Pérez',40,'Lima',-1)
        self.verificar()

    def test_aleatorio(self):
        rng=random.Random(13); codigos=list(range(100,600)); rng.shuffle(codigos)
        for c in codigos: self.s.insertar(persona(c,'Garay' if c%2 else 'Rojas',rng.randrange(1001)))
        self.verificar()
        self.assertEqual(self.s.heap.mejores(30),mejores_lineal(list(self.s.avl.orden()),30))
        for c in codigos[:300]: self.s.eliminar(c)
        self.verificar()

    def test_rotaciones_cuatro_casos(self):
        for codigos in ((30,20,10),(10,20,30),(30,10,20),(10,30,20)):
            self.s = Sistema()
            for c in codigos:
                self.s.insertar(persona(c))
            self.assertEqual(self.s.avl.raiz.persona.codigo,20)
            self.verificar()

    def test_ordenes_insercion(self):
        for codigos in (range(1,501),range(500,0,-1)):
            self.s = Sistema()
            for c in codigos:
                self.s.insertar(persona(c,'Garay',c))
            self.verificar()
            self.assertLessEqual(self.s.avl.altura(self.s.avl.raiz),10)

    def test_csv_incorrecto(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d)/'datos.csv'
            ruta.write_text('codigo,nombres,apellidos,edad,ciudad,puntaje\n1,Ana,Garay,25,Cusco\n',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'línea 2'):
                leer(ruta)
            ruta.write_text('cabecera mala\n',encoding='utf-8')
            with self.assertRaises(ValueError):
                leer(ruta)

    def test_csv_duplicado(self):
        nuevo = Sistema()
        with self.assertRaisesRegex(ValueError,'duplicado'):
            nuevo.construir([persona(1),persona(1)])
        # Una carga fallida no reemplaza la sesión activa del menú.
        self.verificar()

    def test_datos_limite(self):
        for edad,puntaje in ((0,0),(120,1000)):
            self.s.insertar(Persona(100+edad,'Ana','Garay',edad,'Cusco',puntaje))
        for edad,puntaje in ((-1,500),(121,500),(20,1001)):
            with self.assertRaises(ValueError):
                Persona(999,'Ana','Garay',edad,'Cusco',puntaje)
        with self.assertRaises(ValueError):
            Persona(999,'','Garay',20,'Cusco',1)
        with self.assertRaises(ValueError):
            Persona(999,'Ana','a'*121,20,'Cusco',1)
        self.verificar()

    def test_trie_prefijo_de_otro(self):
        self.s = Sistema()
        self.s.insertar(persona(1,'Gar'))
        self.s.insertar(persona(2,'Garay'))
        self.s.eliminar(1)
        self.assertEqual([p.codigo for p in self.s.trie.prefijo('gar')],[2])
        self.s.eliminar(2)
        self.assertEqual(self.s.trie.nodos,1)
        self.verificar()

    def test_vacio(self):
        self.s = Sistema()
        self.assertIsNone(self.s.avl.buscar(1))
        self.assertEqual(list(self.s.avl.orden()),[])
        self.assertEqual(list(self.s.trie.prefijo('gar')),[])
        self.assertEqual(self.s.heap.mejores(10),[])
        self.assertFalse(self.s.eliminar(1))
        self.verificar()

if __name__=='__main__': unittest.main()
