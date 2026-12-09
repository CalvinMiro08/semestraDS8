from flask import Flask, render_template, redirect
from conexion import eventos, estados, telemetria, comandos
from paho.mqtt import client as mqtt_client

app = Flask(__name__)

# CONFIGURACION MQTT
BROKER = "172.20.10.10"
PUERTO = 1883
TOPIC_COMANDOS = "proyecto/esp32/comandos"

cliente_mqtt = mqtt_client.Client(
    mqtt_client.CallbackAPIVersion.VERSION2,
    client_id="Dashboard_Flask"
)

cliente_mqtt.connect(BROKER, PUERTO, 60)
cliente_mqtt.loop_start()

print("Dashboard conectado a Mosquitto")

@app.route('/')
def inicio():

    print("ENTRE A LA FUNCION INICIO")

    total_eventos = eventos.count_documents({})

    lista_eventos = list(
        eventos.find().sort("_id", -1).limit(30)
    )

    estado_actual = estados.find_one()

    telemetria_actual = telemetria.find_one()

    lista_comandos = list(comandos.find())

    print("PLANTILLA:", app.jinja_loader.searchpath)

    return render_template(
        "index.html",
        total_eventos=total_eventos,
        eventos=lista_eventos,
        estado_actual=estado_actual,
        telemetria_actual=telemetria_actual,
        comandos=lista_comandos
    )

    comandos.insert_one({
        "accion": "armar",
        "usuario": "Sarai"
    })

    return redirect('/')

@app.route('/armar')
def armar():

    cliente_mqtt.publish(
        TOPIC_COMANDOS,
        "ARMAR"
    )

    estados.update_one(
        {},
        {"$set": {"estado": "ARMADO"}}
    )

    comandos.insert_one({
        "accion": "armar",
        "usuario": "Sarai"
    })

    print("ORDEN ARMAR ENVIADA AL ESP32")

    return redirect('/')


@app.route('/desarmar')
def desarmar():

    cliente_mqtt.publish(
        TOPIC_COMANDOS,
        "DESARMAR"
    )

    estados.update_one(
        {},
        {"$set": {"estado": "DESARMADO"}}
    )

    comandos.insert_one({
        "accion": "desarmar",
        "usuario": "Sarai"
    })

    print("ORDEN DESARMAR ENVIADA AL ESP32")

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=false)