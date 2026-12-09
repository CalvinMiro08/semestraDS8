
from machine import Pin
from time import sleep
from umqtt.simple import MQTTClient
import network

# ==================================
# CONEXION WIFI
# ==================================

SSID = "TuRedWifi"
PASSWORD = "contraseña"

wifi = network.WLAN(network.STA_IF)
wifi.active(True)

if not wifi.isconnected():
    print("Conectando al WiFi...")
    wifi.connect(SSID, PASSWORD)

    while not wifi.isconnected():
        sleep(1)

print("WiFi conectado:", wifi.ifconfig()[0])

# ==================================
# CONEXION MQTT
# ==================================

BROKER = "172.20.10.10"

TOPIC_EVENTOS = b"proyecto/esp32"
TOPIC_COMANDOS = b"proyecto/esp32/comandos"

# ==================================
# COMPONENTES
# ==================================

verde = Pin(32, Pin.OUT)
amarillo = Pin(33, Pin.OUT)
rojo = Pin(25, Pin.OUT)

buzzer = Pin(26, Pin.OUT)
boton = Pin(27, Pin.IN, Pin.PULL_UP)

sensor_ir = Pin(15, Pin.IN)

# ==================================
# ESTADO DEL SISTEMA
# ==================================

armado = False
movimiento_anterior = 0
alarma_anterior = 0

# ==================================
# FUNCION PARA RECIBIR ORDENES
# ==================================

def recibir_comando(topic, msg):
    global armado

    comando = msg.decode().upper()

    print("MENSAJE MQTT RECIBIDO:", comando)

    if comando == "ARMAR":
        armado = True
        print("SISTEMA ARMADO")

    elif comando == "DESARMAR":
        armado = False
        print("SISTEMA DESARMADO")

        buzzer.off()
        amarillo.off()
        rojo.off()
        verde.on()

# ==================================
# CONECTAR MQTT
# ==================================

cliente = MQTTClient("ESP32_Sarai", BROKER, port=1883)

cliente.set_callback(recibir_comando)
cliente.connect()
cliente.subscribe(TOPIC_COMANDOS)

print("Conectado a Mosquitto")
print("Escuchando ordenes del dashboard")
print("Sistema de vigilancia iniciado")
print("Sensor IR preparado")

# ==================================
# BUCLE PRINCIPAL
# ==================================

while True:

    cliente.check_msg()

    # SENSOR IR INVERTIDO
    # 1 = OBJETO DETECTADO
    # 0 = SIN OBJETO

    valor_sensor = sensor_ir.value()

    movimiento = 1 if valor_sensor == 0 else 0

    print("VALOR IR:", valor_sensor)

    # BOTON DE ALARMA
    alarma = 1 if boton.value() == 0 else 0

    # ==================================
    # SISTEMA DESARMADO
    # ==================================

    if not armado:

        verde.on()
        amarillo.off()
        rojo.off()
        buzzer.off()

    # ==================================
    # SISTEMA ARMADO
    # ==================================

    else:

        # ALARMA CRITICA DEL BOTON
        if alarma:

            verde.off()
            amarillo.off()
            rojo.on()
            buzzer.on()

            if alarma != alarma_anterior:

                cliente.publish(
                    TOPIC_EVENTOS,
                    b"ALARMA ACTIVADA"
                )

                print("ALARMA ACTIVADA")

        # PRESENCIA DETECTADA
        elif movimiento:

            verde.off()
            amarillo.on()
            rojo.off()
            buzzer.off()

            if movimiento != movimiento_anterior:

                cliente.publish(
                    TOPIC_EVENTOS,
                    b"OBJETO DETECTADO"
                )

                print("OBJETO DETECTADO")

        # SIN PRESENCIA
        else:

            verde.on()
            amarillo.off()
            rojo.off()
            buzzer.off()

    movimiento_anterior = movimiento
    alarma_anterior = alarma

    sleep(0.2)
