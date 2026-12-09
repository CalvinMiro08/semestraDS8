# semestralDS8


# Sistema de Seguridad IoT

Sistema de vigilancia basado en un **ESP32**, sensores, comunicación **MQTT**, un servidor desarrollado con **Flask**, almacenamiento en **MongoDB** y un dashboard web para consultar eventos y controlar el estado del sistema.

## Características

- Conexión del ESP32 a una red WiFi.
- Comunicación entre el ESP32 y el servidor mediante MQTT.
- Recepción de órdenes para armar y desarmar el sistema.
- Detección mediante sensores conectados al ESP32.
- Activación de indicadores LED y buzzer.
- Envío de eventos al broker MQTT.
- Almacenamiento de eventos en MongoDB.
- Dashboard web desarrollado con Flask y HTML.
- Consulta del estado general, historial de eventos y comandos registrados.

## Arquitectura general

```text
                 Órdenes MQTT
Dashboard web <--------------> Servidor Flask
                                   |
                                   | MQTT
                                   v
ESP32 <------ WiFi ------> Broker Mosquitto
  |                                ^
  | Publica eventos                |
  +--------------------------------+
                                   |
                              MQTT Listener
                                   |
                                   v
                               MongoDB
                                   |
                                   v
                              Dashboard
```

El ESP32 publica eventos en el tópico `proyecto/esp32` y escucha órdenes en `proyecto/esp32/comandos`.

## Estructura del proyecto

```text
.
├── boot.py
├── main.py
├── programa_esp32.py
├── mosquitto_prueba.conf
├── DashboardIoT/
│   ├── app.py
│   ├── conexion.py
│   ├── mqtt_cliente.py
│   ├── mqtt_listener.py
│   └── templates/
│       └── index.html
├── iot_seguridad.eventos.json
├── iot_seguridad.estados.json
├── iot_seguridad.telemetria.json
├── iot_seguridad.comandos.json
├── iot_seguridad.usuarios.json
├── iot_seguridad.dispositivos.json
└── iot_seguridad.reglas.json
```

### Descripción de los archivos principales

| Archivo | Descripción |
|---|---|
| `main.py` | Programa principal del ESP32. Gestiona la conexión WiFi, MQTT, sensores, LEDs y buzzer. |
| `programa_esp32.py` | Variante del programa para ESP32 que utiliza un sensor infrarrojo (IR). |
| `boot.py` | Archivo de inicio de MicroPython. |
| `DashboardIoT/app.py` | Aplicación Flask. Gestiona el dashboard y publica comandos MQTT. |
| `DashboardIoT/conexion.py` | Configura la conexión con MongoDB. |
| `DashboardIoT/mqtt_listener.py` | Escucha mensajes MQTT y almacena los eventos recibidos. |
| `DashboardIoT/mqtt_cliente.py` | Cliente MQTT alternativo para recibir mensajes. |
| `DashboardIoT/templates/index.html` | Interfaz web del dashboard. |
| `mosquitto_prueba.conf` | Configuración del broker Mosquitto. |
| `iot_seguridad.*.json` | Archivos de exportación de las colecciones de MongoDB incluidos en el respaldo. |

## Hardware

Según el programa del ESP32 incluido en el proyecto, la asignación de pines es:

| Componente | Pin ESP32 |
|---|---|
| LED verde | GPIO 32 |
| LED amarillo | GPIO 33 |
| LED rojo | GPIO 25 |
| Buzzer | GPIO 26 |
| Botón | GPIO 27 |
| Sensor PIR (`main.py`) | GPIO 15 |
| Sensor IR (`programa_esp32.py`) | GPIO 15 |

**Nota:** `main.py` y `programa_esp32.py` son variantes del programa. Se debe seleccionar el archivo correspondiente al sensor utilizado en el montaje físico.

## Tecnologías utilizadas

- **MicroPython:** programación del ESP32.
- **Python:** desarrollo del servidor y procesos auxiliares.
- **Flask:** framework para el servidor web.
- **Paho MQTT:** comunicación MQTT desde Python.
- **Mosquitto:** broker MQTT.
- **MongoDB:** almacenamiento de información.
- **HTML y CSS:** desarrollo de la interfaz web.

