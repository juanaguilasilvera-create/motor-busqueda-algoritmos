import argparse
import csv
import random
from pathlib import Path

NOMBRES = ['Juan Carlos','María Elena','Pedro Luis','Ana Lucía','José Manuel','Rosa','Diego','Lucía','Carmen','Luis','Valeria','Miguel','Andrea','Elena','Sofía','Pablo']
APELLIDOS = ['García','Garay','Garrido','Quispe','López','Mendoza','Rojas','Flores','Sánchez','Pérez','Huamán','Aguilar','Torres','Vargas','Chávez','Díaz','Castillo','Romero','Silva','Salazar','Ramos','Vega','Cruz','Campos','Medina','Paredes','Reyes','Morales','Soto','Rivera']
CIUDADES = ['Cusco','Lima','Andahuaylas','Abancay','Arequipa','Ayacucho','Puno','Tacna','Ica','Huancayo']

def generar(ruta, n, semilla=42):
    rng = random.Random(semilla)
    codigos = list(range(100001, 100001+n))
    rng.shuffle(codigos)
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    with open(ruta,'w',encoding='utf-8',newline='') as f:
        w = csv.writer(f)
        w.writerow(('codigo','nombres','apellidos','edad','ciudad','puntaje'))
        for c in codigos:
            w.writerow((c,rng.choice(NOMBRES),rng.choice(APELLIDOS)+' '+rng.choice(APELLIDOS),rng.randint(18,85),rng.choice(CIUDADES),rng.randint(0,1000)))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cantidad',type=int,default=1000000)
    p.add_argument('--archivo',default='datos/personas.csv')
    p.add_argument('--semilla',type=int,default=42)
    a = p.parse_args()
    if a.cantidad < 1:
        p.error('La cantidad debe ser positiva')
    generar(a.archivo,a.cantidad,a.semilla)
    print(f'{a.cantidad:,} registros guardados en {a.archivo}')
