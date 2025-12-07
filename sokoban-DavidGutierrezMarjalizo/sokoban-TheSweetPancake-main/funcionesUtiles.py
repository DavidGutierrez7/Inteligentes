import hashlib
from estructuras import Pos,State

#*********************************************************************
# 
# Function: mapaTransEstado
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Convierte una matriz de mapa en un objeto de la clase State,
#              identificando las posiciones del jugador, las cajas, los objetivos 
#              y las paredes dentro del mapa.
# 
# Calling arguments:
#   matrizMapa (List[List[str]]): El mapa del juego representado como una matriz 2D 
#                                 donde cada elemento es un carácter que indica 
#                                 un tipo de objeto (pared, objetivo, jugador, caja, etc.).
# 
# Return value: State, Un objeto de la clase State que contiene las posiciones del 
#               jugador, las cajas, los objetivos, y las paredes del mapa.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def mapaTransEstado(matrizMapa):
    
    # Inicializar vectores para almacenar las posiciones de los elementos
    vectorParedes = []  # Lista para las posiciones de las paredes
    vectorObjetivos = []  # Lista para las posiciones de los objetivos
    vectorJugador = []  # Lista para la posición del jugador
    vectorCajas = []  # Lista para las posiciones de las cajas

    # Inicializar contadores y verificadores
    contadores = [0] * 3  # Contadores de jugadores, objetivos y cajas
    elementoExtrano = False  # Bandera que indica si se encuentra un elemento no esperado

    # Dimensiones del mapa
    filas = len(matrizMapa)  # Número de filas en la matriz del mapa
    columnas = len(matrizMapa[0]) if filas > 0 else 0  # Número de columnas del mapa (se asume que todas las filas tienen la misma longitud)

    # Recorrer la matriz del mapa
    for j in range(filas):  # Bucle exterior para recorrer las filas
        for i in range(columnas):  # Bucle interior para recorrer cada elemento de la fila
            elemento = matrizMapa[j][i]  # Obtener el elemento en la posición (j, i)

            # Verificar que el elemento es uno de los caracteres esperados
            if elemento not in ['#', '.', '@', '$', ' ', '\n', '+', '*']:
                elementoExtrano = True  # Si el elemento no es válido, marcarlo como extraño

            # Clasificar el elemento según su tipo y agregar su posición al vector correspondiente
            if elemento == '#':
                vectorParedes.append((j, i))  # Agregar la posición de una pared
            elif elemento == '.':
                vectorObjetivos.append((j, i))  # Agregar la posición de un objetivo
                contadores[1] += 1  # Incrementar el contador de objetivos
            elif elemento == '@':
                vectorJugador.append((j, i))  # Agregar la posición del jugador
                contadores[0] += 1  # Incrementar el contador de jugadores
            elif elemento == '$':
                vectorCajas.append((j, i))  # Agregar la posición de una caja
                contadores[2] += 1  # Incrementar el contador de cajas
            elif elemento == '+':
                vectorJugador.append((j, i))  # Agregar la posición del jugador
                vectorObjetivos.append((j, i))  # Agregar la posición del objetivo
                contadores[0] += 1  # Incrementar el contador de jugadores
                contadores[1] += 1  # Incrementar el contador de objetivos
            elif elemento == '*':
                vectorCajas.append((j, i))  # Agregar la posición de una caja
                vectorObjetivos.append((j, i))  # Agregar la posición del objetivo
                contadores[1] += 1  # Incrementar el contador de objetivos
                contadores[2] += 1  # Incrementar el contador de cajas

    # Generar un identificador único (ID) para el estado utilizando la función generarID_ParteDeFase2
    ID = generarID_ParteDeFase2(vectorJugador, vectorCajas)  # ID generado a partir de la posición del jugador y las cajas

    # Crear el objeto 'State' con la información extraída del mapa
    estado = State(
        id=ID,  # ID único generado
        rows=filas,  # Número de filas del mapa
        columns=columnas,  # Número de columnas del mapa
        walls=vectorParedes,  # Posiciones de las paredes
        boxes=vectorCajas,  # Posiciones de las cajas
        targets=vectorObjetivos,  # Posiciones de los objetivos
        player=vectorJugador[0] if vectorJugador else (0, 0)  # Posición del jugador, si no existe se asigna (0, 0)
    )

    # Retornar el estado generado
    return estado


