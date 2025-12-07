import sys
from funcionesUtiles import generarID_ParteDeFase2, mapaTransEstado
from T2 import funcionObjetivo,sucesores
from estructuras import Pos,SUC,State
import T3
import itertools
import hashlib



#*********************************************************************
# 
# Function: compruebaFormato_Fase0
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Verifica si los argumentos pasados en la línea de comandos cumplen 
# con el formato esperado para ejecutar el programa. Si el formato es correcto,
# se llama a la función crearMapa_Fase1.
# 
# Calling arguments: Ninguno directamente. Usa los argumentos del sistema (sys.argv).
#   sys.argv[1]: Parámetro que indica el tipo de fase. Puede ser uno de los siguientes: 'T2S', 'T2T', 'T1'.
#   sys.argv[2]: Parámetro de la fase que puede ser '-l' o '-level' que indica la opción de nivel.
#   sys.argv[3]: Mapa de la fase proporcionado como un string.
#   sys.argv[4]: (Para T3 solamente) Parámetro adicional '-s' para indicar el algoritmo de búsqueda.
#   sys.argv[5]: Algoritmo de búsqueda para la fase T3.
#   sys.argv[6]: (Para T3 solamente) Parámetro adicional '-d' que especifica la profundidad de búsqueda.
#   sys.argv[7]: Profundidad para el algoritmo de búsqueda en T3.
# 
# Return value: Ninguno.
# 
# Exceptions: Si el formato de los argumentos no es correcto, se imprime "Error de formato".
# 
#*********************************************************************

def compruebaFormato_Fase0():
    # Verifica si los argumentos cumplen con el formato esperado para el caso T1, T2S o T2T
    if len(sys.argv) == 4 and (sys.argv[2] == '-l' or sys.argv[2] == '-level') and (sys.argv[1] in ['T2S', 'T2T', 'T1']):
        # Si los argumentos son correctos, se obtiene el mapa y el tipo de fase
        mapa = sys.argv[3]  # Mapa de la fase proporcionado como argumento
        tipo = sys.argv[1]  # Tipo de fase (T2S, T2T, T1)
        
        # Llama a la función para crear el mapa, pasando los parámetros
        crearMapa_Fase1(mapa, tipo, algoritmo_busqueda=None, profundidad=None)

    # Verifica el formato para el caso T3, que incluye parámetros adicionales
    elif len(sys.argv) == 8 and sys.argv[1] == 'T3' and sys.argv[2] == '-l' and sys.argv[4] == '-s' and sys.argv[5] in ['BFS','DFS','UC','GREEDY','A*'] and sys.argv[6] == '-d':
        # Si el formato es válido, obtiene el mapa, tipo de búsqueda y profundidad
        mapa = sys.argv[3]  # Mapa de la fase proporcionado como argumento
        tipo = sys.argv[1]  # Tipo de fase (T3)
        algoritmo_busqueda = sys.argv[5]  # Algoritmo de búsqueda (BFS, DFS, UC)
        profundidad = int(sys.argv[7])  # Convertimos el argumento de profundidad a entero
        
        # Llama a la función para crear el mapa con los parámetros específicos de T3
        crearMapa_Fase1(mapa, tipo, algoritmo_busqueda, profundidad)

    # Si el formato no es correcto, se imprime un mensaje de error
    else:
        print("Error de formato")  # Mensaje de error en caso de formato incorrecto


