import networkx as nx
import matplotlib.pyplot as plt
import requests
class Buscador:

    def __init__(self):
        self.G = nx.Graph()
        pass

    def path(self, nodoA, nodoB):
        pass

    def crearGrafo(self, lineas):
        for linea in lineas:                
                for i in range(len(linea) - 1):
                    if linea[i] not in self.G:
                        self.G.add_node(linea[i])
                    if linea[i + 1] not in self.G:
                        self.G.add_node(linea[i + 1])
                    self.G.add_edge(linea[i], linea[i + 1])
    def crearGrafoRuta(path):
        grafo = nx.Graph()
        for i in range(len(path) - 1):
            if path[i] not in grafo:
                grafo.add_node(path[i])
            if path[i + 1] not in grafo:
                grafo.add_node(path[i + 1])
            grafo.add_edge(path[i], path[i + 1])
        return grafo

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
        "PADRE MEIR",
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

buscador = Buscador()
buscador.crearGrafo(lineas)
nx.draw(buscador.G, with_labels=True, font_weight='bold', node_color='lightblue', node_size=2000, font_size=10)
plt.savefig("grafo.png")
plt.show()

origen = input("Ingrese el nodo de origen: ")
destino = input("Ingrese el nodo de destino: ")
org = False
dest = False
for linea in lineas:
    for node in linea:
        if node == origen:
            org = True
        if node == destino:
            dest = True
    if org and dest:
        break
if(org and dest):
    try:
        path = nx.astar_path(buscador.G, origen, destino)
        print("El camino más corto entre", origen, "y", destino, "es:", path)
        # grafo = Buscador.crearGrafoRuta(path)
        # nx.draw(grafo, with_labels=True, font_weight='bold', node_color='lightblue', node_size=2000, font_size=10)
        # plt.show()
    except nx.NetworkXNoPath:
        print("No hay camino entre", origen, "y", destino)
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