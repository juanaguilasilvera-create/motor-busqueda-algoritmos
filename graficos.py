from pathlib import Path
import csv, statistics, argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

parser=argparse.ArgumentParser()
parser.add_argument('--salida',default='resultados')
args=parser.parse_args()
res=Path(args.salida)
with (res/'mediciones.csv').open(encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
ns=[]
for r in rows:
    n=int(r['n'])
    if n not in ns: ns.append(n)
def vals(n,op,field='segundos',orden='aleatorio'):
    return [float(r[field]) for r in rows if int(r['n'])==n and r['operacion']==op and r['orden']==orden and r[field]]
def med(n,op,field='segundos',orden='aleatorio'):
    x=vals(n,op,field,orden); return statistics.median(x) if x else None
def fmt(n,op,factor=1,dec=3,field='segundos',orden='aleatorio'):
    x=med(n,op,field,orden); return f'{x*factor:.{dec}f}' if x is not None else 'Pend.'
def num(n): return f'{n:,}'.replace(',',' ')

# Figuras reproducibles de las mediciones efectivamente completadas.
for archivo,titulo,ops,ylabel in [('construccion.png','Construcción de índices',['AVL construir','Trie construir','Heap construir'],'Segundos'),('consultas.png','Búsqueda exacta de un código existente',['AVL existente','Lineal existente'],'Microsegundos'),('top10.png','Diez mejores puntajes',['Heap top10','Merge top10'],'Segundos'),('intervalos.png','Búsqueda por intervalo',['AVL intervalo','Lineal intervalo'],'Microsegundos'),('prefijos.png','Búsqueda por prefijos',['Trie prefijo','Lineal prefijo'],'Microsegundos'),('ausentes.png','Búsqueda de código ausente',['AVL ausente','Lineal ausente'],'Microsegundos'),('modificaciones.png','Modificaciones del sistema',['Sistema insertar','Sistema actualizar','Sistema eliminar'],'Microsegundos')]:
    fig,ax=plt.subplots(figsize=(7.2,3.0)); ax.set_title(titulo)
    for op in ops:
        x=[n for n in ns if med(n,op) is not None]; y=[med(n,op)*(1e6 if ylabel=='Microsegundos' else 1) for n in x]
        ax.plot(x,y,marker='o',label=op)
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('Registros (escala logarítmica)'); ax.set_ylabel(ylabel+' (log)'); ax.grid(True,alpha=.25); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(res/archivo,dpi=180); plt.close(fig)

# Ejemplos internos de las tres estructuras.
fig, axes = plt.subplots(1,3,figsize=(8.3,2.1))
def nodo(ax,x,y,t):
    ax.text(x,y,t,ha='center',va='center',fontsize=10,bbox=dict(boxstyle='round,pad=.22',fc='white',ec='black'))
def linea(ax,a,b): ax.plot([a[0],b[0]],[a[1],b[1]],color='black',lw=.9,zorder=0)
for ax in axes: ax.set(xlim=(0,1),ylim=(0,1)); ax.axis('off')
ax=axes[0]; ax.set_title('AVL: códigos',fontsize=11)
for x,y,t in [(.5,.72,'20'),(.22,.3,'10'),(.78,.3,'30')]: nodo(ax,x,y,t)
for b in [(.22,.3),(.78,.3)]: linea(ax,(.5,.72),b)
ax=axes[1]; ax.set_title('Trie: gar',fontsize=11)
for x,y,t in [(.5,.91,'g'),(.5,.72,'a'),(.5,.53,'r'),(.23,.28,'c…'),(.77,.28,'a…')]: nodo(ax,x,y,t)
for a,b in [((.5,.91),(.5,.72)),((.5,.72),(.5,.53)),((.5,.53),(.23,.28)),((.5,.53),(.77,.28))]: linea(ax,a,b)
ax=axes[2]; ax.set_title('Heap: puntajes',fontsize=11)
for x,y,t in [(.5,.72,'900'),(.22,.3,'800'),(.78,.3,'760')]: nodo(ax,x,y,t)
for b in [(.22,.3),(.78,.3)]: linea(ax,(.5,.72),b)
fig.tight_layout(); fig.savefig(res/'estructuras.png',dpi=180); plt.close(fig)

# Diagrama gráfico propio, sin datos simulados.
fig,ax=plt.subplots(figsize=(7.5,2.6)); ax.axis('off');
for x,y,t in [(0.12,.75,'Archivo CSV'),(.5,.75,'Sistema / Persona'),(.18,.23,'AVL\nCódigo'),(.5,.23,'Trie\nApellidos'),(.82,.23,'Montículo\nPuntaje')]:
    ax.text(x,y,t,ha='center',va='center',fontsize=11,bbox=dict(boxstyle='round,pad=.5',fc='white',ec='black'))
for a,b in [((.23,.75),(.37,.75)),((.45,.63),(.22,.35)),((.5,.63),(.5,.35)),((.55,.63),(.78,.35))]: ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color='black'))
fig.tight_layout(); fig.savefig(res/'arquitectura.png',dpi=180); plt.close(fig)


# Efecto del orden de inserción (tres estructuras, tres órdenes).
for indice in ('AVL','Trie','Heap'):
    fig,ax=plt.subplots(figsize=(7.2,3.5))
    for orden in ('aleatorio','ascendente','descendente'):
        x=[n for n in ns if med(n,indice+' construir',orden=orden) is not None]
        ax.plot(x,[med(n,indice+' construir',orden=orden) for n in x],marker='o',label=orden)
    ax.set(xscale='log',yscale='log',xlabel='Registros',ylabel='Segundos',title=indice+': construcción por orden')
    ax.legend(); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(res/(indice.lower()+'_orden.png'),dpi=180); plt.close(fig)
fig,ax=plt.subplots(figsize=(7.2,3.5))
for op in ('AVL construir','Trie construir','Heap construir'):
    x=[n for n in ns if med(n,op,field='rss_despues') is not None]
    ax.plot(x,[med(n,op,field='rss_despues')/1024**2 for n in x],marker='o',label=op)
ax.set(xscale='log',xlabel='Registros',ylabel='RSS del proceso (MiB)',title='Memoria residente después de cada fase (acumulada)')
ax.legend(); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(res/'memoria.png',dpi=180); plt.close(fig)
print('Gráficos guardados en',res)

# Resumen para el informe: mediana por volumen, orden y operación.
grupos=[]
for r in rows:
    g=(int(r['n']),r['orden'],r['operacion'])
    if g not in grupos: grupos.append(g)
with (res/'resumen.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f)
    w.writerow(('n','orden','operacion','repeticiones','mediana_segundos','mediana_pasos','mediana_cantidad','mediana_bytes_estimados','mediana_rss_antes','mediana_rss_despues','mediana_rotaciones'))
    for n,o,op in grupos:
        campos=['segundos','pasos','cantidad','bytes','rss_antes','rss_despues','rotaciones']
        w.writerow([n,o,op,len(vals(n,op,orden=o))]+[med(n,op,field=c,orden=o) for c in campos])
print('Resumen guardado en',res/'resumen.csv')
