
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

# 1. Configurar las credenciales de Google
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

# 2. Conectar con Google Sheets
ID_HOJA = "1TaT9pacslUlYRrTxuAZZ-JkGrnA7HeWdrSVNsZqirH0"

hoja = cliente.open_by_key(ID_HOJA).sheet1

# 3. Obtener los datos
datos = hoja.get_all_records()

# 4. Convertir los datos a una tabla de Pandas
df = pd.DataFrame(datos)
# Limpiar los nombres de las columnas
df.columns = df.columns.str.strip()
# Cambiar los nombres por nombres más sencillos
df = df.rename(columns={
    "Marca temporal": "fecha",
    "Código del participante.": "participante",
    "Resultado del salto vertical CMJ (centímetros).": "cmj_cm",
    "Resultado del CMJ en plataforma (Newtons/kg).": "cmj_plataforma",
    "Resultado de dinamometría manual (kilogramos).": "dinamometria",
    "Tiempo obtenido en la prueba 5-10-5 (segundos).": "agilidad_5_10_5"
})
# Convertir la fecha a formato de fecha
df["fecha"] = pd.to_datetime(
    df["fecha"],
    format="%d/%m/%Y %H:%M:%S",
    errors="coerce"
)
# Preparar las pruebas para el análisis estadístico
pruebas = [
    "cmj_cm",
    "cmj_plataforma",
    "dinamometria",
    "agilidad_5_10_5"
]

# Convertir los resultados a valores numéricos
for prueba in pruebas:
    df[prueba] = pd.to_numeric(df[prueba], errors="coerce")

# Invertir la interpretación del tiempo:
# menor tiempo en 5-10-5 significa mejor rendimiento
df["agilidad_5_10_5"] = -df["agilidad_5_10_5"]

print("\nPRUEBAS PREPARADAS PARA EL ANALISIS:")
print(df[pruebas].to_string(index=False))
# Calcular Z-Scores cuando existan suficientes participantes
if len(df) >= 2:

    for prueba in pruebas:
        promedio = df[prueba].mean()
        desviacion = df[prueba].std()

        if desviacion > 0:
            df["Z_" + prueba] = (
                df[prueba] - promedio
            ) / desviacion
        else:
            df["Z_" + prueba] = 0

    # Calcular índice deportivo
    columnas_z = ["Z_" + prueba for prueba in pruebas]

    df["indice_deportivo"] = df[columnas_z].mean(axis=1)

    print("\nRANKING DEPORTIVO:")
    print(
        df[["participante", "indice_deportivo"]]
        .sort_values("indice_deportivo", ascending=False)
        .to_string(index=False)
    )

else:
    print("\nSe necesitan al menos 2 participantes para calcular los Z-Scores.")
# 5. Mostrar los resultados
print("\nCONEXIÓN EXITOSA")
print("\nTABLA DE RESULTADOS DEPORTIVOS:")
print(df.to_string(index=False))

# 6. Mostrar información general
print("\nINFORMACIÓN DE LOS DATOS:")
df.info()
