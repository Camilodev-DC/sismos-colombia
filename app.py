import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

# --- OPTIMIZACIÓN DE MEMORIA (Caché) ---
@st.cache_data
def load_and_preprocess_data():
    if os.path.exists("data/sismos_procesados.csv"):
        df_raw = pd.read_csv("data/sismos_procesados.csv")
        source = "procesados"
    else:
        df_raw = pd.read_csv("data/sismos_colombia.csv")
        source = "crudos"
        
        # --- ESTADO INICIAL COMPLETO (Sismos de todo el Norte de Suramérica y Centroamérica) ---
        # Asignación simple de país (Vectorizada)
        condiciones_pais = [
            df_raw['place'].str.lower().str.contains('colombia', na=False),
            df_raw['place'].str.lower().str.contains('venezuela', na=False),
            df_raw['place'].str.lower().str.contains('ecuador', na=False),
            df_raw['place'].str.lower().str.contains('panama', na=False) | df_raw['place'].str.lower().str.contains('panamá', na=False)
        ]
        opciones_pais = ['🇨🇴 Colombia', '🇻🇪 Venezuela', '🇪🇨 Ecuador', '🇵🇦 Panamá']
        df_raw['country'] = np.select(condiciones_pais, opciones_pais, default='Otras Regiones')
        
    # --- Lógica de Regiones Vectorizada Ultra Rápida (np.select) ---
    condiciones_region = [
        (df_raw['country'] == '🇨🇴 Colombia') & (df_raw['latitude'] > 8),
        (df_raw['country'] == '🇨🇴 Colombia') & (df_raw['latitude'] < 3),
        (df_raw['country'] == '🇨🇴 Colombia'), # El resto que no cumplió arriba
        (df_raw['country'] == '🇪🇨 Ecuador') & (df_raw['latitude'] > 0),
        (df_raw['country'] == '🇪🇨 Ecuador'), # Menor a 0
        (df_raw['country'] == '🇻🇪 Venezuela') & (df_raw['latitude'] > 10.5),
        (df_raw['country'] == '🇻🇪 Venezuela'), # Menor a 10.5
        (df_raw['country'] == '🇵🇦 Panamá') & (df_raw['longitude'] > -80),
        (df_raw['country'] == '🇵🇦 Panamá') # Menor a -80
    ]
    
    opciones_region = [
        "Norte", "Sur", "Centro", 
        "Norte (Línea Equinoccial)", "Sur", 
        "Costa Caribe", "Interior", 
        "Canal y Este", "Oeste (Chiriquí)"
    ]
    
    df_raw['region'] = np.select(condiciones_region, opciones_region, default="Única")
    df_raw['time'] = pd.to_datetime(df_raw['time']) # Parseamos fechas aquí 1 sola vez
    
    return df_raw, source

