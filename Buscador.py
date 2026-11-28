import networkx as nx
import matplotlib.pyplot as plt
import requests
from geopy.distance import geodesic
from datetime import datetime
from zoneinfo import ZoneInfo
class Buscador:

    def __init__(self):
        # utilizamos un digrafo para poder utilizar las frecuencias correctas en los transbordos
        # según la dirección de la línea: L1 -> L3 != L3 -> L1, ya que frecuencia(L1) != frecuencia(L3)
        self.G = nx.DiGraph()
        self.estaciones = {}
        self.estacionesCerradas = set()
        self.pesos_aristas = {
            (("TALLERES", "L1"), ("SAN BERNABÉ", "L1")): 2,
            (("SAN BERNABÉ", "L1"), ("UNIDAD MODELO", "L1")): 2,
            (("UNIDAD MODELO", "L1"), ("AZTLÁN", "L1")): 2,
            (("AZTLÁN", "L1"), ("PENITENCIARÍA", "L1")): 2,
            (("PENITENCIARÍA", "L1"), ("ALFONSO REYES", "L1")): 2,
            (("ALFONSO REYES", "L1"), ("MITRAS", "L1")): 2,
            (("MITRAS", "L1"), ("SIMÓN BOLÍVAR", "L1")): 2,
            (("SIMÓN BOLÍVAR", "L1"), ("HOSPITAL", "L1")): 2,
            (("HOSPITAL", "L1"), ("EDISON", "L1")): 2,
            (("EDISON", "L1"), ("CENTRAL", "L1")): 2,
            (("CENTRAL", "L1"), ("CUAUHTÉMOC", "L1")): 2,
            (("CUAUHTÉMOC", "L1"), ("CUAUHTÉMOC", "L2")): 2, #transbordo
            (("CUAUHTÉMOC", "L1"), ("DEL GOLFO", "L1")): 2,
            (("DEL GOLFO", "L1"), ("FÉLIX U.GÓMEZ", "L1")): 2,
            (("FÉLIX U.GÓMEZ", "L1"), ("FÉLIX U.GÓMEZ", "L3")): 2,#transbordo
            (("FÉLIX U.GÓMEZ", "L1"), ("PARQUE FUNDIDORA", "L1")): 2,
            (("PARQUE FUNDIDORA", "L1"), ("Y GRIEGA", "L1")): 2,
            (("Y GRIEGA", "L1"), ("ELOY CAVAZOS", "L1")): 2,
            (("ELOY CAVAZOS", "L1"), ("LERDO DE TEJEDA", "L1")): 2,
            (("LERDO DE TEJEDA", "L1"), ("EXPOSICIÓN", "L1")): 2,

            (("SANTIAGO TAPIA", "L2"), ("SENDERO", "L2")): 1,
            (("SAN NICOLÁS", "L2"), ("SANTIAGO TAPIA", "L2")): 2,
            (("ANÁHUAC", "L2"), ("SAN NICOLÁS", "L2")): 2,
            (("UNIVERSIDAD", "L2"), ("ANÁHUAC", "L2")): 3,
            (("NIÑOS HÉROES", "L2"), ("UNIVERSIDAD", "L2")): 2,
            (("REGINA", "L2"), ("NIÑOS HÉROES", "L2")): 2,
            (("GRAL. ANAYA", "L2"), ("REGINA", "L2")): 1,
            (("CUAUHTÉMOC", "L2"), ("GRAL. ANAYA", "L2")): 2,
            (("CUAUHTÉMOC", "L2"), ("ALAMEDA", "L2")): 2,
            (("ALAMEDA", "L2"), ("FUNDADORES", "L2")): 1,
            (("FUNDADORES", "L2"), ("PADRE MIER", "L2")): 1,
            (("PADRE MIER", "L2"), ("GRAL. I. ZARAGOZA", "L2")): 2,

            (("GRAL. I. ZARAGOZA", "L3"), ("SANTA LUCÍA", "L3")): 2,
            (("GRAL. I. ZARAGOZA", "L3"), ("GRAL. I. ZARAGOZA", "L2")): 2,#transbordo
            (("SANTA LUCÍA", "L3"), ("COL. OBRERA", "L3")): 1,
            (("COL. OBRERA", "L3"), ("FÉLIX U.GÓMEZ", "L3")): 2,
            (("FÉLIX U.GÓMEZ", "L3"), ("METALÚRGICOS", "L3")): 2,
            (("METALÚRGICOS", "L3"), ("COL. MODERNA", "L3")): 2,
            (("COL. MODERNA", "L3"), ("RUIZ CORTINES", "L3")): 1,
            (("RUIZ CORTINES", "L3"), ("LOS ÁNGELES", "L3")): 2,
            (("LOS ÁNGELES", "L3"), ("HOSPITAL METROPOLITANO", "L3")): 2,

            (("UNIVERSIDAD","transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO"), 
                ("HOSPITAL METROPOLITANO", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO")):28,
            (("UNIVERSIDAD","transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO"), ("UNIVERSIDAD", "L2")):1,#transbordo
            (("UNIVERSIDAD","transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO"), ("HOSPITAL METROPOLITANO", "L3")):7,
            (("FÉLIX U.GÓMEZ","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"),("FÉLIX U.GÓMEZ","L3")):1,#Transbordo. Lo cuento desde que sale de la estación
            (("FÉLIX U.GÓMEZ","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"),("FÉLIX U.GÓMEZ","L1")):1,#transbordo
            (("Y GRIEGA","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"),("Y GRIEGA","L1")): 3,#transbordo
            (("ELOY CAVAZOS","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"),("ELOY CAVAZOS","L1")): 2,
            (("FÉLIX U.GÓMEZ","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"),("Y GRIEGA","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS")): 9,
            (("Y GRIEGA","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"), ("ELOY CAVAZOS","transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS")): 5           
        }
        self.frecuencias = {
            # ("L1", "5:00", "10:00"): 10,
            # ("L1", "10:00", "14:30"): 15,
            # ("L1", "14:30", "22:30"): 10,
            # ("L1", "22:30", "23:45"): 15,
            # ("L1", "23:45", "23:55"): 10,

            # ("L2", "5:00", "10:00"): 10,
            # ("L2", "10:00", "14:30"): 15,
            # ("L2", "14:30", "22:30"): 10,
            # ("L2", "22:30", "23:45"): 15,
            # ("L2", "23:45", "23:55"): 10,

            # ("L3", "5:00", "23:45"): 15,
            # ("L3", "23:45", "23:55"): 10,

            ("laborable", "L1", "5:00", "6:30"): 10,
            ("laborable", "L1", "6:30", "9:30"): 4.2,
            ("laborable", "L1", "9:30", "10:00"): 10,
            ("laborable", "L1", "10:00", "14:30"): 15,
            ("laborable", "L1", "14:30", "17:00"): 10,
            ("laborable", "L1", "17:00", "20:00"): 4.2,
            ("laborable", "L1", "20:00", "22:30"): 10,
            ("laborable", "L1", "22:30", "23:45"): 15,
            ("laborable", "L1", "23:45", "00:30"): 10,

            ("laborable", "L2", "5:00", "6:30"): 10,
            ("laborable", "L2", "6:30", "9:30"): 4,
            ("laborable", "L2", "9:30", "10:00"): 10,
            ("laborable", "L2", "10:00", "14:30"): 15,
            ("laborable", "L2", "14:30", "17:00"): 10,
            ("laborable", "L2", "17:00", "20:00"): 4,
            ("laborable", "L2", "20:00", "22:30"): 10,
            ("laborable", "L2", "22:30", "23:45"): 15,
            ("laborable", "L2", "23:45", "00:30"): 10,

            ("laborable", "L3", "5:00", "6:30"): 15,
            ("laborable", "L3", "6:30", "9:30"): 4,
            ("laborable", "L3", "9:30", "17:00"): 15,
            ("laborable", "L3", "17:00", "20:00"): 4,
            ("laborable", "L3", "20:00", "23:45"): 15,
            ("laborable", "L3", "23:45", "00:30"): 10,


            ("noLaborable", "L1", "5:00", "10:00"): 10,
            ("noLaborable", "L1", "10:00", "14:30"): 15,
            ("noLaborable", "L1", "14:30", "22:30"): 10,
            ("noLaborable", "L1", "22:30", "23:45"): 15,
            ("noLaborable", "L1", "23:45", "00:30"): 10,

            ("noLaborable", "L2", "5:00", "10:00"): 10,
            ("noLaborable", "L2", "10:00", "14:30"): 15,
            ("noLaborable", "L2", "14:30", "22:30"): 10,
            ("noLaborable", "L2", "22:30", "23:45"): 15,
            ("noLaborable", "L2", "23:45", "00:30"): 10,

            ("noLaborable", "L3", "5:00", "23:45"): 15,
            ("noLaborable", "L3", "23:45", "00:30"): 10,


            ("laborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "4:45", "7:00"): 15,
            ("laborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "7:00", "9:30"): 8,
            ("laborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "9:30", "18:30"): 15,
            ("laborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "18:30", "20:30"): 8,
            ("laborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "20:30", "23:59"): 15,
            
            ("laborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "4:45", "7:00"): 15,
            ("laborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "7:00", "9:30"): 8,
            ("laborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "9:30", "18:30"): 15,
            ("laborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "18:30", "20:30"): 8,
            ("laborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "20:30", "23:59"): 15,

            ("noLaborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "4:45", "7:00"): 15,
            ("noLaborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "7:00", "9:30"): 8,
            ("noLaborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "9:30", "18:30"): 15,
            ("noLaborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "18:30", "20:30"): 8,
            ("noLaborable", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO", "20:30", "23:59"): 15,
            
            ("noLaborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "4:45", "7:00"): 15,
            ("noLaborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "7:00", "9:30"): 8,
            ("noLaborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "9:30", "18:30"): 15,
            ("noLaborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "18:30", "20:30"): 8,
            ("noLaborable", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS", "20:30", "23:59"): 15,


            # ("sabado", "L1", "5:00", "9:00"): 10,
            # ("sabado", "L1", "9:00", "22:00"): 12,
            # ("sabado", "L1", "22:00", "00:30"): 15,

            # ("sabado", "L2", "5:00", "9:00"): 10,
            # ("sabado", "L2", "9:00", "22:00"): 12,
            # ("sabado", "L2", "22:00", "00:30"): 15,

            # ("sabado", "L3", "5:00", "9:00"): 10,
            # ("sabado", "L3", "9:00", "22:00"): 12,
            # ("sabado", "L3", "22:00", "00:30"): 15,



            # ("domingo", "L1", "5:00", "9:00"): 12,
            # ("domingo", "L1", "9:00", "22:00"): 15,
            # ("domingo", "L1", "22:00", "00:30"): 15,

            # ("domingo", "L2", "5:00", "9:00"): 12,
            # ("domingo", "L2", "9:00", "22:00"): 15,
            # ("domingo", "L2", "22:00", "00:30"): 15,

            # ("domingo", "L3", "5:00", "9:00"): 12,
            # ("domingo", "L3", "9:00", "22:00"): 15,
            # ("domingo", "L3", "22:00", "00:30"): 15,
        }
        self.festivos = {(1,1), (2,2), (16, 3), (1, 4), (16, 9), (16, 11), (25, 11), (2, 4), (3, 4), (2, 11), (12, 12), (24, 12)}
        self.horarioReducidoFiesta = {
            (24, 12) : ("5:00", "23:00"),
            (31, 12) : ("5:00", "23:00"),
            (25, 12) : ("7:00", "00:30"),
            (1, 1) : ("7:00", "00:30"),
        }
        self.subterraneas = ["REGINA",
                "GRAL. ANAYA",
                "CUAUHTÉMOC",
                "ALAMEDA",
                "FUNDADORES",
                "PADRE MIER",
                "GRAL. I. ZARAGOZA"]
        pass

    def path(self, origen, destino):
        if origen not in self.estaciones or destino not in self.estaciones:
            return None
        if origen in self.estacionesCerradas or destino in self.estacionesCerradas:
            return None
        nodoIni = ("Inicio", "L0")
        nodoFin = ("Fin", "L0")
        self.G.add_node(nodoIni)
        self.G.add_node(nodoFin)
        # Conecto org y dest al inicio y final con coste 0
        for linea in self.estaciones[origen]:
            self.G.add_edge(nodoIni, (origen, linea), weight=0, tipo="linea")
        for linea in self.estaciones[destino]:
            self.G.add_edge((destino, linea), nodoFin, weight=0, tipo="linea")
        coordenadas[("Fin", "L0")] = coordenadas[(destino, self.estaciones[destino][0])] #coordenadas de Fin = coordenadas destino
        coordenadas[("Inicio", "L0")] = coordenadas[(origen, self.estaciones[origen][0])] ##coordenadas de Inicio = coordenadas origen


        path = nx.astar_path(self.G, nodoIni, nodoFin, heuristic=self.heuristica, weight="weight")
        path.remove(("Inicio", "L0"))
        path.remove(("Fin", "L0"))
        return path

    def crearGrafo(self, lineas, origen, hoy, precipitaciones):
        self.G.clear()
        self.estaciones.clear()
        self.estacionesCerradas.clear()
        lluvia = self.lluvias(precipitaciones)
        self.imprimirLluvias(lluvia)
        # con lluvias torrenciales -> se suspenden las estaciones subterráneas
        if lluvia == 4:
            self.addCerradas(self.subterraneas)
        for lin, linea in enumerate(lineas, start=1):
            if lin <=3:
                l = "L" + str(lin)
            if lin >=4:
                l = "transmetro "+ linea[0] + "-" + linea[len(linea)-1]
            for estacion in linea:
                if estacion not in self.estaciones:
                    self.estaciones[estacion] = []
                self.estaciones[estacion].append(l)
                self.G.add_node((estacion, l))
            for i in range (len(linea)-1):
                if linea[i] in self.estacionesCerradas or linea[i+1] in self.estacionesCerradas:
                    continue
                peso = 0
                if linea[i] == origen or linea[i + 1] == origen:
                    frecuencia = self.getIntervalo(origen, l, hoy)
                    peso = frecuencia/2             
                if lin <=3:                        
                    tipoLinea = "linea de metro"
                if lin>= 4:
                    tipoLinea = "transmetro"
                
                # arista sentido 1
                self.G.add_edge((linea[i], l), (linea[i + 1], l), weight=peso + lluvia + self.pesos((linea[i], l), (linea[i+1], l)), tipo=tipoLinea)
                # arista sentido 2
                self.G.add_edge((linea[i + 1], l), (linea[i], l), weight=peso + lluvia + self.pesos((linea[i + 1], l), (linea[i], l)), tipo=tipoLinea)

        for estacion, lins in self.estaciones.items():
            if estacion in self.estacionesCerradas:
                continue
            if estacion == origen:
                continue
            if(len(lins) > 1):
                for i in range(len(lins)):
                    for j in range(len(lins)):
                        if i == j:
                            continue
                        frecuencia = self.getIntervalo(estacion, lins[j], hoy)
                        peso = frecuencia/2

                        self.G.add_edge((estacion, lins[i]), (estacion, lins[j]), weight=peso+lluvia+self.pesos((estacion, lins[i]), (estacion, lins[j])), tipo="transbordo")
                    
    
    def crearGrafoRuta(path):
        grafo = nx.Graph()
        for i in range(len(path) - 1):
            if path[i] == ("Inicio", "L0") or path[i+1] == ("Fin", "L0"):
                continue
            if path[i] not in grafo:
                grafo.add_node(path[i])
            if path[i + 1] not in grafo:
                grafo.add_node(path[i + 1])
            grafo.add_edge(path[i], path[i + 1])
        return grafo

    def heuristica(self,a,b):
        heuristica = geodesic(coordenadas[a], coordenadas[b]).km
        # print(a,"-",b,": ",heuristica) #para depurar
        return heuristica

    def pesos(self, a, b):
        if (a, b) in self.pesos_aristas:
            return self.pesos_aristas[(a,b)];
        elif (b, a) in self.pesos_aristas:
            return self.pesos_aristas[(b, a)]
        return 0

    def getPeso(self, path):
        peso = 0
        for i in range(len(path)-1):
            nodo1 = path[i]
            nodo2 = path[i+1]
            peso += self.G[nodo1][nodo2]['weight']
        return peso

    def getIntervalo(self, inicio, linea, hoy):
        hora = hoy.time()
        if inicio not in self.estaciones:
            msj = "El nodo no existe: " + str(inicio)
            raise Exception(msj)
        fecha = (hoy.date().day, hoy.date().month)
        if(fecha in self.horarioReducidoFiesta):
            horarioReducido = self.horarioReducidoFiesta[fecha]
            hora_ini = datetime.strptime(horarioReducido[0], "%H:%M").time()
            hora_fin = datetime.strptime(horarioReducido[1], "%H:%M").time()
            if(hora < hora_ini or hora > hora_fin):
                msj = "El día introducido es festivo y el metro no está disponible en ese horario: " + str(fecha) + ", " + str(horarioReducido)
                raise Exception(msj)
        minutos = hora.hour * 60 + hora.minute
        for (dia, lin, ini, fin), frecuencia in self.frecuencias.items():
            tipoDia = self.getTipoDia(hoy)
            if lin == linea and tipoDia == dia:
                hora_ini = datetime.strptime(ini, "%H:%M")
                hora_fin = datetime.strptime(fin, "%H:%M")
                min_ini = hora_ini.hour * 60 + hora_ini.minute
                min_fin = hora_fin.hour * 60 + hora_fin.minute
                if min_ini < min_fin:
                    dentroHorario= min_ini <= minutos < min_fin
                else:
                    dentroHorario = minutos >= min_ini or minutos < min_fin
                if dentroHorario:
                    return frecuencia
        msj = "El metro o transmetro no está disponible en ese horario: " + str(hoy)
        raise Exception(msj)

    def getTipoDia(self, hoy):
        dia = hoy.weekday()
        fecha = (hoy.day, hoy.month)
        if(fecha in self.festivos or dia > 4):
            return "noLaborable"
        return "laborable"

    def lluvias(self, precipitaciones):
        if(precipitaciones > 5 and precipitaciones <= 15):
            return 1
        elif(precipitaciones > 15 and precipitaciones <= 60):
            return 2
        elif(precipitaciones > 60):
            return 4
        return 0

    def imprimirLluvias(self, lluvia):
        match lluvia:
            case 0:
                print("No hay lluvias")
            case 1:
                print("Se han aplicado retrasos por lluvias ligeras")
            case 2:
                print("Se han aplicado retrasos por lluvias moderadas")
            case 4:
                print("Se han aplicado altos retrasos y cierre de estaciones por lluvias torrenciales")

    def addCerradas(self, estaciones):
        for estacion in estaciones:
            self.estacionesCerradas.add(estacion)

lineas = [
    ["TALLERES",
        "SAN BERNABÉ",
        "UNIDAD MODELO",
        "AZTLÁN",
        "PENITENCIARÍA",
        "ALFONSO REYES",
        "MITRAS",
        "SIMÓN BOLÍVAR",
        "HOSPITAL",
        "EDISON",
        "CENTRAL",
        "CUAUHTÉMOC",
        "DEL GOLFO",
        "FÉLIX U.GÓMEZ",
        "PARQUE FUNDIDORA",
        "Y GRIEGA",
        "ELOY CAVAZOS",
        "LERDO DE TEJEDA",
        "EXPOSICIÓN"], 
    ["SENDERO",
        "SANTIAGO TAPIA",
        "SAN NICOLÁS",
        "ANÁHUAC",
        "UNIVERSIDAD",
        "NIÑOS HÉROES",
        "REGINA",
        "GRAL. ANAYA",
        "CUAUHTÉMOC",
        "ALAMEDA",
        "FUNDADORES",
        "PADRE MIER",
        "GRAL. I. ZARAGOZA"
        ], 
    ["HOSPITAL METROPOLITANO",
        "LOS ÁNGELES",
        "RUIZ CORTINES",
        "COL. MODERNA",
        "METALÚRGICOS",
        "FÉLIX U.GÓMEZ",
        "COL. OBRERA",
        "SANTA LUCÍA",
        "GRAL. I. ZARAGOZA"],
    ["UNIVERSIDAD", 
        "HOSPITAL METROPOLITANO"],
    ["FÉLIX U.GÓMEZ", "Y GRIEGA","ELOY CAVAZOS"] #línea félix u.goméz-dos ríos
]

coordenadas = { 
    ("TALLERES", "L1"): (25.7590750,-100.3683080),
    ("SAN BERNABÉ", "L1"): (25.7484363,-100.3616805),
    ("UNIDAD MODELO", "L1"): (25.7420612, -100.3550992),
    ("AZTLÁN", "L1"): (25.7321269, -100.3472672),
    ("PENITENCIARÍA", "L1"): (25.7233548, -100.3425337),
    ("ALFONSO REYES", "L1"): (25.7156119, -100.3424862),
    ("MITRAS", "L1"): (25.7060613, -100.3424390),
    ("SIMÓN BOLÍVAR", "L1"): (25.6988374, -100.3431910),
    ("HOSPITAL", "L1"): (25.6920362, -100.3440867),
    ("EDISON", "L1"): (25.6869340, -100.3336766),
    ("CENTRAL", "L1"): (25.6870115, -100.3243486),
    ("CUAUHTÉMOC", "L1"): (25.6861521, -100.3169342),
    ("DEL GOLFO", "L1"): (25.6850937, -100.3067168),
    ("FÉLIX U.GÓMEZ", "L1"): (25.6840311, -100.2968987),
    ("PARQUE FUNDIDORA", "L1"): (25.6837518, -100.2882268),
    ("Y GRIEGA", "L1"): (25.6832811, -100.2794752),
    ("ELOY CAVAZOS", "L1"): (25.6801147, -100.2642872),
    ("LERDO DE TEJEDA", "L1"): (25.6798220, -100.2522694),
    ("EXPOSICIÓN", "L1"): (25.6795146, -100.2456221),
    ("SENDERO", "L2"): (25.7686315, -100.2929092),
    ("SANTIAGO TAPIA", "L2"): (25.7594150, -100.2956622),
    ("SAN NICOLÁS", "L2"): (25.7527210, -100.2980521),
    ("ANÁHUAC", "L2"): (25.7398937, -100.3026636),
    ("UNIVERSIDAD", "L2"): (25.7245117, -100.3081953),
    ("NIÑOS HÉROES", "L2"): (25.7171188, -100.3108307),
    ("REGINA", "L2"): (25.7079129, -100.3136150),
    ("GRAL. ANAYA", "L2"): (25.6968954, -100.3169892),
    ("CUAUHTÉMOC", "L2"): (25.6861521, -100.3169342),
    ("ALAMEDA", "L2"): (25.6770739, -100.3183371),
    ("FUNDADORES", "L2"): (25.6722980, -100.3188206),
    ("PADRE MIER", "L2"): (25.6686110, -100.3154609),
    ("GRAL. I. ZARAGOZA", "L2"): (25.6678001, -100.3102761),
    ("HOSPITAL METROPOLITANO", "L3"): (25.7139782, -100.2733317),
    ("LOS ÁNGELES", "L3"): (25.7071934, -100.2831688),
    ("RUIZ CORTINES", "L3"): (25.7032233, -100.2887641),
    ("COL. MODERNA", "L3"): (25.7001457, -100.2931494),
    ("METALÚRGICOS", "L3"): (25.6899979, -100.2960497),
    ("FÉLIX U.GÓMEZ", "L3"): (25.6840311, -100.2968987),
    ("COL. OBRERA", "L3"): (25.6783794, -100.2976537),
    ("SANTA LUCÍA", "L3"): (25.6706181, -100.2987536),
    ("GRAL. I. ZARAGOZA", "L3"): (25.6678001, -100.3102761),
    ("UNIVERSIDAD","transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO"): (25.7245117, -100.3081953),
    ("HOSPITAL METROPOLITANO", "transmetro UNIVERSIDAD-HOSPITAL METROPOLITANO"): (25.7139782, -100.2733317),
    ("FÉLIX U.GÓMEZ", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"):(25.6840311, -100.2968987),
    ("Y GRIEGA", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"): (25.6832811, -100.2794752),
    ("ELOY CAVAZOS", "transmetro FÉLIX U.GÓMEZ-ELOY CAVAZOS"):(25.6801147, -100.2642872)
}

buscador = Buscador()

# nx.draw(buscador.G, with_labels=True, font_weight='bold', node_color='lightblue', node_size=2000, font_size=10)
# plt.savefig("grafo.png")
# plt.show()

origen = input("Ingrese el nodo de origen: ").upper()
destino = input("Ingrese el nodo de destino: ").upper()
hoy = datetime.now(ZoneInfo("America/Monterrey"))
hora = hoy.time()
dia = hoy.date().weekday()
print(hora.strftime("%H:%M:%S"))
print(hoy)


lat = 25.6844
lon = -100.3181
url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m,precipitation&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
r = requests.get(url)
precipitaciones = 0
if(r.status_code == 200):
    data = r.json()
    temperature = data['current']['temperature_2m']
    wind_speed = data['current']['wind_speed_10m']
    precipitaciones = data['current']['precipitation']
    print(f"Temperatura actual: {temperature}°C")
    print(f"Velocidad del viento: {wind_speed} m/s")
    print(f"Precipitaciones actuales: {precipitaciones} mm")
else:
    print("Error al obtener los datos del clima. Código de estado:", r.status_code)

buscador.crearGrafo(lineas, origen, hoy, precipitaciones)

try:
    path = buscador.path(origen, destino)
except nx.NetworkXNoPath:
    print("No hay camino entre", origen, "y", destino)

if path != None:
    print("El camino más corto entre", origen, "y", destino, "es:", path)
    peso = buscador.getPeso(path)
    print(peso)
    grafo = Buscador.crearGrafoRuta(path)
    nx.draw(grafo, with_labels=True, font_weight='bold', node_color='lightblue', node_size=2000, font_size=10)
    plt.show()
else:
    print("Alguno de los nodos ingresados no existe en el grafo.")

            

# Coordenadas de Monterrey, México:
# 25.6844, -100.3181
# con api key:
# r = requests.get("https://api.openweathermap.org/data/2.5/weather?lat=25.6844&lon=-100.3181&appid=YOUR_API_KEY")

