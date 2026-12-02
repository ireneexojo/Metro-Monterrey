import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import networkx as nx
import requests
# Flask: propio servidor
# jsonify: convierte datos de Python al formato JSON (web)
# send_from_directory: envia fichero al navegador
from flask import Flask, jsonify, request, send_from_directory
from GestorRutas import GestorRutas

CARPETA = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)

# Para no ejecutar Buscador.py, lo leemos (sin ejecutar) y cortamos todo lo que hay desde "buscador = Buscador()".
# nos quedamos solo con la clase Buscador, la lista lineas y las coordenadas.
texto = open(os.path.join(CARPETA, "Buscador.py"), encoding="utf-8").read()
texto = texto.split("buscador = Buscador()")[0]
espacio = {}
exec(texto, espacio) # ejecuta texto recortado
Buscador = espacio["Buscador"]
lineas = espacio["lineas"]

# Aqui ya no creamos el buscador: su grafo depende del origen y de la hora,
# asi que el gestor de rutas crea uno nuevo en cada peticion
gestorRutas = GestorRutas(Buscador, lineas)

#todo lo anterior se ejecuta una sola vez al arrancar el servidor

# get: pide sin enviar nada
# post: cliente envía datos  

# pag principal
@app.get("/")
def inicio():
    return send_from_directory(CARPETA, "index.html")

# se rellena con lo que pide el navegador: solo envía si está en la lista permitida de ficheros (por seguridad)
@app.get("/<fichero>")
def estaticos(fichero):
    if fichero in ["style.css", "script.js", "grafo.png"]:
        return send_from_directory(CARPETA, fichero)
    return jsonify(error="Fichero no encontrado"), 404


# estaciones para la web
@app.get("/api/estaciones")
def api_estaciones():
    return jsonify(estaciones=gestorRutas.estaciones())


# clima actual de Monterrey (Open-Meteo). Si falla internet devuelve None y la web sigue funcionando
def clima_actual():
    url = "https://api.open-meteo.com/v1/forecast?latitude=25.6844&longitude=-100.3181&current=temperature_2m,wind_speed_10m,precipitation"
    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            return r.json()["current"]
    except (requests.RequestException, KeyError, ValueError):
        pass
    return None


# pedido de calcular ruta: la web (index.html) manda origen, destino, fecha, hora y accesibilidad, y recibe la ruta
@app.post("/buscar")
def buscar():
    datos = request.get_json() 
    if datos is None:
        datos = {} # para que las sigueintes lineas no fallen
    origen = str(datos.get("origen", "")).strip().upper()
    destino = str(datos.get("destino", "")).strip().upper() #se pasa a mayus porque las estaciones tambien estan así escritas
    accesibilidad = datos.get("accesibilidad", False)
    if origen == "" and destino == "":
        return jsonify(error= "Faltan origen y destino")
    elif origen == "":
        return jsonify(error="Falta origen"), 400
    elif destino == "":
        return jsonify(error="Falta destino"), 400
    

    # fecha y hora de salida: si la web no las envia usamos las actuales de Monterrey
    ahora = datetime.now(ZoneInfo("America/Monterrey"))
    fecha = str(datos.get("fecha", ""))
    hora = str(datos.get("hora", ""))[:5]
    if fecha == "":
        fecha = ahora.strftime("%Y-%m-%d")
    if hora == "":
        hora = ahora.strftime("%H:%M")
    try:
        hoy = datetime.strptime(fecha + " " + hora, "%Y-%m-%d %H:%M")
    except ValueError:
        return jsonify(error="Fecha u hora no válidas"), 400

    # precipitaciones en conf. avanzadas. vacio = automatico
    lluvia_escrita = str(datos.get("precipitaciones", "")).strip()
    lluvia_usuario = None
    if lluvia_escrita != "":
        try:
            lluvia_usuario = float(lluvia_escrita)
        except ValueError:
            return jsonify(error="Las precipitaciones deben ser un número (mm)"), 400
        if lluvia_usuario < 0:
            return jsonify(error="Las precipitaciones no pueden ser negativas"), 400

    # se pide ahora antes de calcular, porque Buscador lo necesita para constrir el grafo
    # si no hay internet clima es None y usamos 0 mm
    clima = clima_actual()
    precipitaciones = 0
    if clima is not None:
        precipitaciones = clima.get("precipitation") or 0

    # si el user escribe un valor, manda el suyo 
    if lluvia_usuario is not None:
        precipitaciones = lluvia_usuario
    if clima is not None:
            clima["precipitation"] = precipitaciones

    # para pasarselo a la web
    try:
        resultado = gestorRutas.ruta(origen, destino, hoy, precipitaciones, accesibilidad)
    # captura errores enlace con la web
    except ValueError as e:
        return jsonify(error=str(e)), 404
    except nx.NetworkXNoPath:
        return jsonify(error="No existe camino entre estas estaciones"), 404

    # minutos que calcula el algoritmo (incluye esperas segun la hora) 
    minutos = resultado["minutos"]
    
    #Buscador ya aplica mins por lluvia
    climaAdv = resultado["lluvia"] > 0
   
    minutos = round(minutos, 1)
    llegada = (hoy + timedelta(minutes=minutos)).strftime("%H:%M")

    # estos nombres son los que lee index.html
    return jsonify({
        "ruta": resultado["ruta"],
        "transbordos": resultado["transbordos"],
        "minutos": minutos,
        "llegada": llegada,
        "fecha": fecha,
        "hora": hora,
        "clima": clima,
        "climaAdv": climaAdv,
        "avisos": resultado["avisos"]
    })


if __name__ == "__main__":
    # threaded=False: path() de Buscador modifica un diccionario compartido,
    # asi que atendemos las peticiones de una en una
    app.run(debug=True, threaded=False)
