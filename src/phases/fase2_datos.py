import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

def mostrar_fase_2(df):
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
        col_t1, col_t2, col_t3, col_t4 = st.columns(4)
        col_t1.metric("Total Registros", f"{len(df):,}")
        
        # --- Representatividad de Colombia ---
        count_col = len(df[df['country'] == '🇨🇴 Colombia'])
        perc_col = (count_col / len(df) * 100) if len(df) > 0 else 0
        col_t2.metric("Sismos en Colombia", f"{count_col:,}", f"{perc_col:.1f}% del total")
        
        col_t3.metric("Columnas", f"{len(df.columns)}")
        col_t4.metric("Valores Nulos", f"{df.isna().sum().sum()}")
        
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
        st.write("🧩 **Integridad y Estructura del Dataset**")
        c_nulls, c_info = st.columns([1, 2])
        with c_nulls:
            total_rows = len(df)
            nulls = df.isna().sum().reset_index()
            nulls.columns = ['Columna', 'Nulos']
            nulls = nulls[nulls['Nulos'] > 0] 
            if not nulls.empty:
                nulls['%'] = (nulls['Nulos'] / total_rows * 100).round(1)
                st.dataframe(nulls, use_container_width=True, hide_index=True)
            else:
                st.success("✅ ¡Dataset limpio! No hay nulos.")
        
        with c_info:
            st.info("""
            **Sobre la fuente de datos (USGS vs Local):** 
            Utilizamos el catálogo global de la USGS por una razón estratégica: **Los sismos no conocen fronteras.** 
            Para entender el riesgo en el Amazonas o en la zona de subducción del Pacífico, necesitamos ver la continuidad tectónica con Ecuador, Panamá y Venezuela. Este enfoque elimina la "ceguera de frontera" institucional.
            """)
            with st.expander("📖 Ver Diccionario Técnico de Variables", expanded=False):
                diccionario_datos = {
                    "Variable": ["depth", "mag", "magType", "nst", "gap", "dmin", "rms", "place", "horizontalError", "depthError", "magError"],
                    "Tipo": ["float", "float", "string", "float", "float", "float", "float", "string", "float", "float", "float"],
                    "Descripción": [
                        "Profundidad del hipocentro (km)",
                        "Magnitud del sismo",
                        "Tipo de magnitud (mb, mww, ml, etc.)",
                        "Número de estaciones que registraron el sismo",
                        "Brecha azimutal (GAP): >180° indica alta incertidumbre espacial",
                        "Distancia a la estación más cercana (grados)",
                        "Error RMS (segundos): Residual del tiempo de llegada",
                        "Descripción textual de la ubicación",
                        "Incertidumbre horizontal (km)",
                        "Incertidumbre en profundidad (km)",
                        "Error en magnitud"
                    ]
                }
                st.dataframe(pd.DataFrame(diccionario_datos), use_container_width=True, hide_index=True)
        
        st.markdown("---")
        st.write("📋 **Vista Previa de los Datos Crudos (Top 100)**")
        st.dataframe(df.head(100), use_container_width=True)

    with tab2:
        st.subheader("🧪 Centro de Exploración Sísmica")
        
        # --- LÓGICA DE FILTRADO (Background Optimizada) ---
        if 'selected_country' not in st.session_state: st.session_state.selected_country = '🇨🇴 Colombia'
        if 'y_idx' not in st.session_state: st.session_state.y_idx = -1
        
        # Filtro base por País (Usamos vistas condicionales sin .copy() profundo)
        mask_country = df['country'] == st.session_state.selected_country
        años_list = sorted(df.loc[mask_country, 'time'].dt.year.unique().tolist(), reverse=True)
        
        # Selector de Año (Valor actual)
        selected_year = "Todos" if st.session_state.y_idx == -1 or not años_list else años_list[st.session_state.y_idx]
        
        mask_year = True if selected_year == "Todos" else df['time'].dt.year == int(selected_year)
        
        # Selector de Zona (Valor actual)
        # Primero filtramos el país y año para saber qué regiones hay disponibles
        df_temp = df[mask_country & mask_year]
        regiones_avail = sorted(df_temp['region'].unique().tolist())
        
        current_region = st.session_state.get('sel_z_p2', 'Todas')
        mask_region = True if current_region == 'Todas' or current_region not in regiones_avail else df['region'] == current_region
        
        # DataFrame final optimizado
        df_final = df[mask_country & mask_year & mask_region]

        # --- 1. MÉTRICAS (Enfoque en Gestión de Riesgo) ---
        if not df_final.empty:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Eventos Analizados", f"{len(df_final):,}")
            sismos_criticos = (df_final['mag'] >= 5.0).sum()
            m2.metric("Eventos de Alta Energía", f"{sismos_criticos}", help="Sismos de Mag ≥5. Requieren monitoreo especial por impacto en infraestructura.")
            m3.metric("Hipocentro Más Somero", f"{df_final['depth'].min():.1f} km", help="La menor profundidad. Crítico para el Sector Público por el daño potencial en superficie.")
            
            # Para gestión pública, <30km es zona de alta prioridad
            sup_p = (df_final['depth'] <= 30).sum() / len(df_final) * 100
            m4.metric("% Prioridad de Vigilancia", f"{sup_p:.1f}%", help="Porcentaje de sismos superficiales que requieren atención inmediata en planes de riesgo.")
        st.markdown("---")

        # --- 2. LAYOUT: MAPA (Izquierda) vs CONTROLES (Derecha) ---
        col_mapa, col_ctrls = st.columns([3, 1.2])

        with col_mapa:
            st.subheader("🗺️ Visualizador de Amenaza Geológica")
            
            # --- Selector de Criterio de Color ---
            c_map_1, c_map_2 = st.columns([2, 1])
            with c_map_2:
                color_criterio = st.selectbox(
                    "Colorear por:",
                    ["Profundidad (depth)", "Magnitud (mag)"],
                    index=0,
                    help="Cambia el criterio de color para visualizar diferentes aspectos de la amenaza sísmica."
                )
            
            color_var = "depth" if "Profundidad" in color_criterio else "mag"
            color_scale = px.colors.diverging.RdYlGn[::-1] if color_var == "depth" else px.colors.sequential.YlOrRd

            if not df_final.empty:
                fig_map = px.scatter_mapbox(
                    df_final, 
                    lat="latitude", 
                    lon="longitude", 
                    color=color_var, 
                    size="mag",
                    color_continuous_scale=color_scale, 
                    size_max=15, 
                    zoom=4.5,
                    mapbox_style="carto-darkmatter", 
                    hover_name="place",
                    hover_data={"mag":True, "depth":True, "region":True},
                    labels={color_var: color_criterio.split(" (")[0]}
                )
                fig_map.update_layout(
                    margin={"r":0,"t":0,"l":0,"b":0}, 
                    paper_bgcolor="rgba(0,0,0,0)",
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
                
                # 2. Eventos con Potencial de Daño (Mag >= 5.0 Y Depth <= 30km)
                destructivos = ((df_final['mag'] >= 5.0) & (df_final['depth'] <= 30)).sum()
                ci2.metric(
                    "🏗️ Alerta Infraestructura", 
                    f"{destructivos} eventos", 
                    help="Eventos críticos para puentes, represas y edificios públicos. (Mag ≥ 5.0 y Prof. ≤ 30km)."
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
                if st.button(str(selected_year), key="yc2", use_container_width=True, type="primary" if selected_year != "Todos" else "secondary"):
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
                # Usamos df_final sin copiar, extrayendo los resúmenes directamente
                cts = df_final['time'].dt.to_period('M').astype(str).value_counts().reset_index()
                cts.columns = ['ma', 'e']
                cts = cts.sort_values('ma') # Asegurar orden temporal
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
        
        if 'selected_country_t3' not in st.session_state:
            st.session_state.selected_country_t3 = 'Todos'
            
        c1_btn_t3, c2_btn_t3 = st.columns(2)
        for i, (name, key) in enumerate(countries_tab3):
            target_col = c1_btn_t3 if i % 2 == 0 else c2_btn_t3
            is_selected = st.session_state.selected_country_t3 == name
            if target_col.button(name, key=key, use_container_width=True,
                                type="primary" if is_selected else "secondary"):
                # Si ya estaba seleccionado, deseleccionar a 'Todos'
                st.session_state.selected_country_t3 = 'Todos' if is_selected else name
                st.rerun()

        if st.session_state.selected_country_t3 == 'Todos':
            st.info("📌 Mostrando análisis global (Todos los países). Haz clic en un país para filtrar.")
        else:
            if st.button("🌐 Ver Todos los Países", use_container_width=True, key="btn_all_t3"):
                st.session_state.selected_country_t3 = 'Todos'
                st.rerun()

        st.markdown("---")
        
        # Lógica de filtrado (sin copias excesivas)
        if st.session_state.selected_country_t3 == 'Todos':
            df_eda = df
        else:
            df_eda = df[df['country'] == st.session_state.selected_country_t3]
            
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
        
        st.warning("""
        ⚠️ **Advertencia de Escalas:** Nota cómo la Profundidad escala hasta los 200+ km mientras que la Magnitud rara vez supera 7. 
        En esta fase, los datos están en sus unidades originales. Sin una intervención técnica (Fase 3: Estandarización), un algoritmo de IA 
        podría ignorar la magnitud por ser un número "pequeño".
        """)
        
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
        c_p1, c_p2, c_p3, c_p4 = st.columns(4)
        
        with c_p1:
            st.button("🌋 Prof. vs Mag.", use_container_width=True, help="¿Los sismos más profundos liberan más energía?",
                        on_click=set_preset, args=('Profundidad (depth)', 'Magnitud (mag)'))
        with c_p2:
            st.button("📡 Gap vs Error", use_container_width=True, help="Si hay 'huecos' ciegos sin estaciones, ¿aumenta el error (rms)?",
                        on_click=set_preset, args=('Brecha Estaciones (gap)', 'Error RMS (rms)'))
        with c_p3:
            st.button("🗺️ Corte Benioff", use_container_width=True, help="Perfil 2D de la placa tectónica hundiéndose en la tierra.",
                        on_click=set_preset, args=('Longitud', 'Profundidad (depth)'))
        with c_p4:
            st.button("🦴 Radiografía Tect.", use_container_width=True, help="Mapless Map: Geografía dibujada con sismos coloreados por prof.",
                        on_click=set_preset, args=('Longitud', 'Latitud'))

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
        
        is_radiography = (eje_x == 'longitude' and eje_y == 'latitude')
        color_var = "depth" if is_radiography else ("country" if st.session_state.selected_country_t3 == 'Todos' else "region")
        
        # Definir variable para tamaño de burbuja dinámicamente
        size_var = "mag" if (eje_x != "mag" and eje_y != "mag") else ("depth" if (eje_x != "depth" and eje_y != "depth") else None)
        
        # Evitar graficar si X e Y son iguales
        if eje_x == eje_y:
            st.warning("Selecciona variables diferentes para los ejes X e Y.")
        elif df_eda.empty:
                st.warning("No hay datos para graficar.")
        else:
            # Usamos OLS (Ordinary Least Squares) para ver tendencia si es posible
            # No aplicar línea de tendencia si estamos haciendo el mapa radiológico
            trend_val = None if is_radiography else "ols"
            
            try:
                fig_scatter = px.scatter(
                    df_eda, x=eje_x, y=eje_y, 
                    color=color_var, 
                    size=size_var,
                    color_discrete_sequence=px.colors.qualitative.Pastel,
                    color_continuous_scale="Spectral_r",
                    trendline=trend_val,
                    template="plotly_dark",
                    hover_name="place",
                    title=f"🦴 Mapless Map: Radiografía Tectónica (Oeste a Este)" if is_radiography else f"Relación: {st.session_state.eje_y_tab3} vs {st.session_state.eje_x_tab3}"
                )
                
                if is_radiography:
                    # Ajustar la escala geométrica para que el mapa no se vea deformado
                    fig_scatter.update_yaxes(scaleanchor="x", scaleratio=1)
                    
                fig_scatter.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_scatter, use_container_width=True)
            except Exception as e:
                fig_scatter = px.scatter(
                    df_eda, x=eje_x, y=eje_y, 
                    color=color_var, 
                    size=size_var,
                    color_discrete_sequence=px.colors.qualitative.Pastel,
                    color_continuous_scale="Spectral_r",
                    template="plotly_dark",
                    hover_name="place",
                    title=f"Relación: {st.session_state.eje_y_tab3} vs {st.session_state.eje_x_tab3} (Sin línea de tendencia)"
                )
                if is_radiography:
                    fig_scatter.update_yaxes(scaleanchor="x", scaleratio=1)
                
                fig_scatter.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_scatter, use_container_width=True)
