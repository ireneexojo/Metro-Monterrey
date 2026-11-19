import networkx as nx
import matplotlib.pyplot as plt
import requests
from geopy.distance import geodesic
class Buscador:

    def __init__(self):
        self.G = nx.Graph()
        self.estaciones = {}
        pass

    def path(self, origen, destino):
        if origen not in self.estaciones or destino not in self.estaciones:
            return None
        nodoIni = ("Inicio", "L0")
        nodoFin = ("Fin", "L0")
        self.G.add_node(nodoIni)
        self.G.add_node(nodoFin)
        # Conecto org y dest al inicio y final con coste 0
        for linea in self.estaciones[origen]:
            self.G.add_edge(nodoIni, (origen, linea), weight=0, tipo="linea")
        for linea in self.estaciones[destino]:
            self.G.add_edge(nodoFin, (destino, linea), weight=0, tipo="linea")
        coordenadas[("Fin", "L0")] = coordenadas[(destino, self.estaciones[destino][0])] #coordenadas de Fin = coordenadas destino
        coordenadas[("Inicio", "L0")] = coordenadas[(origen, self.estaciones[origen][0])] ##coordenadas de Inicio = coordenadas origen


        path = nx.astar_path(self.G, nodoIni, nodoFin, heuristic=self.heuristica, weight="weight")
        return path

    def crearGrafo(self, lineas):
        for lin, linea in enumerate(lineas, start=1):
            for estacion in linea:
                if estacion not in self.estaciones:
                    self.estaciones[estacion] = []
                self.estaciones[estacion].append("L" + str(lin))
                self.G.add_node((estacion, "L" + str(lin)))
                for i in range (len(linea)-1):
                    self.G.add_edge((linea[i], "L" + str(lin)), (linea[i + 1], "L" + str(lin)), weight=self.pesos((linea[i], "L" + str(lin)),(linea[i + 1], "L" + str(lin))), tipo="linea")

        for estacion, lins in self.estaciones.items():
            if(len(lins) > 1):
                for i in range(len(lins)-1):
                    self.G.add_edge((estacion, lins[i]), (estacion, lins[i+1]), weight=self.pesos((estacion, lins[i]), (estacion, lins[i+1])), tipo="transbordo")
        
    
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

    def pesos(self,a,b):
        peso = 0
        if (a == ("TALLERES", "L1") and b == ("SAN BERNABÉ", "L1")) or (b == ("TALLERES", "L1") and a == ("SAN BERNABÉ", "L1")) :
            peso = 2
        elif (a == ("SAN BERNABÉ", "L1") and b == ("UNIDAD MODELO", "L1")) or (b == ("SAN BERNABÉ", "L1") and a == ("UNIDAD MODELO", "L1")):
            peso = 1
        elif (a == ("UNIDAD MODELO", "L1") and b == ("AZTLÁN", "L1")) or (b == ("UNIDAD MODELO", "L1") and a == ("AZTLÁN", "L1")):
            peso = 2
        elif (a == ("AZTLÁN", "L1") and b == ("PENITENCIARÍA", "L1")) or (b == ("AZTLÁN", "L1") and a == ("PENITENCIARÍA", "L1")):
            peso = 2
        elif (a == ("PENITENCIARÍA", "L1") and b == ("ALFONSO REYES", "L1")) or (b == ("PENITENCIARÍA", "L1") and a == ("ALFONSO REYES", "L1")):
            peso = 2
        elif (a == ("ALFONSO REYES", "L1") and b == ("MITRAS", "L1")) or (b == ("ALFONSO REYES", "L1") and a == ("MITRAS", "L1")):
            peso = 2
        elif (a == ("MITRAS", "L1") and b == ("SIMÓN BOLÍVAR", "L1")) or (b == ("MITRAS", "L1") and a == ("SIMÓN BOLÍVAR", "L1")):
            peso = 1
        elif (a == ("SIMÓN BOLÍVAR", "L1") and b == ("HOSPITAL", "L1")) or (b == ("SIMÓN BOLÍVAR", "L1") and a == ("HOSPITAL", "L1")):
            peso = 1  
        elif (a == ("HOSPITAL", "L1") and b == ("EDISON", "L1")) or (b == ("HOSPITAL", "L1") and a == ("EDISON", "L1")):
            peso = 2  
        elif (a == ("EDISON", "L1") and b == ("CENTRAL", "L1")) or (b == ("EDISON", "L1") and a == ("CENTRAL", "L1")):
            peso = 2
        elif (a == ("CENTRAL", "L1") and b == ("CUAUHTÉMOC", "L1")) or (b == ("CENTRAL", "L1") and a == ("CUAUHTÉMOC", "L1")):
            peso = 2
        elif (a == ("CUAUHTÉMOC", "L1") and b == ("CUAUHTÉMOC", "L2")) or (b == ("CUAUHTÉMOC", "L1") and a == ("CUAUHTÉMOC", "L2")):
            peso = 2 #TRANSBORDO
        elif (a == ("CUAUHTÉMOC", "L1") and b == ("DEL GOLFO", "L1")) or (b == ("CUAUHTÉMOC", "L1") and a == ("DEL GOLFO", "L1")):
            peso = 2 
        elif (a == ("DEL GOLFO", "L1") and b == ("FÉLIX U.GÓMEZ", "L1")) or (b == ("DEL GOLFO", "L1") and a == ("FÉLIX U.GÓMEZ", "L1")):
            peso = 1
        elif (a == ("FÉLIX U.GÓMEZ", "L1") and b == ("FÉLIX U.GÓMEZ", "L3")) or (b == ("FÉLIX U.GÓMEZ", "L1") and a == ("FÉLIX U.GÓMEZ", "L3")):
            peso = 2 #TRANSBORDO 
        elif a == ("FÉLIX U.GÓMEZ", "L1") and b == ("PARQUE FUNDIDORA", "L1") or (b == ("FÉLIX U.GÓMEZ", "L1") and a == ("PARQUE FUNDIDORA", "L1")):
            peso =  1  
        elif (a == ("PARQUE FUNDIDORA", "L1") and b == ("Y GRIEGA", "L1")) or (b == ("PARQUE FUNDIDORA", "L1") and a == ("Y GRIEGA", "L1")):
            peso =  2   
        elif (a == ("Y GRIEGA", "L1") and b == ("ELOY CAVAZOS", "L1")) or (b == ("Y GRIEGA", "L1") and a == ("ELOY CAVAZOS", "L1")):
            peso =  3
        elif (a == ("ELOY CAVAZOS", "L1") and b == ("LERDO DE TEJEDA", "L1")) or (b == ("ELOY CAVAZOS", "L1") and a == ("LERDO DE TEJEDA", "L1")):
            peso =  2 
        elif (a == ("LERDO DE TEJEDA", "L1") and b == ("EXPOSICIÓN", "L1")) or (b == ("LERDO DE TEJEDA", "L1") and a == ("EXPOSICIÓN", "L1")):
            peso =  2

        elif (a == ("CUAUHTÉMOC", "L2") and b == ("GRAL. ANAYA", "L2")) or (b == ("CUAUHTÉMOC", "L2") and a == ("GRAL. ANAYA", "L2")):
            peso =  2
        elif (a == ("GRAL. ANAYA", "L2") and b == ("REGINA", "L2")) or (b == ("GRAL. ANAYA", "L2") and a == ("REGINA", "L2")):
            peso =  2
        elif (a == ("REGINA", "L2") and b == ("NIÑOS HÉROES", "L2")) or (b == ("REGINA", "L2") and a == ("NIÑOS HÉROES", "L2")):
            peso =  2
        elif (a == ("NIÑOS HÉROES", "L2") and b == ("UNIVERSIDAD", "L2")) or (b == ("NIÑOS HÉROES", "L2") and a == ("UNIVERSIDAD", "L2")):
            peso =  2
        elif (a == ("UNIVERSIDAD", "L2") and b == ("ANÁHUAC", "L2")) or (b == ("UNIVERSIDAD", "L2") and a == ("ANÁHUAC", "L2")):
            peso =  3
        elif (a == ("ANÁHUAC", "L2") and b == ("SAN NICOLÁS", "L2")) or (b == ("ANÁHUAC", "L2") and a == ("SAN NICOLÁS", "L2")):
            peso =  3
        elif (a == ("SAN NICOLÁS", "L2") and b == ("SANTIAGO TAPIA", "L2")) or (b == ("SAN NICOLÁS", "L2") and a == ("SANTIAGO TAPIA", "L2")):
            peso =  1
        elif (a == ("SANTIAGO TAPIA", "L2") and b == ("SENDERO", "L2")) or (b == ("SANTIAGO TAPIA", "L2") and a == ("SENDERO", "L2")):
            peso =  2
        elif (a == ("CUAUHTÉMOC", "L2") and b == ("ALAMEDA", "L2")) or (b== ("CUAUHTÉMOC", "L2") and a == ("ALAMEDA", "L2")):
            peso =  2
        elif (a == ("ALAMEDA", "L2") and b == ("FUNDADORES", "L2")) or (b == ("ALAMEDA", "L2") and a == ("FUNDADORES", "L2")):
            peso =  1
        elif (a == ("FUNDADORES", "L2") and b == ("PADRE MIER", "L2")) or ( b == ("FUNDADORES", "L2") and a == ("PADRE MIER", "L2")):
            peso =  1
        elif (a == ("PADRE MIER", "L2") and b == ("GRAL. I. ZARAGOZA", "L2")) or ( b == ("PADRE MIER", "L2") and a == ("GRAL. I. ZARAGOZA", "L2")):
            peso =  1
        elif (a == ("GRAL. I. ZARAGOZA", "L2") and b == ("GRAL. I. ZARAGOZA", "L3")) or (b == ("GRAL. I. ZARAGOZA", "L2") and a == ("GRAL. I. ZARAGOZA", "L3")):
            peso =  2 #TRANSBORDO
        
        elif (a == ("GRAL. I. ZARAGOZA", "L3") and b == ("SANTA LUCÍA", "L3")) or ( b == ("GRAL. I. ZARAGOZA", "L3") and a == ("SANTA LUCÍA", "L3")):
            peso =  3
        elif (a == ("SANTA LUCÍA", "L3") and b == ("COL. OBRERA", "L3")) or ( b == ("SANTA LUCÍA", "L3") and a == ("COL. OBRERA", "L3")):
            peso =  2
        elif (a == ("COL. OBRERA", "L3") and b == ("FÉLIX U.GÓMEZ", "L3")) or ( b == ("COL. OBRERA", "L3") and a == ("FÉLIX U.GÓMEZ", "L3")):
            peso =  2
        elif (a == ("FÉLIX U.GÓMEZ", "L3") and b == ("METALÚRGICOS", "L3")) or ( b == ("FÉLIX U.GÓMEZ", "L3") and a == ("METALÚRGICOS", "L3")):
            peso =  1
        elif (a == ("METALÚRGICOS", "L3") and b == ("COL. MODERNA", "L3")) or ( b == ("METALÚRGICOS", "L3") and a == ("COL. MODERNA", "L3")):
            peso =  2
        elif (a == ("COL. MODERNA", "L3") and b == ("RUIZ CORTINES", "L3")) or ( b == ("COL. MODERNA", "L3") and a == ("RUIZ CORTINES", "L3")):
            peso =  1
        elif (a == ("RUIZ CORTINES", "L3") and b == ("LOS ÁNGELES", "L3")) or ( b == ("RUIZ CORTINES", "L3") and a == ("LOS ÁNGELES", "L3")):
            peso =  2
        elif (a == ("LOS ÁNGELES", "L3") and b == ("HOSPITAL METROPOLITANO", "L3")) or (b == ("LOS ÁNGELES", "L3") and a == ("HOSPITAL METROPOLITANO", "L3")):
            peso =  3
        return peso

    def getPeso(self, path):
        peso = 0
        for i in range(len(path)-1):
            nodo1 = path[i]
            nodo2 = path[i+1]
            peso += self.G[nodo1][nodo2]['weight']
        return peso
    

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
        "GRAL. I. ZARAGOZA"]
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
    ("GRAL. I. ZARAGOZA", "L3"): (25.6678001, -100.3102761)
}

buscador = Buscador()
buscador.crearGrafo(lineas)
nx.draw(buscador.G, with_labels=True, font_weight='bold', node_color='lightblue', node_size=2000, font_size=10)
plt.savefig("grafo.png")
plt.show()

origen = input("Ingrese el nodo de origen: ").upper()
destino = input("Ingrese el nodo de destino: ").upper()

try:
    path = buscador.path(origen, destino)
except nx.NetworkXNoPath:
    print("No hay camino entre", origen, "y", destino)

if path != None:
    path.remove(("Inicio", "L0"))
    path.remove(("Fin", "L0"))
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

lat = 25.6844
lon = -100.3181
url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m,precipitation&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
r = requests.get(url)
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