#*********************************************************************
# 
# Function: generarID_ParteDeFase2
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Genera un identificador único encriptado (MD5) que representa el 
# estado del jugador y las cajas en el mapa.
# 
# Calling arguments:
#   vectorJugador (list): Lista con la posición del jugador.
#   vectorCajas (list): Lista con las posiciones de las cajas.
# 
# Return value: str, El ID generado en formato de cadena hexadecimal en mayúsculas.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def generarID_ParteDeFase2(vectorJugador, vectorCajas,incluirDetalles=False):
    posJugador = vectorJugador[0]  # Obtiene la posición del jugador
    cadena = str(posJugador).replace(" ", "") + str(vectorCajas).replace(" ", "")
    hash_md5 = hashlib.md5(cadena.encode('utf-8')).hexdigest()  # Crear el hash MD5 a partir de la cadena
    if incluirDetalles:
        return hash_md5.upper(), vectorJugador, vectorCajas
    return hash_md5.upper()


#*********************************************************************
# 
# Function: cierraMapa
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Cierra áreas en el mapa identificando zonas de paredes y
#              asegurándose de que áreas accesibles sean rodeadas por paredes 
#              adicionales para formar un cierre.
# 
# Calling arguments:
#   matrizMapa (list): Matriz 2D que representa el estado actual del mapa.
# 
# Return value: Ninguno.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def cierraMapa(matrizMapa):
    filas = len(matrizMapa)
    columnas = len(matrizMapa[0])
    vectorValdosasrRecorrido = []  # Almacena posiciones ya visitadas
    vectorValdosasPared = []  # Almacena posiciones de paredes en el mapa

    # Identifica todas las paredes en el mapa y las almacena en vectorValdosasPared
    for j in range(filas):  
        for i in range(columnas):  
            elemento = matrizMapa[j][i]  
            if elemento == '#':
                vectorValdosasPared.append(("No", j, i))  # Agregar posición de la pared
                
    listaVisitados = []
    # Llama a la función sigue2 para recorrer el mapa y marcar posiciones visitadas
    listadoFinal = sigue2(vectorValdosasPared, vectorValdosasPared[0], matrizMapa, len(vectorValdosasPared), 0, listaVisitados)

    # Define las direcciones de exploración en pasos grandes y pequeños para cierre de áreas
    direcciones1 = [(0, 2), (2, 0), (0, -2), (-2, 0)]
    direcciones2 = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    # Verifica la última posición en el recorrido
    ult = listadoFinal[-1]
    for dx, dy in direcciones1:
        nueva_pos = (ult[0], ult[1] + dx, ult[2] + dy)
        
        # Si la nueva posición está en listadoFinal, intenta cerrar áreas alrededor
        if nueva_pos in listadoFinal:
            for dx2, dy2 in direcciones2:
                nueva_pos2 = (ult[0], ult[1] + dx2, ult[2] + dy2)
                
                # Si la posición está dentro de límites y no ha sido visitada, la cierra con una pared
                if nueva_pos2 not in listadoFinal and nueva_pos2[1] <= filas - 1 and nueva_pos2[2] <= columnas - 1:
                    if matrizMapa[nueva_pos2[1]][nueva_pos2[2]] != "":
                        matrizMapa[nueva_pos2[1]][nueva_pos2[2]] = "#"

