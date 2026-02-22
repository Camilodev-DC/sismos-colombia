import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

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

if step_index == 0:
    st.subheader("🇨🇴 Colombia: El Enigma de la Triple Unión")
    st.markdown("""
    Aunque sabemos que Colombia se mueve constantemente, no existe un mapa dictado por la naturaleza que nos diga exactamente dónde termina una zona sísmica y empieza otra. Históricamente, estas zonas se han definido por criterios humanos y geológicos subjetivos.

    Aprovechando la **Triple Unión** de placas y el fenómeno del **Nido de Bucaramanga**, nos planteamos el reto de utilizar datos instrumentales para dibujar este mapa de forma objetiva:
    
    **¿Es posible identificar automáticamente zonas sísmicas diferenciadas utilizando solo datos instrumentales para eliminar sesgos en la gestión del riesgo?**
    """)

    with st.expander("⚠️ Concepto Clave: ¿Todos los sismos son peligrosos?"):
        st.write("""
        **No necesariamente.** La peligrosidad de un sismo no depende de un solo factor, sino de la combinación de varios:
        
        1.  **La Energía (Magnitud):** Sismos muy pequeños liberan poca energía y son casi imperceptibles.
        2.  **El Suelo:** No es lo mismo un sismo en roca sólida que en suelos blandos o arenosos, los cuales pueden amplificar las ondas y causar más daño.
        3.  **La Ubicación y Profundidad:** Un sismo muy fuerte pero a gran profundidad puede ser menos destructivo que uno moderado muy cerca de la superficie.
        
        Para entender esto, los expertos usan dos medidas distintas:
        *   **Magnitud:** Mide la energía liberada en el origen (es un número único para cada sismo).
        *   **Intensidad:** Mide los efectos y daños en un lugar específico (varía según dónde te encuentres).
        """)

    st.markdown("---")

    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🎯 Objetivos y Estrategia")
        st.info("""
        - **Específico:** Agrupar sismos mediante algoritmos de **Clustering**.
        - **Medible:** Usar métricas de validación como el Coeficiente de Silueta.
        - **Alcanzable:** Usaremos datos históricos detallados del USGS.
        - **Relevante:** Aporta a la caracterización de amenaza sísmica nacional.
        """)
        
        with st.expander("🤖 ¿Por qué Aprendizaje No Supervisado?"):
            st.write("""
            Utilizamos **Clustering** porque no buscamos predecir un valor conocido, sino **descubrir estructuras ocultas**. 
            Al no tener "etiquetas" definitivas de las zonas sísmicas, dejamos que la máquina agrupe los datos por su 
            similitud intrínseca (cercanía, profundidad y energía), eliminando sesgos humanos en la delimitación.
            """)
    
    with col2:
        st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Fallas_activas_de_Colombia.png/400px-Fallas_activas_de_Colombia.png", 
                 caption="Mapa de fallas en Colombia (Referencia)")

    st.markdown("---")
    
    # Nueva sección: Stakeholders, Hipótesis y Alcance
    col_u, col_h, col_s = st.columns(3)
    
    with col_u:
        st.subheader("👥 Stakeholders")
        st.info("""
        Desde autoridades de Gestión de Riesgo (UNGRD) hasta planificadores urbanos, estos resultados permiten priorizar normativas de construcción en las zonas de mayor amenaza identificada.
        """)

    with col_h:
        st.subheader("🔮 Hipótesis")
        st.success("""
        Nuestra hipótesis es que los datos revelarán entre **5 y 8 zonas diferenciadas**, considerando las variantes de nuestras cordilleras y costas frente a la profundidad de los eventos.
        """)

    with col_s:
        st.subheader("🛑 Alcance")
        st.warning("""
        - **Análisis Espacial:** Caracterización objetiva del "dónde".
        - **NO Predicción:** La ciencia actual no permite predecir el "cuándo".
        - **Fuente:** Registros oficiales USGS (2010-2025).
        """)

