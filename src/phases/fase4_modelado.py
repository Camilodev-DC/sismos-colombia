import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
import plotly.graph_objects as go

def mostrar_fase_4():
    st.subheader("🧪 Fase 4: Modelado (Clustering)")
    st.write("""
    En esta etapa, aplicamos inteligencia artificial para descubrir la geología oculta de forma autónoma.
    Utilizamos el algoritmo de aprendizaje no supervisado **K-Means** (No KNN, que es supervisado), entrenándolo exclusivamente con la "Firma Física" de cada sismo.
    
    **Las 4 variables introducidas a la red neuronal son:**
    *   `latitude` (Latitud): Ubicación Espacial Norte-Sur.
    *   `longitude` (Longitud): Ubicación Espacial Este-Oeste.
    *   `depth` (Profundidad en km): Penetración en la corteza/manto. Fundamental para "ver" hundimientos tectónicos en 3D.
    *   `mag` (Magnitud): Energía liberada. Permite distinguir rupturas locales vs megasismos continentales.
    """)

    # Verificar si tenemos datos de la Fase 3
    if 'df_ml_ready' not in st.session_state:
        st.warning("⚠️ No se han encontrado datos preparados. Por favor, completa la **Fase 3: Preparación** primero.")
        return

    df_scaled = st.session_state['df_ml_ready']
    df_original = st.session_state['df_ml_original']

    # --- SEGURIDAD DE DATOS (Invalidación de Caché) ---
    # Si la Fase 3 fue re-ejecutada y los datos cambiaron de tamaño (ej. por el Filtro Espacial), 
    # limpiaremos el caché de la Fase 4 para evitar errores de mismatch de longitud en pandas.
    if 'p4_labels' in st.session_state and len(st.session_state['p4_labels']) != len(df_scaled):
        # Limpiar variables antiguas
        for key in ['p4_labels', 'p4_modo', 'p4_k', 'p4_K_range', 'p4_inertias', 'p4_silhouettes']:
            if key in st.session_state:
                del st.session_state[key]
        st.warning("⚠️ Detectamos una actualización en tus datos (Fase 3). Hemos reseteado los modelos para prevenir inconsistencias.")
        st.rerun()

    st.markdown("---")
    
    # DIVISIÓN EN DOS PESTAÑAS PRINCIPALES
    tab_eval, tab_modelo = st.tabs([
        "📈 Evaluación de K (Codo y Silhouette)", 
        "🌍 Aplicación y Mapa de Zonificación"
    ])
    
    with tab_eval:
        st.subheader("🔍 Identificación del K Óptimo")
        st.write("Antes de ver el mapa, debemos encontrar el número de clústeres (`k`) matemáticamente más robusto. Para ello utilizamos el **Método del Codo (Inercia)** y el **Silhouette Score**.")
        
        # Calcular solo una vez por sesión para optimizar rendimiento
        if 'p4_K_range' not in st.session_state:
            with st.spinner("Entrenando modelos para cada K... esto tomará unos segundos."):
                inertias = []
                silhouettes = []
                K_range = range(2, 10)
                
                # Se utiliza siempre el set científico (escalado) para la evaluación matemática
                for k in K_range:
                    kmeans_eval = KMeans(n_clusters=k, random_state=42, n_init=10)
                    labels_eval = kmeans_eval.fit_predict(df_scaled)
                    
                    inertias.append(kmeans_eval.inertia_)
                    silhouettes.append(silhouette_score(df_scaled, labels_eval))
                
                # Guardar en memoria
                st.session_state['p4_K_range'] = list(K_range)
                st.session_state['p4_inertias'] = inertias
                st.session_state['p4_silhouettes'] = silhouettes
                
        # Gráfica del Codo (Inercia)
        fig_codo = px.line(x=st.session_state['p4_K_range'], y=st.session_state['p4_inertias'], markers=True, title="4.2 Método del Codo (Inercia vs K)", 
                           labels={"x": "Número de Clústeres (K)", "y": "Inercia (Distancia intra-clúster)"},
                           template="plotly_dark", color_discrete_sequence=["#00ced1"])
        fig_codo.update_traces(line=dict(width=3), marker=dict(size=8))
        
        # Gráfica de Silhouette Score
        fig_sil = px.line(x=st.session_state['p4_K_range'], y=st.session_state['p4_silhouettes'], markers=True, title="4.3 Silhouette Score vs K", 
                          labels={"x": "Número de Clústeres (K)", "y": "Silhouette Score (Separación entre grupos)"},
                          template="plotly_dark", color_discrete_sequence=["#ff1493"])
        fig_sil.update_traces(line=dict(width=3), marker=dict(size=8))
        
        c_eval1, c_eval2 = st.columns(2)
        with c_eval1:
            st.plotly_chart(fig_codo, use_container_width=True)
            st.info("**Codo:** Busca el punto donde la gráfica deja de caer drásticamente (el codo del brazo).")
        with c_eval2:
            st.plotly_chart(fig_sil, use_container_width=True)
            st.info("**Silhouette:** Busca el valor más alto posible cercano a 1. Indica clústeres bien definidos.")

    with tab_modelo:
        # --- CONFIGURACIÓN DEL EXPERIMENTO ---
        st.subheader("🔬 Configuración del Experimento (K-Means)")
        
        col_cfg1, col_cfg2 = st.columns([1, 1])
        
        with col_cfg1:
            modo_escalado = st.radio(
                "Selecciona el enfoque de datos:",
                ["Ingenuo (Sin Escalar)", "Científico (Estandarizado)"],
                help="Compara cómo afecta la escala de las variables a la formación de clústeres."
            )
        
        with col_cfg2:
            # Control de estado para el valor K sugerido
            if "k_slider_val" not in st.session_state:
                st.session_state["k_slider_val"] = 5
                
            c_slid1, c_slid2 = st.columns([3, 1])
            with c_slid1:
                n_clusters = st.slider("Número de Clústeres Elegido (K)", 2, 8, 
                                       key="k_slider_val", 
                                       help="Ajusta manual o usa el sugerido.")
            with c_slid2:
                st.write("") # Espaciado vertical
                st.write("")
                def set_k_sugerido():
                    st.session_state["k_slider_val"] = 4
                    
                st.button("✨ K Sugerido (4)", help="Basado en el análisis de Silhouette Score", on_click=set_k_sugerido)

        # --- EJECUCIÓN DEL MODELO ---
        if st.button("🚀 Entrenar y Ver Mapa", type="primary", use_container_width=True):
            # Elegir dataset según el experimento
            data_to_fit = df_original if "Ingenuo" in modo_escalado else df_scaled
            
            # Ejecutar K-Means
            kmeans = KMeans(n_clusters=st.session_state["k_slider_val"], random_state=42, n_init=10)
            clusters = kmeans.fit_transform(data_to_fit)
            labels = kmeans.labels_
            
            # Guardar resultados en sesión
            st.session_state['p4_labels'] = labels
            st.session_state['p4_modo'] = modo_escalado
            st.session_state['p4_k'] = st.session_state["k_slider_val"]
            st.rerun()

        # --- VISUALIZACIÓN DE RESULTADOS ---
        if 'p4_labels' in st.session_state:
            labels = st.session_state['p4_labels']
            current_modo = st.session_state['p4_modo']
            
            # Unir etiquetas con los datos originales para visualización geográfica
            df_viz = df_original.copy()
            df_viz['Cluster'] = labels.astype(str)
            
            st.markdown("---")
            st.subheader(f"📍 Resultados: {current_modo}")
            
            tab_map, tab_3d, tab_pca, tab_analisis = st.tabs([
                "🗺️ Mapa de Zonificación", 
                "🧊 Vista 3D Tectónica",
                "🌌 Espacio Geométrico (PCA)",
                "📝 Veredicto Técnico"
            ])
            
            with tab_map:
                st.markdown("""
                <div style="background-color: #0e1117; padding: 15px; border-radius: 10px; border: 1px solid #30363d; margin-bottom: 20px;">
                    <h4 style="margin: 0; color: #58a6ff;">🌌 Visualizador Geotectónico Avanzado</h4>
                    <p style="margin: 0; font-size: 0.9em; color: #8b949e;">Intersección entre inteligencia artificial y geología estructural.</p>
                </div>
                """, unsafe_allow_html=True)
    
                c_opt1, c_opt2 = st.columns([3, 1])
                with c_opt1:
                    show_tectonic = st.toggle("🗺️ Líneas Tectónicas", value=True, help="Muestra fallas y límites de subducción.")
                with c_opt2:
                    map_style = st.selectbox("Modo de Visión", ["carto-darkmatter", "carto-positron", "open-street-map"], index=0, label_visibility="collapsed")
    
                # --- MAPA INTERACTIVO 2D (PLOTLY) ---
                # Crear mapa base sin 3D raro, usando círculos limpios y escalados
                fig_map = px.scatter_mapbox(
                    df_viz, lat="latitude", lon="longitude", color="Cluster",
                    size="mag", size_max=15, 
                    color_discrete_sequence=px.colors.qualitative.Prism,
                    mapbox_style=map_style, zoom=4.5,
                    center={"lat": 4.5, "lon": -74.0},
                    hover_name="Cluster",
                    hover_data={"latitude": False, "longitude": False, "mag": True, "depth": True},
                    category_orders={"Cluster": sorted(df_viz['Cluster'].unique())}
                )
    
                # --- CAPA DE FALLAS TECTÓNICAS ---
                if show_tectonic:
                    # Usamos colores Neón brillantes que no chocan con los colores base de Plotly Prism
                    c_sub = "#00FFFF" # Cian para Subducción/Fosas
                    c_fal = "#FF00FF" # Magenta para Fallas Continentales
                    c_fra = "#FFFF00" # Amarillo para Zonas de Fractura
                    
                    fallas = [
                        # Colombia y costa Pacífica
                        {"coords": {"lat": [1.5, 3.5, 6.5, 9.0], "lon": [-79.2, -78.8, -78.2, -78.8]}, "nombre": "Subducción Nazca (COL)", "color": c_sub},
                        {"coords": {"lat": [10.5, 12.0, 13.0, 12.5], "lon": [-78.0, -75.5, -72.5, -70.5]}, "nombre": "Fosa del Caribe", "color": c_sub},
                        {"coords": {"lat": [0.5, 4.5, 8.0, 11.5], "lon": [-76.8, -75.8, -75.3, -74.8]}, "nombre": "Sis. Falla Romeral", "color": c_fal},
                        {"coords": {"lat": [6.2, 7.8, 10.5, 11.8], "lon": [-72.8, -73.6, -74.2, -74.5]}, "nombre": "Falla Sta. Marta", "color": c_fal},
                        # Ecuador
                        {"coords": {"lat": [-3.0, -1.5, 0.0, 1.5], "lon": [-81.5, -81.0, -80.5, -79.2]}, "nombre": "Subducción Nazca (ECU)", "color": c_sub},
                        # Venezuela
                        {"coords": {"lat": [7.8, 8.5, 9.5, 10.5], "lon": [-72.0, -71.2, -69.8, -68.0]}, "nombre": "Falla de Boconó (VEN)", "color": c_fal},
                        {"coords": {"lat": [10.5, 10.6, 10.6, 10.7], "lon": [-68.0, -66.0, -64.0, -62.0]}, "nombre": "Falla San Sebastián-El Pilar", "color": c_fal},
                        # Panamá
                        {"coords": {"lat": [4.0, 5.5, 7.0, 8.0], "lon": [-82.5, -82.6, -82.7, -82.8]}, "nombre": "Z. Fractura de Panamá", "color": c_fra},
                        {"coords": {"lat": [9.5, 9.8, 10.0, 10.5], "lon": [-81.0, -79.5, -78.0, -76.5]}, "nombre": "Deformación Norte Panamá", "color": c_sub}
                    ]
                    
                    for falla in fallas:
                        fig_map.add_trace(px.line_mapbox(
                            lat=falla["coords"]["lat"], lon=falla["coords"]["lon"]
                        ).data[0])
                        # Personalizar la línea
                        fig_map.data[-1].line = dict(width=3, color=falla["color"])
                        fig_map.data[-1].name = falla["nombre"]
                        fig_map.data[-1].showlegend = True
    
                fig_map.update_layout(
                    margin={"r":0,"t":0,"l":0,"b":0}, 
                    height=700,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    legend=dict(
                        title="<b>Estructuras Tectónicas</b>",
                        yanchor="top", y=0.98,
                        xanchor="left", x=0.02,
                        bgcolor="rgba(13, 17, 23, 0.8)",
                        bordercolor="#30363d",
                        borderwidth=1,
                        font=dict(size=11, color="#c9d1d9")
                    )
                )
                
                # Ajustar la estética de los círculos (sismos)
                fig_map.update_traces(marker=dict(opacity=0.7))
                
                st.plotly_chart(fig_map, use_container_width=True)
    
                st.markdown("---")
                st.write("### 💎 Dashboard de Perfiles Tectónicos")
                st.write("Análisis detallado de la 'firma física' de cada zona detectada.")
                
                # Calcular promedios por clúster
                perfiles = df_viz.groupby('Cluster').agg({
                    'mag': ['mean', 'count'],
                    'depth': 'mean',
                    'latitude': 'mean',
                    'longitude': 'mean'
                }).reset_index()
                perfiles.columns = ['ID', 'Mag', 'Count', 'Depth', 'Lat', 'Lon']
                
                # Mostrar como tarjetas (3 por fila)
                cols = st.columns(3)
                for i, row in perfiles.iterrows():
                    with cols[i % 3]:
                        # Contenedor con borde y sombra usando markdown
                        st.markdown(f"""
                        <div style="background-color: #1e2130; padding: 20px; border-radius: 15px; border-left: 8px solid {px.colors.qualitative.Safe[i % len(px.colors.qualitative.Safe)]}; margin-bottom: 20px;">
                            <h3 style="margin: 0; color: white;">Clúster {row['ID']}</h3>
                            <p style="color: #8892b0; font-size: 0.9em; margin-bottom: 10px;">{int(row['Count'])} eventos detectados</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        m1, m2 = st.columns(2)
                        m1.metric("⚡ Mag. Promedio", f"{row['Mag']:.2f}")
                        m2.metric("📏 Profundidad", f"{row['Depth']:.1f} km")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
    
                st.info("💡 **Análisis de Especialista:** Las zonas representadas arriba son el resultado de la integración de 4 variables físicas. El color lateral en cada tarjeta corresponde al color del mapa superior.")
                
                st.markdown("---")
                st.write("### 🧮 Métricas de Desempeño Matemático del Modelo")
                st.write("""
                
                """)
                
                col_met1, col_met2, col_met3 = st.columns(3)
                
                with st.spinner("Calculando métricas..."):
                    sil_score = silhouette_score(df_scaled, labels)
                    ch_score = calinski_harabasz_score(df_scaled, labels)
                    db_score = davies_bouldin_score(df_scaled, labels)
                
                with col_met1:
                    st.metric("1. Índice Silhouette", f"{sil_score:.3f}")
                    st.caption("Mide la cohesión (qué tan cerca están los puntos de su propio clúster) vs separación (qué tan lejos de los demás). Más cerca a 1 = Excelente.")
                
                with col_met2:
                    st.metric("2. Calinski-Harabasz", f"{ch_score:.1f}")
                    st.caption("Mide la varianza entre los clústeres dividida por la varianza dentro del clúster. Más alto = Grupos mejor definidos y separados.")
                    
                with col_met3:
                    st.metric("3. Índice Davies-Bouldin", f"{db_score:.3f}")
                    st.caption("Ratio de similitud intra-clúster frente a extra-clúster. Un valor más **bajo** significa que los clústeres están mejor separados.")
                
            with tab_3d:
                st.write("Análisis de la distribución en profundidad.")
                fig_3d = px.scatter_3d(
                    df_viz, x='longitude', y='latitude', z='depth',
                    color='Cluster', size='mag', opacity=0.7,
                    color_discrete_sequence=px.colors.qualitative.Safe,
                    title="Corte Transversal de la Litósfera"
                )
                fig_3d.update_scenes(zaxis_autorange="reversed") # Profundidad hacia abajo
                fig_3d.update_layout(height=600)
                st.plotly_chart(fig_3d, use_container_width=True)

            with tab_pca:
                from sklearn.decomposition import PCA
                st.markdown("### 🌌 Reducción de Dimensionalidad (PCA)")
                st.write("""
                **¿Cómo ve la Máquina a los Sismos?**
                Los humanos solo vemos en 3D (Latitud, Longitud, Profundidad). Pero K-Means entrena en **4D** (añadiendo la Magnitud). 
                Para graficar esa "Firma Física Matemática", usamos **PCA (Análisis de Componentes Principales)** para comprimir las 4 variables en 3 ejes abstractos. 
                *Si los clústeres están bien separados en esta gráfica, significa que el algoritmo encontró fronteras matemáticas reales.*
                """)
                
                with st.spinner("Calculando hiper-espacio..."):
                    pca = PCA(n_components=3)
                    components = pca.fit_transform(df_scaled)
                    
                    df_pca = pd.DataFrame(components, columns=['C1 (Geométrica)', 'C2 (Profundidad)', 'C3 (Energía)'])
                    df_pca['Cluster'] = df_viz['Cluster']
                    
                    fig_pca = px.scatter_3d(
                        df_pca, x='C1 (Geométrica)', y='C2 (Profundidad)', z='C3 (Energía)',
                        color='Cluster', opacity=0.8,
                        color_discrete_sequence=px.colors.qualitative.Safe,
                        title="Proyección Matemática de los Clústeres (PCA 3D)"
                    )
                    
                    # Estética oscura para resaltar los puntos neón
                    fig_pca.update_layout(
                        scene=dict(
                            xaxis=dict(backgroundcolor="rgba(0,0,0,0)"),
                            yaxis=dict(backgroundcolor="rgba(0,0,0,0)"),
                            zaxis=dict(backgroundcolor="rgba(0,0,0,0)"),
                            bgcolor="#0e1117"
                        ),
                        height=700,
                        margin=dict(r=0, l=0, b=0, t=50)
                    )
                    
                    st.plotly_chart(fig_pca, use_container_width=True)
                
            with tab_analisis:
                if "Ingenuo" in current_modo:
                    st.error("📉 **Análisis del Modo Ingenuo**")
                    st.write("""
                    *   **Observación:** Los clústeres parecen 'rebanadas' horizontales.
                    *   **Causa:** Como la **Profundidad** tiene valores de hasta 200 y la **Latitud/Longitud** solo de 10-15, el algoritmo K-Means le da 10 veces más importancia al eje vertical.
                    *   **Problema para el SGC:** Mezcla eventos de la Costa Pacífica con eventos de la Cordillera Oriental solo porque están a la misma profundidad. No es útil para zonificación territorial.
                    """)
                else:
                    st.success("🛰️ **Análisis del Modo Científico (Estandarizado)**")
                    st.write("""
                    *   **Observación:** Los clústeres respetan la geografía y la energía simultáneamente.
                    *   **Causa:** Se eliminó el 'Units Bias'. Ahora 1 DE de magnitud pesa igual que 1 DE de latitud.
                    *   **Utilidad para el SGC:** Permite descubrir clústeres naturales asimétricos, como el *Nido Sísmico de Bucaramanga* (profundo pero súper concentrado) o separar los sismos de las cordilleras (superficiales pero muy dispersos).
                    """)
                    
                    # Intentar validar el Nido de Bucaramanga (aprox Lat 6-7, Lon -73)
                    nido_candidates = df_viz[(df_viz['latitude'].between(6, 7.5)) & 
                                            (df_viz['longitude'].between(-74, -72.5)) &
                                            (df_viz['depth'] > 120)]
                    
                    if not nido_candidates.empty:
                        dominant_cluster = nido_candidates['Cluster'].mode()[0]
                        st.info(f"💡 **Detección Automática:** El algoritmo identificó la región del Nido de Bucaramanga mayoritariamente dentro del **Clúster {dominant_cluster}**.")
