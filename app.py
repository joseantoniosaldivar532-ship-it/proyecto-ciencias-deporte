
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials

# Configuración de la página
st.set_page_config(
    page_title="Departamento de Ciencias del Deporte",
    page_icon="🏆",
    layout="wide"
)
# Actualizar el tablero cada 30 segundos
st_autorefresh(interval=30000, key="actualizacion_tablero")
# Conexión con Google Sheets
ARCHIVO_CREDENCIALES = "credenciales/credenciales.json"

ALCANCES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

ID_HOJA = "1TaT9pacslUlYRrTxuAZZ-JkGrnA7HeWdrSVNsZqirH0"

@st.cache_data(ttl=30)
def obtener_datos():
    try:
        datos_credenciales = dict(st.secrets["gcp_service_account"])
        credenciales = Credentials.from_service_account_info(
            datos_credenciales,
            scopes=ALCANCES
        )
    except Exception:
        credenciales = Credentials.from_service_account_file(
            ARCHIVO_CREDENCIALES,
            scopes=ALCANCES
        )

    cliente = gspread.authorize(credenciales)
    hoja = cliente.open_by_key(ID_HOJA).sheet1
    datos = hoja.get_all_records()

    return pd.DataFrame(datos)

    cliente = gspread.authorize(credenciales)
    hoja = cliente.open_by_key(ID_HOJA).sheet1
    datos = hoja.get_all_records()

    return pd.DataFrame(datos)

# Título
st.title("🏆 Departamento de Ciencias del Deporte")
st.subheader("Sistema de Evaluación y Análisis del Rendimiento Deportivo")

st.divider()

# Obtener datos
try:
    df = obtener_datos()

    if df.empty:
        st.warning("Todavía no hay participantes registrados.")
        st.stop()

    # Limpiar nombres de columnas
    df.columns = df.columns.str.strip()

    # Renombrar columnas
    df = df.rename(columns={
        "Marca temporal": "fecha",
        "Código del participante.": "participante",
        "Resultado del salto vertical CMJ (centímetros).": "cmj_cm",
        "Resultado del CMJ en plataforma (Newtons/kg).": "cmj_plataforma",
        "Resultado de dinamometría manual (kilogramos).": "dinamometria",
        "Tiempo obtenido en la prueba 5-10-5 (segundos).": "agilidad_5_10_5"
    })

    pruebas = [
        "cmj_cm",
        "cmj_plataforma",
        "dinamometria",
        "agilidad_5_10_5"
    ]

    # Convertir resultados a números
    for prueba in pruebas:
        df[prueba] = pd.to_numeric(df[prueba], errors="coerce")

    # Invertir tiempo: menor tiempo = mejor rendimiento
    df["agilidad_5_10_5"] = -df["agilidad_5_10_5"]

    # Calcular Z-Scores
    if len(df) >= 2:
        for prueba in pruebas:
            desviacion = df[prueba].std()

            if desviacion > 0:
                df["Z_" + prueba] = (
                    df[prueba] - df[prueba].mean()
                ) / desviacion
            else:
                df["Z_" + prueba] = 0

        columnas_z = ["Z_" + prueba for prueba in pruebas]
        df["indice_deportivo"] = df[columnas_z].mean(axis=1)

    else:
        df["indice_deportivo"] = 0

    # Indicadores
    col1, col2, col3 = st.columns(3)

    col1.metric("Participantes", len(df))
    col2.metric("Pruebas físicas", len(pruebas))
    col3.metric("Sistema", "Conectado")

    st.divider()

    # Ranking
    st.header("🏅 Ranking deportivo")

    ranking = df.sort_values(
        "indice_deportivo",
        ascending=False
    ).copy()

    ranking["Posición"] = range(1, len(ranking) + 1)

    st.dataframe(
        ranking[["Posición", "participante", "indice_deportivo"]],
        use_container_width=True,
        hide_index=True
    )

    # Resultados originales
    st.header("📋 Resultados de las pruebas")

    st.dataframe(
        df[["participante"] + pruebas],
        use_container_width=True,
        hide_index=True
    )

    st.success("Conexión con Google Sheets realizada correctamente.")
    # Gráfico de radar: comparación individual contra la media general
    st.divider()
    st.header("📊 Evaluación individual del rendimiento")

    participantes = df["participante"].astype(str).unique().tolist()

    seleccionado = st.selectbox(
        "Selecciona un participante:",
        participantes
    )

    # Seleccionar los datos del participante
    datos_individuales = df[
        df["participante"].astype(str) == seleccionado
    ]

       # Calcular Z-Scores para comparar las cuatro pruebas
    datos_z = df[pruebas].copy()

    for prueba in pruebas:
        media = datos_z[prueba].mean()
        desviacion = datos_z[prueba].std()

        if desviacion > 0:
            datos_z[prueba] = (datos_z[prueba] - media) / desviacion
        else:
            datos_z[prueba] = 0

    # Obtener resultados Z del participante seleccionado
    valores_individuales = datos_z.loc[
        datos_individuales.index, pruebas
    ].mean()

    # La media general de los Z-Scores es cero
    promedios = pd.Series(0, index=pruebas)

    # Crear gráfico
    import plotly.graph_objects as go

    etiquetas = [
        "Salto vertical CMJ",
        "CMJ plataforma",
        "Dinamometría",
        "Agilidad 5-10-5"
    ]

    figura = go.Figure()

    figura.add_trace(go.Scatterpolar(
        r=valores_individuales.values.tolist(),
        theta=etiquetas,
        fill="toself",
        name="Participante seleccionado"
    ))

    figura.add_trace(go.Scatterpolar(
        r=promedios.values.tolist(),
        theta=etiquetas,
        fill="toself",
        name="Media general"
    ))

    figura.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True
            )
        ),
        showlegend=True,
        title="Comparación del rendimiento físico"
    )

    st.plotly_chart(figura, use_container_width=True)
except Exception as error:
    st.error("No se pudo conectar o procesar la información.")
    st.exception(error)
