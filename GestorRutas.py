import networkx as nx

#intermediario algoritmo-servidor
#comprueba existencia estaciones
#obtiene camino: buscador.path()
#traduce camino a lo q necesita la web: linea de cada tramo, donde hay transpbordos, estaciones, coste..

class GestorRutas:

    def __init__(self, Buscador, lineas): 
        self.Buscador = Buscador
        self.lineas = lineas


# Temporal para las pruebas de Servidor.py, hay que implementarlos bien

    #tiene que listar las estaciones (sin repetir, por el tema de trasbordos)
    def estaciones(self):
        return ["SENDERO", "CENTRAL"]

    #calcula la ruta (hoy es un tipo datetime con fecha y hora de salida)
    #devuelve nombres de est., trasbordos y minutos

    def ruta(self, origen, destino, hoy):
        return {"ruta": ["SENDERO", "CENTRAL"], "transbordos": [], "minutos": 10}