#*********************************************************************
# 
# Function: sigue2
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Realiza una búsqueda recursiva para marcar posiciones en el mapa
#              y registrar zonas de paredes. Almacena posiciones visitadas.
# 
# Calling arguments:
#   pisado (list): Lista con posiciones iniciales de paredes sin marcar.
#   pos (tuple): Posición inicial para comenzar el recorrido.
#   mapa (list): Matriz 2D que representa el estado actual del mapa.
#   iteraciones (int): Número máximo de iteraciones permitidas.
#   comienzo (int): Número actual de iteraciones.
#   listaVisit (list): Lista que almacena las posiciones visitadas en el mapa.
# 
# Return value:
#   listaVisit (list): Lista de posiciones visitadas en el recorrido.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def sigue2(pisado, pos, mapa, iteraciones, comienzo, listaVisit):
    # Añadir la posición actual a la lista de visitados
    listaVisit.append(pos)

    # Marcar la posición actual como pisada si está en la lista de paredes
    if pos in pisado:
        pisado[pisado.index(pos)] = ("Si", pos[1], pos[2])

    # Detener la recursión si se excede el número de iteraciones
    if comienzo > iteraciones:
        return listaVisit

    # Direcciones de movimiento posibles
    direcciones = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    for dx, dy in direcciones:
        nueva_pos = (pos[0], pos[1] + dx, pos[2] + dy)
        
        # Comprueba que la posición esté dentro de los límites y sea transitable
        if (0 <= nueva_pos[1] < len(mapa) and 0 <= nueva_pos[2] < len(mapa[0]) and 
            mapa[nueva_pos[1]][nueva_pos[2]] == "#" and ("No", nueva_pos[1], nueva_pos[2]) in pisado):
            pisado[pisado.index(("No", nueva_pos[1], nueva_pos[2]))] = ("Si", nueva_pos[1], nueva_pos[2])
            sigue(pisado, nueva_pos, mapa, iteraciones, comienzo + 1, listaVisit)

    return listaVisit

#*********************************************************************
# 
# Function: sigue
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Función auxiliar que realiza un recorrido a partir de una posición
#              dada, marcando posiciones visitadas y avanzando a posiciones adyacentes
#              dentro de límites y paredes.
# 
# Calling arguments:
#   pisado (list): Lista de posiciones iniciales de paredes sin marcar.
#   pos (tuple): Posición inicial para comenzar el recorrido.
#   mapa (list): Matriz 2D que representa el estado actual del mapa.
#   iteraciones (int): Número máximo de iteraciones permitidas.
#   comienzo (int): Número actual de iteraciones.
#   listaVisit (list): Lista que almacena las posiciones visitadas en el mapa.
# 
# Return value:
#   listaVisit (list): Lista de posiciones visitadas en el recorrido.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def sigue(pisado, pos, mapa, iteraciones, comienzo, listaVisit):
    cuenta = 0
    listaVisit.append(pos)  # Agregar la posición actual a la lista de visitados

    posicion = listaVisit[-1]  # Recupera la última posición visitada

    # Marca la posición actual como pisada en la lista de paredes
    for pisa in pisado:
        if pisa == pos:
            pisado[cuenta] = ("Si", pos[1], pos[2])

    # Continuar mientras no se exceda el número de iteraciones
    if comienzo <= iteraciones:
        # Intentar moverse hacia la derecha si es transitable
        if ("No", pos[1], pos[2] + 1) in pisado and mapa[pos[1]][pos[2] + 1] == "#":
            posicion = ("Si", pos[1], pos[2] + 1)
            comienzo += 1
            sigue(pisado, posicion, mapa, iteraciones, comienzo, listaVisit)

        # Intentar moverse hacia abajo si es transitable
        if ("No", pos[1] + 1, pos[2]) in pisado and mapa[pos[1] + 1][pos[2]] == "#":
            posicion = ("Si", pos[1] + 1, pos[2])
            comienzo += 1
            sigue(pisado, posicion, mapa, iteraciones, comienzo, listaVisit)

    return listaVisit