elif step_index == 1:
    st.header("🔍 " + fases[1][1])
    
    try:
        # Prioridad a los datos procesados con EEZ (Ultra Mar)
        if os.path.exists("data/sismos_procesados.csv"):
            df = pd.read_csv("data/sismos_procesados.csv")
            st.toast("🌎 Datos geolocalizados con precisión de Ultra Mar (EEZ)", icon="🚢")
        else:
            df = pd.read_csv("data/sismos_colombia.csv")
            # Fallback a lógica simple si no se ha corrido el script geoespacial
            def assign_country_simple(place):
                p = str(place).lower()
                if 'colombia' in p: return '🇨🇴 Colombia'
                if 'venezuela' in p: return '🇻🇪 Venezuela'
                if 'ecuador' in p: return '🇪🇨 Ecuador'
                return 'Otras Regiones'
            df['country'] = df['place'].apply(assign_country_simple)

        # Lógica de Regiones Universal
        def get_region(row):
            country = row['country']
            lat = row['latitude']
            
            if country == '🇨🇴 Colombia':
                if lat > 8: return "Norte"
                if lat < 3: return "Sur"
                return "Centro"
            elif country == '🇪🇨 Ecuador':
                return "Norte (Línea Equinoccial)" if lat > 0 else "Sur"
            elif country == '🇻🇪 Venezuela':
                return "Costa Caribe" if lat > 10.5 else "Interior"
            elif country == '🇵🇦 Panamá':
                return "Canal y Este" if row['longitude'] > -80 else "Oeste (Chiriquí)"
            return "Única"
        
        df['region'] = df.apply(get_region, axis=1)
        
        # Crear los 4 niveles/secciones solicitados (CRISP-DM Puro)
        tab1, tab2, tab3 = st.tabs([
            "🧱 Contexto Espacial y Calidad de Datos", 
            "🧪 Exploración Multidimensional", 
            "📉 Diagnóstico Estadístico"
        ])
        
        with tab1:
            st.subheader("🛠️ Auditoría Técnica del Dataset")
            st.write("En esta etapa validamos la integridad y estructura de los datos crudos antes del análisis científico.")
            
            # Métricas Técnicas
            df['time'] = pd.to_datetime(df['time'])
            col_t1, col_t2, col_t3 = st.columns(3)
            col_t1.metric("Total Registros", f"{len(df):,}")
            col_t2.metric("Columnas", f"{len(df.columns)}")
            col_t3.metric("Valores Nulos", f"{df.isna().sum().sum()}")
            
            st.markdown("---")
            
            # Distribución por País
            st.write("📊 **Volumen de Datos por Región**")
            counts_country = df['country'].value_counts().reset_index()
            counts_country.columns = ['País', 'Registros']
            fig_country = px.bar(counts_country, x='País', y='Registros', 
                                 text_auto=True, template="plotly_dark",
                                 color='Registros', color_continuous_scale='Viridis')
            fig_country.update_layout(height=300, margin=dict(l=0,r=0,t=20,b=0), coloraxis_showscale=False)
            st.plotly_chart(fig_country, use_container_width=True)
            
            st.markdown("---")
            
            # Análisis de Salud de Datos
            c_nulls, c_dict = st.columns([1, 2])
            with c_nulls:
                st.write("🧩 **Integridad por Columna**")
                total_rows = len(df)
                nulls = df.isna().sum().reset_index()
                nulls.columns = ['Columna', 'Nulos']
                nulls = nulls[nulls['Nulos'] > 0] 
                if not nulls.empty:
                    nulls['%'] = (nulls['Nulos'] / total_rows * 100).round(1)
                    st.dataframe(nulls, use_container_width=True, hide_index=True)
                else:
                    st.success("✅ ¡Dataset limpio! No hay nulos.")
            
            with c_dict:
                st.write("� **Diccionario de Términos**")
                diccionario_datos = {
                    "Variable": ["depth", "mag", "magType", "nst", "gap", "dmin", "rms", "place", "horizontalError", "depthError", "magError"],
                    "Tipo": ["float", "float", "string", "float", "float", "float", "float", "string", "float", "float", "float"],
                    "Descripción": [
                        "Profundidad del hipocentro (km)",
                        "Magnitud del sismo",
                        "Tipo de magnitud (mb, mww, ml, etc.)",
                        "Número de estaciones que registraron el sismo",
                        "Brecha azimutal (grados) — cobertura de estaciones",
                        "Distancia a la estación más cercana (grados)",
                        "Error RMS de la localización (segundos)",
                        "Descripción textual de la ubicación",
                        "Error horizontal de localización (km)",
                        "Error en profundidad (km)",
                        "Error en magnitud"
                    ]
                }
                df_dict = pd.DataFrame(diccionario_datos)
                st.dataframe(df_dict, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            st.write("📋 **Vista Previa de los Datos Crudos (Top 100)**")
            st.dataframe(df.head(100), use_container_width=True)

        with tab2:
            st.subheader("🧪 Centro de Exploración Sísmica")
            
            # --- LÓGICA DE FILTRADO (Background) ---
            if 'selected_country' not in st.session_state: st.session_state.selected_country = '🇨🇴 Colombia'
            if 'y_idx' not in st.session_state: st.session_state.y_idx = -1
            
            # Filtro base por País
            df_c = df[df['country'] == st.session_state.selected_country].copy()
            df_c['time'] = pd.to_datetime(df_c['time'])
            años_list = sorted(df_c['time'].dt.year.unique().tolist(), reverse=True)
            
            # Selector de Año (Valor actual)
            selected_year = "Todos" if st.session_state.y_idx == -1 or not años_list else años_list[st.session_state.y_idx]
            df_y = df_c if selected_year == "Todos" else df_c[df_c['time'].dt.year == int(selected_year)]
            
            # Selector de Zona (Valor actual)
            regiones_avail = sorted(df_y['region'].unique().tolist())
            current_region = st.session_state.get('sel_z_p2', 'Todas')
            if current_region != 'Todas' and current_region in regiones_avail:
                df_final = df_y[df_y['region'] == current_region]
            else:
                df_final = df_y

            # --- 1. MÉTRICAS (Enfoque Urbano) ---
            if not df_final.empty:
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Eventos Registrados", f"{len(df_final):,}")
                sismos_criticos = (df_final['mag'] >= 5.0).sum()
                m2.metric("Sismos Críticos (Mag ≥5)", f"{sismos_criticos}", help="Sismos capaces de causar daño estructural en edificaciones no reforzadas.")
                m3.metric("Prof. Más Peligrosa", f"{df_final['depth'].min():.1f} km", help="La menor profundidad registrada. A menor profundidad, mayor es el impacto en la superficie.")
                
                # Para urbanismo, <30km se considera muy superficial y muy peligroso
                sup_p = (df_final['depth'] <= 30).sum() / len(df_final) * 100
                m4.metric("% Riesgo Superficial (<30km)", f"{sup_p:.1f}%")
            st.markdown("---")

            # --- 2. LAYOUT: MAPA (Izquierda) vs CONTROLES (Derecha) ---
            col_mapa, col_ctrls = st.columns([3, 1.2])

            with col_mapa:
                st.subheader("📍 Mapa de Amenaza Sísmica")
                if not df_final.empty:
                    fig_map = px.scatter_mapbox(
                        df_final, lat="latitude", lon="longitude", color="depth", size="mag",
                        color_continuous_scale=px.colors.diverging.RdYlGn[::-1], size_max=15, zoom=4.5,
                        mapbox_style="carto-darkmatter", hover_name="place",
                        hover_data={"mag":True, "depth":True, "region":True}
                    )
                    fig_map.update_layout(
                        margin={"r":0,"t":0,"l":0,"b":0}, paper_bgcolor="rgba(0,0,0,0)",
                        mapbox=dict(center=dict(lat=df_final['latitude'].mean(), lon=df_final['longitude'].mean()))
                    )
                    st.plotly_chart(fig_map, use_container_width=True)
                    
                    # --- 3. INSIGHTS URBANOS (Debajo del mapa) ---
                    st.markdown("#### ⚠️ Alertas de Planificación Urbana")
                    ci1, ci2 = st.columns(2)
                    
                    # 1. Proximidad a Capitales (Cálculo aproximado: 1 grado ~= 111 km)
                    capitales = {
                        '🇨🇴 Colombia': (4.6097, -74.0817), # Bogotá
                        '🇻🇪 Venezuela': (10.4806, -66.9036), # Caracas
                        '🇪🇨 Ecuador': (-0.1807, -78.4678), # Quito
                        '🇵🇦 Panamá': (8.9824, -79.5199) # Cd. de Panamá
                    }
                    
                    if st.session_state.selected_country in capitales:
                        lat_cap, lon_cap = capitales[st.session_state.selected_country]
                        df_final['dist_aprox'] = np.sqrt(
                            ((df_final['latitude'] - lat_cap) * 111)**2 + 
                            ((df_final['longitude'] - lon_cap) * 111 * np.cos(np.radians(lat_cap)))**2
                        )
                        sismos_cerca = (df_final['dist_aprox'] <= 50).sum()
                    else:
                        sismos_cerca = 0
                        
                    ci1.metric(
                        "🚨 Amenaza a Capital (<50km)", 
                        f"{sismos_cerca} eventos", 
                        help="Número de sismos ocurridos a menos de 50km de la ciudad capital (Alta criticidad poblacional)."
                    )
                    
                    # 2. Eventos Altamente Destructivos (Mag >= 5.0 Y Depth <= 30km)
                    destructivos = ((df_final['mag'] >= 5.0) & (df_final['depth'] <= 30)).sum()
                    ci2.metric(
                        "🏗️ Sismos Destructivos", 
                        f"{destructivos} eventos", 
                        help="Sismos con magnitud ≥ 5.0 y profundidad ≤ 30km. Requieren revisión estricta de códigos de construcción en la zona."
                    )
                else:
                    st.warning("No hay datos para esta selección.")

            with col_ctrls:
                st.write("🌍 **País**")
                countries = [('🇨🇴 Colombia', 'b1'), ('🇻🇪 Venezuela', 'b2'), 
                             ('🇪🇨 Ecuador', 'b3'), ('🇵🇦 Panamá', 'b4')]
                c1b, c2b = st.columns(2)
                for i, (name, k) in enumerate(countries):
                    t_col = c1b if i % 2 == 0 else c2b
                    if t_col.button(name, key=k, use_container_width=True,
                                   type="primary" if st.session_state.selected_country == name else "secondary"):
                        st.session_state.selected_country = name
                        st.rerun()

                st.write("📅 **Navegación Temporal**")
                cm, cy, cp = st.columns([1, 2, 1])
                with cm:
                    if st.button("➖", key="ym2", use_container_width=True):
                        if st.session_state.y_idx < len(años_list) - 1:
                             st.session_state.y_idx += 1
                             st.rerun()
                with cy:
                    if st.button(selected_year, key="yc2", use_container_width=True, type="primary" if selected_year != "Todos" else "secondary"):
                        st.session_state.y_idx = -1
                        st.rerun()
                with cp:
                    if st.button("➕", key="yp2", use_container_width=True):
                        if st.session_state.y_idx > 0: st.session_state.y_idx -= 1
                        elif st.session_state.y_idx == -1: st.session_state.y_idx = 0
                        st.rerun()

                if len(regiones_avail) > 1:
                    st.write("📍 **Zona**")
                    st.selectbox("Zona", ['Todas'] + regiones_avail, key="sel_z_p2", label_visibility="collapsed")

                st.markdown("<br>", unsafe_allow_html=True)
                st.write("📈 **Tendencia Agrupada**")
                if not df_final.empty:
                    df_t = df_final.copy()
                    df_t['ma'] = df_t['time'].dt.to_period('M').astype(str)
                    cts = df_t.groupby('ma').size().reset_index(name='e')
                    fsp = px.line(cts, x='ma', y='e', template="plotly_dark", 
                                  labels={'ma': 'Mes', 'e': 'Sismos'})
                    fsp.update_traces(line_color='#e74c3c', line_width=2) # Color rojo para sensación de urbanismo/riesgo
                    fsp.update_layout(height=180, margin=dict(l=30, r=10, t=10, b=30),
                                     xaxis_visible=True, yaxis_visible=True,
                                     paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                     font=dict(size=10, color="#8892b0"))
                    st.plotly_chart(fsp, use_container_width=True, config={'displayModeBar': False})
                    
            st.markdown("---")
            
        
        with tab3:
            st.subheader("4. Diagnóstico Estadístico para Machine Learning")
            st.write("Antes de entrenar algoritmos, necesitamos entender cómo se relacionan las variables físicamente. Un algoritmo solo es tan bueno como los patrones subyacentes en los datos.")
            
            # --- SELECTOR DE PAÍS (Clonado de Tab 2) ---
            st.write("🌍 **Contexto Geográfico**")
            countries_tab3 = [('🇨🇴 Colombia', 'btn_col_t3'), ('🇻🇪 Venezuela', 'btn_ven_t3'), 
                              ('🇪🇨 Ecuador', 'btn_ecu_t3'), ('🇵🇦 Panamá', 'btn_pan_t3')]
            
            if 'selected_country' not in st.session_state:
                st.session_state.selected_country = 'Todos'
                
            c1_btn_t3, c2_btn_t3 = st.columns(2)
            for i, (name, key) in enumerate(countries_tab3):
                target_col = c1_btn_t3 if i % 2 == 0 else c2_btn_t3
                is_selected = st.session_state.selected_country == name
                if target_col.button(name, key=key, use_container_width=True,
                                  type="primary" if is_selected else "secondary"):
                    # Si ya estaba seleccionado, deseleccionar a 'Todos'
                    st.session_state.selected_country = 'Todos' if is_selected else name
                    st.rerun()

            if st.session_state.selected_country == 'Todos':
                st.info("📌 Mostrando análisis global (Todos los países). Haz clic en un país para filtrar.")
            else:
                if st.button("🌐 Ver Todos los Países", use_container_width=True):
                    st.session_state.selected_country = 'Todos'
                    st.rerun()

            st.markdown("---")
            
            # Lógica de filtrado
            # Lógica de filtrado
            if st.session_state.selected_country == 'Todos':
                df_eda = df.copy()
            else:
                df_eda = df[df['country'] == st.session_state.selected_country].copy()
                
            # --- 1. HEATMAP DE CORRELACIÓN ---
            st.markdown("#### 🌡️ Matriz de Correlación (Heatmap)")
            st.write("Calcula el Coeficiente de Pearson. Valores cercanos a 1 (rojo) indican correlación positiva fuerte; cercanos a -1 (azul), correlación negativa.")
            
            # Filtrar solo columnas numéricas que tengan sentido
            cols_num = ['latitude', 'longitude', 'depth', 'mag', 'gap', 'rms']
            df_num = df_eda[cols_num].dropna()
            
            if not df_num.empty and len(df_num) > 1:
                corr_matrix = df_num.corr()
                fig_heat = px.imshow(
                    corr_matrix, 
                    text_auto=True, 
                    aspect="auto",
                    color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1,
                    template="plotly_dark"
                )
                fig_heat.update_layout(height=400, margin=dict(l=0,r=0,t=30,b=0), paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_heat, use_container_width=True)
            else:
                st.warning("No hay suficientes datos numéricos para calcular correlaciones.")
            
            st.markdown("---")
            
            # --- 2. DISTRIBUCIONES (Histogramas) ---
            st.markdown("#### 📊 Análisis de Distribución")
            st.write("¿Cómo se reparten los sismos? Estos gráficos permiten ver la frecuencia de eventos por rangos.")
            c_dist1, c_dist2 = st.columns(2)
            
            with c_dist1:
                st.write("📈 **Histograma de Magnitud**")
                fig_mag = px.histogram(df_eda, x="mag", nbins=20, template="plotly_dark", 
                                       color_discrete_sequence=['#2ecc71'], marginal="box")
                fig_mag.update_layout(height=350, margin=dict(l=0,r=0,t=20,b=0), bargap=0.1)
                st.plotly_chart(fig_mag, use_container_width=True)
                
            with c_dist2:
                st.write("📉 **Histograma de Profundidad**")
                fig_depth = px.histogram(df_eda, x="depth", nbins=20, template="plotly_dark", 
                                         color_discrete_sequence=['#e74c3c'], marginal="box")
                fig_depth.update_layout(height=350, margin=dict(l=0,r=0,t=20,b=0), bargap=0.1)
                st.plotly_chart(fig_depth, use_container_width=True)

            st.markdown("---")
            
            # --- 3. ANÁLISIS BIVARIADO (SCATTER PLOT DINÁMICO) ---
            st.markdown("#### 🔬 Laboratorio Bivariado (Scatter Dinámico)")
            st.write("Selecciona dos variables para graficar. El color representa la Región y el tamaño representa la Magnitud.")
            
            # Manejo de estado para los selectores (Inicialización)
            if 'eje_x_tab3' not in st.session_state:
                st.session_state.eje_x_tab3 = 'Profundidad (depth)'
            if 'eje_y_tab3' not in st.session_state:
                st.session_state.eje_y_tab3 = 'Magnitud (mag)'
                
            # Funciones callback para presionar botones presets
            def set_preset(preset_x, preset_y):
                st.session_state.eje_x_tab3 = preset_x
                st.session_state.eje_y_tab3 = preset_y

            # --- BOTONES DE GRÁFICAS INTERESANTES (PRESETS) ---
            st.markdown("⚡ **Descubrimientos a un clic (Presets)**")
            c_p1, c_p2, c_p3 = st.columns(3)
            
            with c_p1:
                st.button("🌋 Profundidad vs Magnitud", use_container_width=True, help="¿Los sismos más profundos liberan más energía?",
                         on_click=set_preset, args=('Profundidad (depth)', 'Magnitud (mag)'))
            with c_p2:
                st.button("📡 Precisión de Red Geológica", use_container_width=True, help="Si hay más 'huecos' ciegos sin estaciones (gap), ¿aumenta el error (rms)?",
                         on_click=set_preset, args=('Brecha Estaciones (gap)', 'Error RMS (rms)'))
            with c_p3:
                st.button("🗺️ Corte Transversal (Benioff)", use_container_width=True, help="Perfil 2D de la placa tectónica hundiéndose en la tierra.",
                         on_click=set_preset, args=('Longitud', 'Profundidad (depth)'))

            st.markdown("<br>", unsafe_allow_html=True)
            
            c_sel1, c_sel2 = st.columns(2)
            opciones_ejes = {
                'Profundidad (depth)': 'depth', 
                'Magnitud (mag)': 'mag', 
                'Brecha Estaciones (gap)': 'gap', 
                'Error RMS (rms)': 'rms',
                'Latitud': 'latitude',
                'Longitud': 'longitude'
            }
            opciones_keys = list(opciones_ejes.keys())
            
            with c_sel1:
                st.selectbox("Eje X", opciones_keys, key="eje_x_tab3")
            with c_sel2:
                st.selectbox("Eje Y", opciones_keys, key="eje_y_tab3")
                
            eje_x = opciones_ejes[st.session_state.eje_x_tab3]
            eje_y = opciones_ejes[st.session_state.eje_y_tab3]
            
            # Definir variable para tamaño de burbuja dinámicamente
            size_var = "mag" if (eje_x != "mag" and eje_y != "mag") else ("depth" if (eje_x != "depth" and eje_y != "depth") else None)
            
            # Evitar graficar si X e Y son iguales
            if eje_x == eje_y:
                st.warning("Selecciona variables diferentes para los ejes X e Y.")
            elif df_eda.empty:
                 st.warning("No hay datos para graficar.")
            else:
                # Usamos OLS (Ordinary Least Squares) para ver tendencia si es posible
                try:
                    fig_scatter = px.scatter(
                        df_eda, x=eje_x, y=eje_y, 
                        color="country" if st.session_state.selected_country == 'Todos' else "region", 
                        size=size_var,
                        color_discrete_sequence=px.colors.qualitative.Pastel,
                        trendline="ols",
                        template="plotly_dark",
                        hover_name="place",
                        title=f"Relación Global: {st.session_state.eje_y_tab3} vs {st.session_state.eje_x_tab3}" if st.session_state.selected_country == 'Todos' else f"Relación: {st.session_state.eje_y_tab3} vs {st.session_state.eje_x_tab3}"
                    )
                    fig_scatter.update_layout(height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig_scatter, use_container_width=True)
                except Exception as e:
                    fig_scatter = px.scatter(
                        df_eda, x=eje_x, y=eje_y, 
                        color="country" if st.session_state.selected_country == 'Todos' else "region", 
                        size=size_var,
                        color_discrete_sequence=px.colors.qualitative.Pastel,
                        template="plotly_dark",
                        hover_name="place",
                        title=f"Relación: {st.session_state.eje_y_tab3} vs {st.session_state.eje_x_tab3} (Sin línea de tendencia)"
                    )
                    fig_scatter.update_layout(height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig_scatter, use_container_width=True)
                        
            # El bloque ya maneja df_eda correctamente gracias al cambio arriba


    except FileNotFoundError:
        st.error("❌ El archivo de datos aún no ha sido generado. Ejecuta el script de descarga.")
        st.code("python scripts/download_data.py")


# Footer
st.markdown("---")
st.markdown("¿Por qué has bajado tanto? Aquí no hay nada... ¿o sí? ")