#*********************************************************************
# 
# Function: crearMapa_Fase1
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Procesa un mapa en formato string y lo convierte en una matriz de caracteres,
# además de imprimir el mapa y sus dimensiones.
# 
# Calling arguments:
#   mapa (str): Mapa en formato string con saltos de línea representando las filas.
#   tipo (str): Tipo de fase. Puede ser 'T1', 'T2S', 'T2T' o 'T3'. Define cómo se procesa el mapa.
#   algoritmo_busqueda (str, optional): Algoritmo de búsqueda para la fase T3. Default es None.
#   profundidad (int, optional): Profundidad máxima para la búsqueda en T3. Default es None.
# 
# Return value: Ninguno.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def crearMapa_Fase1(mapa, tipo, algoritmo_busqueda, profundidad):
    # Reemplaza los saltos de línea literales por saltos de línea reales
    mapa1 = mapa.replace("\\n", "\n")
    # Convierte el mapa en una lista donde cada fila sea un elemento
    vectorMapa = mapa1.split("\n")  
    
    # Encuentra el número máximo de columnas para asegurarse de que todas las filas tengan el mismo tamaño
    columnas = max(len(fila) for fila in vectorMapa)
    filas = len(vectorMapa)  # Cuenta el número de filas en el mapa
    
    # Crea una matriz vacía con las dimensiones correctas
    matrizMapa = [[None for _ in range(columnas)] for _ in range(filas)]
    
    # Rellena la matriz con los caracteres del mapa, asegurándose de alinear las filas
    for j in range(filas):  
        vector1 = list(vectorMapa[j].ljust(columnas))  # Rellenar con espacios para alinear las filas
        for i in range(len(vector1)):
            matrizMapa[j][i] = vector1[i]  # Asignar cada carácter a la matriz
    
    # Llama a la siguiente fase para ubicar los elementos en el mapa
    ubicarElementos_Fase2(mapa, matrizMapa, tipo, algoritmo_busqueda, profundidad)  


#*********************************************************************
# 
# Function: ubicarElementos_Fase2
# 
# Author: David Gutiérrez Marjalizo
# 
# Description: Ubica y clasifica los diferentes elementos del mapa (paredes, objetivos, 
# jugador y cajas) en sus respectivos vectores. También detecta errores en el mapa.
# 
# Calling arguments:
#   mapa (str): Mapa de la fase proporcionado como argumento.
#   matrizMapa (list): Matriz 2D que contiene el mapa en forma de lista de listas.
#   tipo (str): Tipo de fase. Puede ser 'T1', 'T2S', 'T2T', o 'T3'. Define el comportamiento del programa.
#   algoritmo_busqueda (str, optional): Algoritmo de búsqueda para la fase T3. Default es None.
#   profundidad (int, optional): Profundidad máxima para la búsqueda en T3. Default es None.
# 
# Return value: Ninguno.
# 
# Exceptions: Ninguna.
# 
#*********************************************************************
def ubicarElementos_Fase2(mapa, matrizMapa, tipo, algoritmo_busqueda, profundidad):
    
    # El control de errores está desactivado en este caso
    # Se comentan las líneas correspondientes a la detección de errores
    # controlErroresMapa(contadores, elementoExtrano)  # Control de errores en el mapa
    
    # Transforma el mapa en un estado con los elementos correspondientes
    estado = mapaTransEstado(matrizMapa)

    # Si el tipo de fase es 'T1', se imprime el estado
    if (tipo == 'T1'):
        print(estado)
    
    # Si el tipo es 'T2S', se calculan y muestran los sucesores del estado
    if tipo == 'T2S':
        ID, listaSucesores, listaEstados = sucesores(estado)  # Calcula los sucesores del estado

        print("ID:" + ID)  # Imprime el ID del estado

        # Muestra los sucesores generados
        for sucesor in listaSucesores:
            sucesor.mostrar_informacion()

    # Si el tipo es 'T2T', se evalúa la función objetivo para el estado
    if tipo == 'T2T':
        print(funcionObjetivo(estado))  # Muestra si el estado es el objetivo

    # Si el tipo es 'T3', se ejecuta la búsqueda con el algoritmo especificado
    if tipo == 'T3':
        resultado = T3.buscar(estado, algoritmo_busqueda, profundidad)
        if resultado:
            # Muestra el mapa y el resultado de la búsqueda
            print(mapa)
            print(resultado)

# El bloque de ejecución principal
if __name__ == "__main__":
    # Inicia el programa verificando el formato de los argumentos
    compruebaFormato_Fase0()  