#*********************************************************************
# 
# Function: controlErroresMapa
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Verifica si existen errores en el mapa, como caracteres 
# no permitidos o discrepancias en el número de jugadores y cajas/objetivos.
# 
# Calling arguments:
#   contadores (list): Lista con los contadores de jugadores, cajas y objetivos.
#   elementoExtrano (bool): Indica si se encontró un elemento extraño en el mapa.
# 
# Return value: Ninguno.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def controlErroresMapa(contadores, elementoExtrano):
    if elementoExtrano:
        print("\nEn este mapa se encuentran caracteres que no son los establecidos, por favor, utilice otro mapa\n")
    #else:
    #    print("\nTodos los caracteres son los establecidos para empezar el juego\n")

    if contadores[0] != 1:
        print("Número de jugadores para empezar la partida inadecuado, debe de haber 1\n")
    #else:
    #    print("Número de jugadores adecuado\n")

    if contadores[1] != contadores[2]:
        print("El número de cajas y objetivos debe de ser el mismo, por favor, utilice otro mapa\n")
    #else:
    #    print("Número de cajas y objetivos correcto\n")

#*********************************************************************
# 
# Function: rumba
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Implementa la lógica de movimiento para el objeto Rumba a través de la matriz,
# buscando posibles salidas y en ellas, poniendo muros para que el mapa sea jugable.
# 
# Calling arguments:
#   matrizMapa (list): Matriz 2D que representa el mapa a explorar.
# 
# Return value: Ninguno.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def rumba(matrizMapa):
    #columnas = max(len(fila) for fila in vectorMapa)
    #filas = len(vectorMapa)  # Contar filas correctamente
    filas = len(matrizMapa)
    columnas = len(matrizMapa[0])
    direcciones = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Direcciones de movimiento: arriba, abajo, izquierda, derecha
    atascado = False  # Indica si la Rumba está atascada

    i = 1
    while matrizMapa[i][1] == '#':  # Encuentra la primera posición válida para comenzar
        i += 1

    vectorValdosasAux = []  # Posiciones pendientes por explorar
    vectorValdosasVisitadas = []  # Posiciones ya visitadas
    vectorValdosasAux.append(Pos(i, 1))  # Agregar la posición inicial
    vectorValdosasVisitadas.append(Pos(i, 1))  # Marcar la posición inicial como visitada

    while not atascado:
        if len(vectorValdosasAux) == 0:  # Verifica si hay más posiciones por explorar
            atascado = True
            break

        x = vectorValdosasAux[-1].posX  # Obtener la posición X actual
        y = vectorValdosasAux[-1].posY  # Obtener la posición Y actual

        movimiento_encontrado = False  # Indica si se encontró un movimiento válido
        for dx, dy in direcciones:  # Intentamos movernos en cada dirección
            nueva_posicion = Pos(x + dx, y + dy)

            if 0 <= x + dx < filas and 0 <= y + dy < columnas:  # Verifica los límites
                if nueva_posicion not in vectorValdosasVisitadas and matrizMapa[x + dx][y + dy] != '#':
                    if x + dx == 0 or y + dy == 0 or x + dx == filas - 1 or y + dy == columnas - 1:
                        matrizMapa[x + dx][y + dy] = '#'  # Cierra el borde si encuentra una salida
                        vectorValdosasAux.clear()  # Limpia la lista
                        vectorValdosasVisitadas.clear()  # Limpia las posiciones visitadas
                        vectorValdosasAux.append(Pos(i, 1))  # Reiniciar en una nueva posición
                        vectorValdosasVisitadas.append(Pos(i, 1))  # Marcar como visitada
                        movimiento_encontrado = True
                        break
                    else:
                        vectorValdosasAux.append(Pos(x + dx, y + dy))  # Agregar nueva posición a explorar
                        vectorValdosasVisitadas.append(Pos(x + dx, y + dy))  # Marcar nueva posición como visitada
                        movimiento_encontrado = True

        if not movimiento_encontrado:
            vectorValdosasAux.pop()  # Si no se encontró ningún movimiento válido, marcamos como atascado