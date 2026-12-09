import paho.mqtt.client as mqtt
from conexion import eventos, estados


def on_connect(client, userdata, flags, rc):

    print("Conectado a MQTT")

    client.subscribe("iot/eventos")


def on_message(client, userdata, msg):

    mensaje = msg.payload.decode()

    print("Mensaje recibido:", mensaje)

    # Guardar evento en MongoDB
    eventos.insert_one({
        "tipo": mensaje,
        "estado": "MQTT",
        "modo": "vigilancia"
    })

    # Actualizar estados automáticamente
    if mensaje == "pir_activado":

        estados.update_one(
            {},
            {"$set": {"area": "OCUPADA"}}
        )

    elif mensaje == "objeto_retirado":

        estados.update_one(
            {},
            {"$set": {"objeto": "RETIRADO"}}
        )

    elif mensaje == "objeto_regresado":

        estados.update_one(
            {},
            {"$set": {"objeto": "EN SU LUGAR"}}
        )

    elif mensaje == "area_libre":

        estados.update_one(
            {},
            {"$set": {"area": "LIBRE"}}
        )

    elif mensaje == "alarma_critica":

        estados.update_one(
            {},
            {"$set": {"estado": "CRITICA"}}
        )

    elif mensaje == "sistema_armado":

        estados.update_one(
            {},
            {"$set": {"estado": "ARMADO"}}
        )

    elif mensaje == "sistema_desarmado":

        estados.update_one(
            {},
            {"$set": {"estado": "DESARMADO"}}
        )


client = mqtt.Client()

client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)

client.loop_forever()