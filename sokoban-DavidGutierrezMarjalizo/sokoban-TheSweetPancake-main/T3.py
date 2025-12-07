from funcionesUtiles import generarID_ParteDeFase2
from estructuras import Pos,SUC,Nodo,Frontera,State
import T2
import itertools
import hashlib
import sys
from decimal import Decimal, ROUND_HALF_UP

#*********************************************************************
# 
# Function: calcularValor
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Calcula el valor de un nodo en función del tipo de 
#              algoritmo de búsqueda. El valor es utilizado 
#              para decidir el orden de exploración de los nodos en la frontera.
# 
# Calling arguments:
#   tipo (str): El tipo de algoritmo de búsqueda.
#   profundidad (int): La profundidad del nodo en el árbol de búsqueda.
#   costo (float): El costo acumulado hasta el nodo.
#   heuristica (float): Valor de la heurística, utilizado en algunos tipos de búsqueda.
# 
# Return value:
#   float: El valor calculado para el nodo, usado para la selección en la frontera.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def calcularValor(tipo, profundidad, costo, heuristica):
   
    if tipo == 'BFS':  # Para BFS, el valor es simplemente la profundidad
        return profundidad
    if tipo == 'DFS':  # Para DFS, el valor es inversamente proporcional a la profundidad
        num1 = 1/(profundidad + 1)
        # Se redondea el valor a 2 decimales
        #Decimal(num1).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return num1
    if tipo == 'UC':  # Para UC (Uniform Cost), el valor es el costo acumulado
        return costo
    if tipo == 'GREEDY':
        return heuristica
    if tipo == 'A*':
        valor = costo+heuristica
        return valor

#*********************************************************************
# 
# Function: Dmanhattan
# 
# Author: David Gutierrez Marjalizo
# 
# Description: Calcula una heurística basada en la distancia de Manhattan 
#              para un conjunto de cajas y objetivos en un entorno 2D, como 
#              un tablero de juego. La heurística se usa en algoritmos de búsqueda 
#              para estimar la cercanía de las cajas a sus objetivos.
# 
# Calling arguments:
#   cajas (list of tuples): Coordenadas (fila, columna) de las cajas en el tablero.
#   objetivos (list of tuples): Coordenadas (fila, columna) de los objetivos en el tablero.
# 
# Return value:
#   int: La suma de las distancias de Manhattan mínimas entre cada caja y su 
#        objetivo más cercano.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************

def Dmanhattan(cajas, objetivos):
    h_total = 0
    for cfila, ccolumna in cajas:
        dist_min = float('inf')  # Inicializamos con un valor muy grande
        for ofila, ocolumna in objetivos:
            dist = abs(cfila - ofila) + abs(ccolumna - ocolumna)
            dist_min = min(dist_min, dist)
        h_total += dist_min  # Sumar la distancia mínima para esta caja
    return h_total

