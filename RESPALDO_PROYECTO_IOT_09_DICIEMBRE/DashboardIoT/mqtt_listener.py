
import json
import time
from datetime import datetime
from paho.mqtt import client as mqtt_client

from conexion import cliente, db, eventos, telemetria, estados

BROKER = "172.20.10.10"
PUERTO = 1883
TOPIC = "proyecto/esp32"

def al_conectar(client, userdata, flags, reason_code, properties):
    print("Conectado a Mosquitto:", reason_code)
    client.subscribe(TOPIC)
    print("Escuchando:", TOPIC)

def al_recibir(client, userdata, mensaje):
    contenido = mensaje.payload.decode("utf-8")

    print("Mensaje recibido:", contenido)

    documento = {
        "dispositivo": "ESP32_Sarai",
        "tema": mensaje.topic,
        "mensaje": contenido,
        "estado": "ALERTA",
        "modo": "VIGILANCIA",
        "fecha": datetime.now()
    }

    eventos.insert_one(documento)
    print("Evento guardado en MongoDB")

cliente_mqtt = mqtt_client.Client(
    mqtt_client.CallbackAPIVersion.VERSION2,
    client_id="DashboardIoT"
)

cliente_mqtt.on_connect = al_conectar
cliente_mqtt.on_message = al_recibir

cliente_mqtt.connect(BROKER, PUERTO, 60)

print("Esperando mensajes del ESP32...")
cliente_mqtt.loop_forever()
