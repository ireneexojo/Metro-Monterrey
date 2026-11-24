from datetime import datetime, timedelta
import os
from flask import Flask, jsonify, request, send_from_directory
import networkx as nx
import requests

app = Flask(__name__)
CARPETA = os.path.dirname(os.path.abspath(__file__))


class Buscador:
    def __init__(self):
        self.G = nx.Graph()

    def crearGrafo(self, lineas):
        for linea in lineas:
            for i in range(len(linea) - 1):
                self.G.add_edge(linea[i], linea[i + 1])


lineas = [
    [
        "TALLERES", "SAN BERNABÉ", "UNIDAD MODELO", "AZTLÁN", "PENITENCIARÍA",
        "ALFONSO REYES", "MITRAS", "SIMÓN BOLÍVAR", "HOSPITAL", "EDISON",
        "CENTRAL", "CUAUHTÉMOC", "DEL GOLFO", "FÉLIX U.GÓMEZ",
        "PARQUE FUNDIDORA", "Y GRIEGA", "ELOY CAVAZOS", "LERDO DE TEJEDA",
        "EXPOSICIÓN"
    ],
    [
        "SENDERO", "SANTIAGO TAPIA", "SAN NICOLÁS", "ANÁHUAC", "UNIVERSIDAD",
        "NIÑOS HÉROES", "REGINA", "GRAL. ANAYA", "CUAUHTÉMOC", "ALAMEDA",
        "FUNDADORES", "PADRE MEIR", "GRAL. I. ZARAGOZA"
    ],
    [
        "HOSPITAL METROPOLITANO", "LOS ÁNGELES", "RUIZ CORTINES",
        "COL. MODERNA", "METALÚRGICOS", "FÉLIX U.GÓMEZ", "COL. OBRERA",
        "SANTA LUCÍA", "GRAL. I. ZARAGOZA"
    ]
]

buscador = Buscador()
buscador.crearGrafo(lineas)


@app.route("/")
def inicio():
    return send_from_directory(CARPETA, "index.html")


@app.route("/<path:archivo>")
def archivos(archivo):
    return send_from_directory(CARPETA, archivo)


@app.route("/buscar", methods=["POST"])
def buscar():
    data = request.get_json()
    origen = data.get("origen", "").strip().upper()
    destino = data.get("destino", "").strip().upper()
    accesibilidad = data.get("accesibilidad", False)
    tiempo = data.get("tiempo", False)
    fechatxt = data.get("fecha") or datetime.now().strftime("%Y-%m-%d")
    horatxt = data.get("hora") or datetime.now().strftime("%H:%M")

    if origen not in buscador.G or destino not in buscador.G:
        return jsonify({"error": "Estación no encontrada."}), 400

    ruta = nx.astar_path(buscador.G, origen, destino)

    # Transbordos: estaciones intermedias que están en más de una línea
    transbordos = [
        est for est in ruta[1:-1]
        if sum(1 for l in lineas if est in l) > 1
    ]

    # Cálculo simple en minutos
    tramos = len(ruta) - 1
    minutos = tramos * 2 + len(transbordos) * 4

    if accesibilidad:
        minutos += 3
    if tiempo:
        minutos += 2

    dt = datetime.strptime(f"{fechatxt} {horatxt[:5]}", "%Y-%m-%d %H:%M")
    if dt.hour in (7, 8, 9, 18, 19):
        minutos += 3
    if dt.weekday() in (5, 6):
        minutos += 2

    llegada = (dt + timedelta(minutes=minutos)).strftime("%H:%M")

    # Clima rápido de Monterrey
    climaAdv = False
    clima = None
    try:
        r = requests.get(
            "https://api.open-meteo.com/v1/forecast?latitude=25.6844&longitude=-100.3181¤t=temperature_2m,precipitation",
            timeout=5
        )
        if r.status_code == 200:
            clima = r.json().get("current")
            if clima:
                lluvia = clima.get("precipitation") or 0
                viento = clima.get("wind_speed_10m") or 0

                if lluvia > 0 or viento >= 40 :
                    climaAdv = True
                    minutos += 3
    except Exception:
        clima = None

    llegada = (dt + timedelta(minutes=minutos)).strftime("%H:%M")

    return jsonify({
        "ruta": ruta,
        "transbordos": transbordos,
        "minutos": minutos,
        "llegada": llegada,
        "fecha": fechatxt,
        "hora": horatxt[:5],
        "clima": clima,
        "climaAdv": climaAdv
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)