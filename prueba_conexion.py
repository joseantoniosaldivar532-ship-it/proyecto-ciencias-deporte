print("Hola, Python está funcionando correctamente")

import gspread
from google.oauth2.service_account import Credentials

ARCHIVO_CREDENCIALES = "credenciales/credenciales.json"

ALCANCES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

credenciales = Credentials.from_service_account_file(
    ARCHIVO_CREDENCIALES,
    scopes=ALCANCES
)

cliente = gspread.authorize(credenciales)
# Abrir Google Sheets
ID_HOJA = "1TaT9pacslUlYRrTxuAZZ-JkGrnA7HeWdrSVNsZqirH0"

hoja = cliente.open_by_key(ID_HOJA)

print("¡Google Sheets conectado correctamente!")
print("Nombre de la hoja:", hoja.title)

print("¡Conexión con Google exitosa!")
import os

ruta = "credenciales/credenciales.json"

if os.path.exists(ruta):
    print("¡Credenciales encontradas!")
else:
    print("No se encontró el archivo")
    # Leer los datos de Google Sheets
datos = hoja.sheet1.get_all_records()

print("Datos recibidos desde Google Sheets:")
print(datos)