## Requisitos

Para ejecutar el servidor se necesita:

1. Python 3 instalado.
2. MongoDB en ejecución.
3. Mosquitto instalado y configurado.
4. Las siguientes librerías de Python:
   - Flask
   - PyMongo
   - Paho MQTT

Instalar las dependencias mediante:

```bash
python -m pip install Flask pymongo paho-mqtt
```

Para el ESP32 se requiere:

- Firmware MicroPython.
- Módulo `umqtt.simple` disponible en el dispositivo.
- Conexión WiFi.
- Componentes electrónicos correctamente conectados.

## Configuración e instalación

### 1. Configurar MongoDB

El archivo `DashboardIoT/conexion.py` utiliza por defecto la siguiente dirección:

```text
mongodb://localhost:27017/
```

La base de datos utilizada es:

```text
iot_seguridad
```

Si MongoDB se encuentra en otro equipo, se debe modificar la dirección de conexión correspondiente.

### 2. Configurar Mosquitto

El proyecto incluye el archivo `mosquitto_prueba.conf`, que contiene una configuración de prueba:

```conf
listener 1883 0.0.0.0
allow_anonymous true
```

Esta configuración permite conexiones sin autenticación. Está destinada únicamente a pruebas y no debe exponerse a Internet.

Para un entorno real se recomienda configurar autenticación, permisos por tópico y cifrado TLS.

### 3. Configurar el ESP32

Antes de cargar el programa, se deben configurar los siguientes parámetros:

- Nombre de la red WiFi (SSID).
- Contraseña de la red WiFi.
- Dirección IP del equipo donde se ejecuta Mosquitto.
- Pines de los sensores y componentes, según el montaje.

El broker utiliza el puerto MQTT `1883` en la configuración de ejemplo.

**Importante:** No publicar credenciales reales dentro del repositorio.

### 4. Ejecutar el servidor y el receptor MQTT

Desde una terminal, ingresar a la carpeta `DashboardIoT`:

```bash
cd DashboardIoT
```

Iniciar el receptor de eventos MQTT:

```bash
python mqtt_listener.py
```

En otra terminal, desde la misma carpeta, ejecutar el servidor Flask:

```bash
python app.py
```

La aplicación estará disponible en:

```text
http://127.0.0.1:5000
```

### 5. Cargar el programa en el ESP32

1. Instalar MicroPython en el ESP32.
2. Configurar las credenciales WiFi y la dirección del broker MQTT.
3. Seleccionar `main.py` para el montaje con sensor PIR o `programa_esp32.py` para la variante con sensor IR.
4. Cargar el archivo seleccionado en el ESP32.
5. Ejecutar el programa y comprobar la conexión WiFi y MQTT.

## Comunicación MQTT

La comunicación entre el ESP32 y el servidor se realiza mediante el protocolo MQTT.

Los tópicos utilizados en el flujo principal son:

| Tópico | Dirección | Función |
|---|---|---|
| `proyecto/esp32` | ESP32 → Servidor | Publicación de eventos. |
| `proyecto/esp32/comandos` | Servidor → ESP32 | Recepción de órdenes de control. |

### Comandos disponibles

El ESP32 reconoce las siguientes órdenes:

- `ARMAR`: activa el sistema de seguridad.
- `DESARMAR`: desactiva el sistema de seguridad.

### Eventos generados

Entre los mensajes que pueden ser publicados por el dispositivo se encuentran:

- `ALARMA ACTIVADA`
- `MOVIMIENTO DETECTADO`
- `OBJETO DETECTADO`

## Funcionamiento del dashboard

El dashboard web permite supervisar y controlar el sistema de seguridad IoT desde un navegador.

Entre sus funcionalidades principales se encuentran:

- Visualización del estado general del sistema.
- Consulta del estado del objeto y del área.
- Visualización del historial de eventos.
- Consulta de información de telemetría disponible.
- Control remoto mediante los botones ARMAR y DESARMAR.
- Consulta del historial de comandos registrados.

La interfaz actualiza la información automáticamente cada tres segundos.

Grupo: 1GS134.

Grupo de trabajo 2
