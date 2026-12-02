import networkx as nx

#intermediario algoritmo-servidor
#comprueba existencia estaciones
#obtiene camino: buscador.path()
#traduce camino a lo q necesita la web: linea de cada tramo, donde hay transpbordos, estaciones, coste..

class GestorRutas:

    def __init__(self, Buscador, lineas): 
        self.Buscador = Buscador
        self.lineas = lineas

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

    def ruta(self, origen, destino, hoy, precipitaciones, accesibilidad=False):
        todas = self.estaciones() # comprobamos que existan
        if origen not in todas:
            raise ValueError("La estación " + origen + " no existe")
        if destino not in todas:
            raise ValueError("La estación " + destino + " no existe")
        avisos = []
        buscador = self.Buscador(); 
        try: 
            buscador.crearGrafo(self.lineas, origen, hoy, precipitaciones, accesibilidad=accesibilidad, salida=avisos)
        except Exception as e: # Buscador avisa de que el metro esta cerrado con una Exception
            if type(e) != Exception:
                raise
            raise ValueError(str(e))  # Esas las pasamos a ValueError para que el servidor las enseñe en la web.

        if origen in buscador.estacionesCerradas:
            raise ValueError("La estación " + origen + " está cerrada por las lluvias torrenciales")
        if destino in buscador.estacionesCerradas:
            raise ValueError("La estación " + destino + " está cerrada por las lluvias torrenciales")

        #en el caso de que el cierre e estaciones deje sin camino dos estaciones abieras
        try:
            camino = buscador.path(origen,destino)
        except nx.NetworkXNoPath:
            if len(buscador.estacionesCerradas) > 0:
                raise ValueError("No hay camino entre " + origen + " y " + destino + " porque hay estaciones cerradas debido a las lluvias torrenciales")
            raise
        if camino is None:
            raise ValueError("No se ha podido calcular la ruta entre " + origen + " y " + destino)

        minutos = buscador.getPeso(camino)
        ruta = []
        transbordos = []
        estacion_anterior = ""
        linea_anterior = ""
        for nodo in camino: 
            estacion = nodo[0]
            linea = nodo[1]
            if estacion == estacion_anterior:
                transbordos.append(estacion)
            elif linea.startswith("transmetro") and linea == linea_anterior:
                ruta.append(estacion + " (transmetro)") #mostramos la etiqueta en la ruta 
            else:
                ruta.append(estacion)
            estacion_anterior = estacion
            linea_anterior = linea

        # para poder devolverlo
        resultado = {}
        resultado["ruta"] = ruta
        resultado["transbordos"] = transbordos
        resultado["minutos"] = minutos
        resultado["lluvia"] = buscador.lluvias(precipitaciones)
        resultado["avisos"] = avisos
        return resultado
