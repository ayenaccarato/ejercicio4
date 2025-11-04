# --- MIS DATOS ---
'''
Apellido y Nombre: Naccarato Ayelen
Legajo: 15273/5

'''

from web3 import Web3
import json
import time
from dotenv import load_dotenv
import os
import datetime

# --- CONFIGURACIÓN DE CONEXIÓN ---
load_dotenv()

PROVIDER_URL = os.getenv("WEB3_PROVIDER_URL")
CONTRACT_ADDRESS = Web3.to_checksum_address("0xcF30b5330FEC831D0645D1DC608aC7474C01DD6b")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
ACCOUNT_ADDRESS = Web3.to_checksum_address("0x151887882d385f3afe6fcaa901dc8e88fe7463df")

# Conectar al nodo
w3 = Web3(Web3.HTTPProvider(PROVIDER_URL))
print("Conectado:", w3.is_connected())
    
with open("tareas_abi.json", "r") as f:
    ABI = json.load(f)

# Crear instancia del contrato
contrato = w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)

# --- FUNCIONES DE INTERACCIÓN ---

def agregar_tarea(titulo, prioridad):
    tx = contrato.functions.agregarTarea(titulo, prioridad).build_transaction({
        'from': ACCOUNT_ADDRESS,
        'nonce': w3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        'gas': 3000000,
        'gasPrice': w3.to_wei('5', 'gwei')
    })
    firmado = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(firmado.raw_transaction)
    print("⏳ Esperando confirmación...")
    recibo = w3.eth.wait_for_transaction_receipt(tx_hash)
    print("✅ Tarea agregada. Hash:", tx_hash.hex())


def actualizar_tarea(id_tarea, nuevo_titulo, nueva_prioridad):
    tx = contrato.functions.actualizarTarea(id_tarea, nuevo_titulo, nueva_prioridad).build_transaction({
        'from': ACCOUNT_ADDRESS,
        'nonce': w3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        'gas': 3000000,
        'gasPrice': w3.to_wei('5', 'gwei')
    })
    firmado = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(firmado.raw_transaction)
    print("⏳ Esperando actualización...")
    recibo = w3.eth.wait_for_transaction_receipt(tx_hash)
    print("Tarea actualizada:", tx_hash.hex())


def cambiar_estado(id_tarea, nuevo_estado):
    """
    Estado: 0 = Pendiente, 1 = EnCurso, 2 = Completada
    """
    tx = contrato.functions.cambiarEstado(id_tarea, nuevo_estado).build_transaction({
        'from': ACCOUNT_ADDRESS,
        'nonce': w3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        'gas': 3000000,
        'gasPrice': w3.to_wei('5', 'gwei')
    })
    firmado = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(firmado.raw_transaction)
    print("⏳ Esperando cambio...")
    recibo = w3.eth.wait_for_transaction_receipt(tx_hash)
    print("Estado cambiado:", tx_hash.hex())


def eliminar_tarea(id_tarea):
    tx = contrato.functions.eliminarTarea(id_tarea).build_transaction({
        'from': ACCOUNT_ADDRESS,
        'nonce': w3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        'gas': 3000000,
        'gasPrice': w3.to_wei('5', 'gwei')
    })
    firmado = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(firmado.raw_transaction)
    print("⏳ Esperando confirmación...")
    recibo = w3.eth.wait_for_transaction_receipt(tx_hash)
    print("Tarea eliminada:", tx_hash.hex())


def listar_tareas(offset=0, limit=10, prioridad=None, estado=None):
    filtro_prioridad = prioridad if prioridad else 0
    filtro_estado = estado if estado else 0
    filtro_por_prioridad = prioridad is not None
    filtro_por_estado = estado is not None

    tareas = contrato.functions.listaDeTareas(
        offset,
        limit,
        filtro_prioridad,
        filtro_estado,
        filtro_por_prioridad,
        filtro_por_estado
    ).call({'from': ACCOUNT_ADDRESS})

    print("📋 Lista de tareas:")
    for t in tareas:
        fecha_legible = datetime.datetime.fromtimestamp(t[4])
        print(f"ID: {t[0]} | Título: {t[1]} | Prioridad: {t[2]} | Estado: {t[3]} | Fecha: {fecha_legible}")


# --- ESCUCHAR EVENTOS ---
def escuchar_eventos():
    print("🎧 Escuchando eventos del contrato...")
    event_agregar = contrato.events.AgregarTarea.create_filter(fromBlock='latest')
    event_modificar = contrato.events.ModificarTarea.create_filter(fromBlock='latest')
    event_estado = contrato.events.CambiarEstado.create_filter(fromBlock='latest')
    event_eliminar = contrato.events.EliminarTarea.create_filter(fromBlock='latest')

    while True:
        for event in event_agregar.get_new_entries():
            print(f"🟢 Nueva tarea agregada: {event['args']}")
        for event in event_modificar.get_new_entries():
            print(f"🟠 Tarea modificada: {event['args']}")
        for event in event_estado.get_new_entries():
            print(f"🔵 Estado cambiado: {event['args']}")
        for event in event_eliminar.get_new_entries():
            print(f"🔴 Tarea eliminada: {event['args']}")
        time.sleep(2)

# --- DATOS PARA PRUEBAS ---
#agregar_tarea("Terminar ejercicio de entrega", 2)

#actualizar_tarea(1, "Informe actualizado", 1)

#cambiar_estado(1, 2)

#eliminar_tarea(1)

# Listar todas las tareas (primeras 10)
listar_tareas()

# Listar las primeras 5 tareas con prioridad 2
#listar_tareas(offset=0, limit=5, prioridad=2)

# Listar tareas completadas (estado = 2)
#listar_tareas(offset=0, limit=10, estado=2)

#escuchar_eventos()




