from pymongo import MongoClient

cliente = MongoClient("mongodb://localhost:27017/")

db = cliente["iot_seguridad"]

eventos = db["eventos"]
usuarios = db["usuarios"]
dispositivos = db["dispositivos"]
estados = db["estados"]
telemetria = db["telemetria"]
reglas = db["reglas"]
comandos = db["comandos"]