# Configuración de la página
st.set_page_config(
    page_title="Sismicidad Colombia - CRISP-DM",
    page_icon=":earth_americas:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados para un look "Deep Earth & Neon Tech"
st.markdown("""
    <style>
    .main {
        background-color: #0b0f14;
    }
    .stMetric {
        background-color: #1c222d;
        padding: 15px;
        border-radius: 12px;
        border-left: 5px solid #2ecc71;
    }
    h1, h2, h3 {
        color: #2ecc71;
        font-family: 'Inter', sans-serif;
    }
    /* Forzar color verde en botones primarios */
    .stButton > button[kind="primary"] {
        background-color: #2ecc71;
        border-color: #2ecc71;
        color: #0b0f14;
        font-weight: bold;
    }
    .stButton > button[kind="secondary"] {
        border-color: #1c222d;
        background-color: #141921;
        color: #8892b0;
    }
    /* Estilizar botones de navegación */
    .stButton > button {
        border-radius: 12px;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        border-color: #3498db !important;
        color: #3498db !important;
    }
    /* Estilo para botones cuadrados en cuadrícula */
    div[data-testid="stVerticalBlock"] > div.element-container:has(iframe) {
        display: none;
    }
    .grid-btn button {
        height: 80px !important;
        width: 100% !important;
        font-size: 1.2rem !important;
        flex-direction: column !important;
        gap: 10px !important;
    }
    </style>
    """, unsafe_allow_html=True)

# Título Principal
st.title(" Análisis de zonas sísmicas en Colombia")
st.markdown("---")

# Mapeo de fases y títulos ("Wizard UI")
fases = [
    ("¿Qué pasa aquí?", "Fase 1: Entendimiento de Negocio"),
    ("¿Qué tenemos?", "Fase 2: Entendimiento de los Datos"),
    ("¿Cómo lo arreglamos?", "Fase 3: Preparación de Datos"),
    ("¿Qué aprendió la máquina?", "Fase 4: Modelado"),
    ("¿Qué tan bien lo hizo?", "Fase 5: Evaluación"),
    ("¿Cómo lo predecimos?", "Fase 6: Despliegue")
]

# Inicializar estado para la navegación
if 'step' not in st.session_state:
    st.session_state.step = 0

# Barra de navegación superior
st.markdown("### Ruta del Proyecto (CRISP-DM)")
cols = st.columns(len(fases))

# Función para cambiar de fase (on_click)
def cambiar_fase(i):
    st.session_state.step = i

for i, (titulo, subtitulo) in enumerate(fases):
    with cols[i]:
        # Determinar el tipo (primary para el activo, secondary para los demás)
        tipo = "primary" if st.session_state.step == i else "secondary"
        
        st.button(
            titulo, 
            key=f"btn_{i}", 
            type=tipo, 
            use_container_width=True, 
            help=subtitulo,
            on_click=cambiar_fase,
            args=(i,)
        )
        
        # Etiqueta de fase ahora debajo del botón
        st.markdown(f"""
            <p style='text-align: center; font-size: 0.75rem; color: #888; margin-top: -10px; text-transform: uppercase; font-weight: bold;'>
                Fase {i+1}
            </p>
        """, unsafe_allow_html=True)

st.markdown(f"<p style='text-align: center; color: #2ecc71; font-size: 2em; margin-top: 10px; margin-bottom: 30px;'><b>📍{fases[st.session_state.step][1]}</b></p>", unsafe_allow_html=True)

step_index = st.session_state.step

# Importar Fases Modulares
from src.phases.fase1_negocio import mostrar_fase_1
from src.phases.fase2_datos import mostrar_fase_2
from src.phases.fase3_preparacion import mostrar_fase_3
from src.phases.fase4_modelado import mostrar_fase_4
from src.phases.fase5_evaluacion import mostrar_fase_5

# Configuración de página
st.set_page_config(page_title="Zonificación Sísmica IA", layout="wide", page_icon="🌋")

# --- ESTADO DE LA APLICACIÓN ---
STEPS = {
    0: "🌐 Inicio",
    1: "🏛️ Fase 1: Negocio",
    2: "📊 Fase 2: Datos",
    3: "🧹 Fase 3: Preparación",
    4: "🤖 Fase 4: Modelado",
    5: "📈 Fase 5: Evaluación",
    6: "🚀 Fase 6: Despliegue"
}

# Carga Inteligente Global para Fases 2 y 3
df_global, source_type_global = load_and_preprocess_data()

if step_index == 0:
    mostrar_fase_1()
elif step_index == 1:
    mostrar_fase_2(df_global)
elif step_index == 2:
    mostrar_fase_3(df_global, source_type_global)
elif step_index == 3:
    mostrar_fase_4()
elif step_index == 4:
    mostrar_fase_5()
else:
    st.write(f"En construcción: {STEPS[step_index]}")

# Footer
st.markdown("---")
st.markdown("¿Por qué has bajado tanto? Aquí no hay nada... ¿o sí? ")
