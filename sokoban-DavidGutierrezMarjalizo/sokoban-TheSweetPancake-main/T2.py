from funcionesUtiles import generarID_ParteDeFase2
from estructuras import Pos,SUC,State

#*********************************************************************
# 
# Function: funcionObjetivo
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Compara las posiciones de las cajas y los objetivos en el mapa.
#              Devuelve "TRUE" si todas las cajas están sobre los objetivos, 
#              "FALSE" en caso contrario.
# 
# Calling arguments:
#   estadoInicial (State): El estado actual del mapa, que contiene la información 
#                          sobre las posiciones de las cajas y los objetivos.
# 
# Return value:
#   str: Devuelve "TRUE" si todas las cajas están sobre los objetivos, "FALSE" 
#        en caso contrario.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def funcionObjetivo(estado: State):
   
    # Obtener las posiciones de los objetivos y las cajas desde el estado
    vectorObjetivos = estado.targets  # Posiciones de los objetivos
    vectorCajas = estado.boxes  # Posiciones de las cajas

    # Convertir las listas de posiciones a conjuntos para realizar la comparación
    conjuntoObjetivos = set(vectorObjetivos)
    conjuntoCajas = set(vectorCajas)

    # Verificar si todas las posiciones de las cajas están en las posiciones de los objetivos
    if conjuntoCajas.issubset(conjuntoObjetivos):
        valor = "TRUE"
    else:
        valor = "FALSE"

    return valor


#*********************************************************************
# 
# Function: sucesores
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Genera los posibles estados sucesores moviendo al jugador y las cajas,
#              verificando las direcciones de movimiento y asegurando que no choquen 
#              con paredes o se salgan del mapa.
# 
# Calling arguments:
#   estado (State): El estado actual del mapa, que contiene la información sobre 
#                   las posiciones del jugador, las cajas, los objetivos y las paredes.
# 
# Return value:
#   tuple: Retorna el ID del estado original, una lista de sucesores generados 
#          (acciones posibles) y una lista de nuevos estados generados.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def sucesores(estado: State):
    
    # Direcciones de movimiento: arriba, abajo, izquierda, derecha
    direcciones = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    dirText = ['u', 'r', 'd', 'l']  # Letras: 'u' (up), 'd' (down), 'l' (left), 'r' (right)

    # Obtener las dimensiones del mapa
    filas = estado.rows  # Número de filas
    columnas = estado.columns  # Número de columnas

    # Posición inicial del jugador
    jug_x, jug_y = estado.player

    # Listas para almacenar los sucesores generados y los nuevos estados
    listaSucesores = []
    listaEstados = []

    # Recorrer todas las direcciones posibles para mover al jugador
    for i, (dx, dy) in enumerate(direcciones):
        direc = None
        nuevo_estado = State(
            id=estado.id,  # Mantener el ID del estado original (se recalculará al final)
            rows=estado.rows,
            columns=estado.columns,
            walls=estado.walls,
            boxes=estado.boxes.copy(),  # Copiar la lista de cajas
            targets=estado.targets,
            player=estado.player
        )

        # Nueva posición del jugador tras el movimiento
        nueva_x, nueva_y = jug_x + dx, jug_y + dy

        # Verificar si el jugador puede moverse dentro de los límites del mapa
        if 0 <= nueva_x < filas and 0 <= nueva_y < columnas:
            if (nueva_x, nueva_y) not in estado.walls:  # Verificar que no sea una pared
                # Si el jugador se mueve a una casilla libre (no es una caja)
                if (nueva_x, nueva_y) not in estado.boxes:
                    nuevo_estado.player = (nueva_x, nueva_y)
                    direc = dirText[i]  # Registrar la dirección del movimiento
                # Si el jugador mueve una caja a una casilla libre
                elif (nueva_x + dx, nueva_y + dy) not in estado.walls:
                    if (nueva_x + dx, nueva_y + dy) not in estado.boxes:
                        nuevo_estado.player = (nueva_x, nueva_y)
                        nuevo_estado.boxes.remove((nueva_x, nueva_y))  # Mover la caja
                        nuevo_estado.boxes.append((nueva_x + dx, nueva_y + dy))
                        direc = dirText[i].upper()  # Usar mayúsculas para indicar movimiento de caja

                if direc:
                    # Ordenar las cajas para mantener la consistencia en los IDs
                    nuevo_estado.boxes.sort()

                    # Generar un nuevo ID basado en el estado actualizado
                    nuevo_ID = generarID_ParteDeFase2([nuevo_estado.player], nuevo_estado.boxes)

                    # Actualizar el ID del nuevo estado
                    nuevo_estado.id = nuevo_ID

                    # Agregar el sucesor a la lista de sucesores y el nuevo estado a la lista de estados
                    listaSucesores.append(SUC(direc, nuevo_ID, 1))
                    listaEstados.append(nuevo_estado)

    # Retornar el ID del estado original, la lista de sucesores generados y la lista de nuevos estados
    return estado.id, listaSucesores, listaEstados

