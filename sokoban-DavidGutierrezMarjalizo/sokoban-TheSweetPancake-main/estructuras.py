import heapq
from decimal import Decimal, ROUND_HALF_UP

# *********************************************************************
# 
# Class Name: Pos
# Author/s name: David Gutierrez Marjalizo
# Release/Creation date: 21/11/2024
# Class version: 1.0
# Class description: Esta clase representa una posición con las coordenadas posY y posX.
# 
# *********************************************************************
class Pos:
    def __init__(self, posY, posX):
        self.posY = posY  # Posición en el eje Y
        self.posX = posX  # Posición en el eje X

    def __eq__(self, other):  # Método para comparar dos objetos Rumba
        return self.posX == other.posX and self.posY == other.posY


# *********************************************************************
# 
# Class Name: SUC
# Author/s name: David Gutierrez Marjalizo
# Release/Creation date: 21/11/2024
# Class version: 1.0
# Class description: Esta clase representa una acción con su dirección, el estado resultante y su costo asociado.
# 
# *********************************************************************
class SUC:
    def __init__(self, direc, nuevEstado, costo):
        self.direc = direc  # Dirección de la acción
        self.nuevEstado = nuevEstado  # Nuevo estado después de realizar la acción
        self.costo = costo  # Costo de realizar la acción

    def mostrar_informacion(self):
        print(f"[{self.direc},{self.nuevEstado},{self.costo}]")  # Muestra la información de la acción


# *********************************************************************
# 
# Class Name: State
# Author/s name: David Gutierrez Marjalizo
# Release/Creation date: 21/11/2024
# Class version: 1.0
# Class description: Esta clase representa el estado actual del entorno, incluyendo paredes, cajas, objetivos y la posición del jugador.
# 
# *********************************************************************
class State:
    def __init__(self, id: str, rows: int, columns: int, walls: list[tuple[int, int]], boxes: list[tuple[int, int]], targets: list[tuple[int, int]], player: tuple[int, int]):
        self.id = id  # ID único del estado
        self.rows = rows  # Número de filas en el entorno
        self.columns = columns  # Número de columnas en el entorno
        self.walls = walls  # Lista de paredes representadas por tuplas (fila, columna)
        self.boxes = boxes  # Lista de cajas representadas por tuplas (fila, columna)
        self.targets = targets  # Lista de objetivos representados por tuplas (fila, columna)
        self.player = player  # Posición del jugador representada por una tupla (fila, columna)
        
        # Ordenar las cajas para garantizar consistencia en su orden
        self.boxes.sort(key=lambda x: (x[0], x[1]))

    def __str__(self):
        
        return (
            f"ID: {self.id}\n"  # Imprime el ID
            f"Rows: {self.rows}\n"  # Imprime el número de filas
            f"Columns: {self.columns}\n"  # Imprime el número de columnas
            f"Walls: {str(self.walls).replace(' ', '')}\n"  # Imprime las paredes
            f"Targets: {str(self.targets).replace(' ', '')}\n"  # Imprime los objetivos
            f"Player: {str(self.player).replace(' ', '')}\n"  # Imprime la posición del jugador
            f"Boxes: {str(self.boxes).replace(' ', '')}"  # Imprime las cajas
        )


# *********************************************************************
# 
# Class Name: Nodo
# Author/s name: David Gutierrez Marjalizo
# Release/Creation date: 21/11/2024
# Class version: 1.0
# Class description: Esta clase representa un nodo en el árbol de búsqueda, con su estado, padre, acción y otros valores relevantes.
# 
# *********************************************************************
class Nodo:
    id_contador = 0  # Contador global para asignar IDs únicos

    def __init__(self, estado, padre=None, accion="NOTHING", profundidad=0, costo=0.0, heuristica=0.0, valor=0.0):
        self.id = Nodo.id_contador
        Nodo.id_contador += 1

        self.estado = estado
        self.padre = padre  # Guarda el nodo padre completo
        self.accion = accion
        self.profundidad = profundidad
        self.costo = costo
        self.heuristica = heuristica
        self.valor = valor

    def camino(self):
        # Genera el camino desde el nodo raíz hasta el nodo actual
        nodo_actual = self
        camino_nodos = []
        while nodo_actual:
            camino_nodos.append(nodo_actual)
            nodo_actual = nodo_actual.padre  # Accede al nodo padre completo
        return list(reversed(camino_nodos))

    def __str__(self):
    # Representación en cadena
        parent_id = self.padre.id if self.padre is not None else "None"  # Extrae solo el ID del padre para mostrarlo
    
        # Asegúrate de que los valores se formateen con dos decimales
        self.costo = Decimal(self.costo).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        self.heuristica = Decimal(self.heuristica).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        self.valor = Decimal(self.valor).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
        return f"{self.id},{self.estado.id},{parent_id},{self.accion},{self.profundidad},{self.costo:.2f},{self.heuristica:.2f},{self.valor:.2f}"


# *********************************************************************
# 
# Class Name: Frontera
# Author/s name: David Gutierrez Marjalizo
# Release/Creation date: 21/11/2024
# Class version: 1.0
# Class description: Esta clase representa la frontera en el algoritmo de búsqueda, gestionando los nodos a explorar.
# 
# *********************************************************************
class Frontera:

    def __init__(self):
        self.frontera = []  # Lista que almacena los nodos en la frontera
        heapq.heapify(self.frontera)  # Convierte la lista en un heap (montículo) para optimizar la extracción del nodo de menor valor

    def insertar(self, nodo: Nodo):
        heapq.heappush(self.frontera, (nodo.valor, nodo.id, nodo))  # Inserta el nodo en la frontera, priorizando por valor y luego por ID

    def extraer(self):
        if not self.vaciaSiNo():  # Si la frontera no está vacía
            nodo: Nodo = heapq.heappop(self.frontera)[2]  # Extrae el nodo con el menor valor
            return nodo
        else:
            return None  # Si la frontera está vacía, retorna None

    def vaciaSiNo(self):
        return len(self.frontera) == 0  # Devuelve True si la frontera está vacía, sino False
