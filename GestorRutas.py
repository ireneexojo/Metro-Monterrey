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
        lista = []
        for linea in self.lineas:
            for estacion in linea:
                if estacion not in lista:
                    lista.append(estacion)
        lista.sort()
        return lista

    #calcula la ruta (hoy es un tipo datetime con fecha y hora de salida)
    #devuelve nombres de est., trasbordos y minutos

    def ruta(self, origen, destino, hoy):
        todas = self.estaciones() # comprobamos que existan
        if origen not in todas:
            raise ValueError("La estación " + origen + "no existe")
        if destino not in todas:
            raise ValueError("La estación " + destino + "no existe")
        
        buscador = self.Buscador(); 
        buscador.crearGrafo(self.lineas, origen, hoy)
        camino = buscador.path(origen,destino)
        # camino.remove(("Inicio", "L0"))
        # camino.remove(("Fin", "L0"))
        minutos = buscador.getPeso(camino)
        ruta = []
        transbordos = []
        estacion_anterior = ""
        for nodo in camino: # si una estacion sale dos veces seguidas es que hay transbordo
            estacion = nodo[0]
            if estacion == estacion_anterior:
                transbordos.append(estacion)
            else:
                ruta.append(estacion)
            estacion_anterior = estacion

        # para poder devolverlo
        resultado = {}
        resultado["ruta"] = ruta
        resultado["transbordos"] = transbordos
        resultado["minutos"] = minutos
        return resultado