#*********************************************************************
# 
# Function: buscar
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Realiza una búsqueda en el espacio de estados, dado un estado inicial,
#              tipo de búsqueda (BFS, DFS, UC, GREEDY, A*) y una profundidad máxima.
# 
# Calling arguments:
#   estado_inicial (State): El estado inicial desde el que se comienza la búsqueda.
#   tipo_busqueda (str): El tipo de búsqueda a utilizar (BFS, DFS, UC, GREEDY, A*).
#   profundidad_maxima (int): La profundidad máxima a la que se puede explorar.
# 
# Return value:
#   str o None: Si se encuentra una solución, retorna el camino reconstruido, 
#               de lo contrario, retorna None.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def buscar(estado_inicial, tipo_busqueda, profundidad_maxima):
    
    # Inicializar la frontera y el conjunto de nodos visitados
    frontera = Frontera()  # Frontera es una estructura que almacena los nodos por explorar
    visitados = set()  # Conjunto que mantiene un registro de los estados visitados
    nodo_solucion = None
    solucion_encontrada = False
    heurIni = 0.0

    # Si es una busqueda voraz o A* necesitamos que heurIni no sea 0
    if tipo_busqueda == 'GREEDY' or tipo_busqueda == 'A*':
        heurIni = Dmanhattan(estado_inicial.boxes,estado_inicial.targets)

    # Calcular el valor inicial según el tipo de búsqueda
    valor_inicial = calcularValor(tipo_busqueda, 0, 0, heurIni)
    
    # Crear el nodo inicial
    nodo_inicial = Nodo(estado_inicial, None, "NOTHING", 0, 0.0, heurIni, valor_inicial)
    # Insertar el nodo inicial en la frontera
    frontera.insertar(nodo_inicial)
    
    # Bucle principal de búsqueda
    while not frontera.vaciaSiNo() and not solucion_encontrada:
        # Extraer el nodo con el menor valor de la frontera
        nodo_actual = frontera.extraer()
    
        # Verificar si el nodo actual es la solución
        valor = T2.funcionObjetivo(nodo_actual.estado)  # Se evalúa el estado actual para comprobar si es el objetivo
        if valor == "TRUE":
            solucion_encontrada = True
            nodo_solucion = nodo_actual
        
        # Si no es la solución, expandir nodos hijos si no se ha alcanzado la profundidad máxima
        elif nodo_actual.profundidad < profundidad_maxima and nodo_actual.estado.id not in visitados:
            # Marcar el estado como visitado
            visitados.add(nodo_actual.estado.id)
            # Generar los sucesores del nodo actual
            ids, listaSuc, listaEstados = T2.sucesores(nodo_actual.estado)
            
            # Expandir los nodos hijos
            for i in range(len(listaSuc)):
                sucs = listaSuc[i]  # Obtener el sucesor
                direc, nuevaID, costo = sucs.direc, sucs.nuevEstado, sucs.costo
                
                # Obtener el estado correspondiente
                nuevoEstado = listaEstados[i]
                heur = 0.0
                if tipo_busqueda == 'GREEDY' or tipo_busqueda == 'A*':
                    heur = Dmanhattan(nuevoEstado.boxes,nuevoEstado.targets)
                    
                
                # Crear un nuevo nodo hijo
                nodoHijo = Nodo(
                    nuevoEstado,  # Nuevo estado generado
                    nodo_actual,  # Nodo actual como el nodo padre
                    direc,  # Dirección del movimiento
                    nodo_actual.profundidad + 1,  # Incrementar la profundidad
                    nodo_actual.costo + costo,  # Acumular el costo
                    heur,  # Heurística, no utilizada en este caso
                    calcularValor(tipo_busqueda, nodo_actual.profundidad + 1, nodo_actual.costo + costo, heur)  # Calcular el valor del nodo hijo
                )
            
                # Insertar el nodo hijo en la frontera
                frontera.insertar(nodoHijo)

    # Si se encuentra una solución, reconstruir el camino desde el nodo solución
    if solucion_encontrada:
        return reconstruir_camino(nodo_solucion)
    else:
        return None


#*********************************************************************
# 
# Function: reconstruir_camino
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Reconstruye el camino desde el nodo raíz hasta el nodo solución, 
#              siguiendo los nodos padres.
# 
# Calling arguments:
#   nodo_solucion (Nodo): El nodo solución desde el cual se reconstruye el camino.
# 
# Return value:
#   str: El camino reconstruido como una cadena de texto.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def reconstruir_camino(nodo_solucion):
    
    camino_nodos = nodo_solucion.camino()  # Obtener la secuencia de nodos desde la raíz hasta la solución
    salida = []

    # Añadir una representación en cadena de cada nodo en el camino
    for nodo in camino_nodos:
        salida.append(str(nodo))  # Usar la representación string definida en __str__ del nodo

    # Combinar todos los nodos del camino en una sola cadena, separada por saltos de línea
    return "\n".join(salida)
