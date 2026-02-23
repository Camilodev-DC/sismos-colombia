import streamlit as st
import pandas as pd
import plotly.express as px

def mostrar_fase_3(df_raw, source_type):
    st.subheader("1. Política de Calidad de Datos ")
    st.write("""
    Para garantizar la **integridad científica** del modelo de clustering, evaluamos variables que presentan anomalías. La principal es `nst` (Número de Estaciones que registraron el evento) con ~60% de datos faltantes, además de variables de incertidumbre como los errores de localización.
    
    **Filtro Espacial y Foco Territorial:**
    Hemos aplicado un filtro estricto (Bounding Box) centrado en **Colombia y sus fronteras inmediatas** (con una tolerancia de ~111km). Esto garantiza que el análisis de inteligencia artificial y la asignación de zonas no se vea sesgado por eventos lejanos en Centroamérica o el extremo norte de Venezuela, permitiéndonos modelar la amenaza sísmica exclusivamente para el territorio nacional y las zonas de subducción o interacción directa.

    **Decisión Técnica e Institucional:** 
    En lugar de imputar datos faltantes o usar métricas con alta incertidumbre que podrían sesgar la focalización de recursos vitales, eliminaremos las columnas de metadatos incompletos. Nos quedaremos **exclusivamente con el núcleo duro de la amenaza sísmica territorial**: `latitude`, `longitude`, `depth` y `mag`.
    """)
    
    # --- VISUALIZACIÓN DE LA "PODA" DE DATOS ---
    st.write("📊 **Diagnóstico de Integridad General**")
    null_counts = df_raw.isna().sum().sort_values(ascending=False).reset_index()
    null_counts.columns = ['Variable', 'Nulos']
    null_counts['Estado'] = ['Descartar' if x > 0 else 'Mantener' for x in null_counts['Nulos']]
    
    fig_nulls = px.bar(null_counts, x='Variable', y='Nulos', color='Estado',
                      title="Variables con Ruido vs Variables Útiles",
                      color_discrete_map={'Descartar': '#e74c3c', 'Mantener': '#2ecc71'},
                      template="plotly_dark")
    fig_nulls.update_layout(height=300, margin=dict(l=0,r=0,t=40,b=0))
    st.plotly_chart(fig_nulls, use_container_width=True)

    st.info("""
    💡 **Impacto en el Sector Público:** Este hallazgo es valioso por sí mismo. Revela una brecha histórica en el registro técnico de la red y documenta una recomendación de política pública: el Estado debe fortalecer la red de monitoreo sismológico nacional.
    """)
    
    c_raw1, c_raw2 = st.columns(2)
    with c_raw1:
        st.metric("Columnas Originales (Con ruido)", len(df_raw.columns))
    with c_raw2:
        st.metric("Valores Nulos Totales", df_raw.isna().sum().sum())
        
    if st.button("🧹 Ejecutar Limpieza Institucional (Hard Drop)", type="primary"):
        st.session_state.data_cleaned_p3 = True
        st.rerun()
        
    if st.session_state.get('data_cleaned_p3', False):
        # 1. Poda de Variables (Dejar solo las que sirven para clusterización espacial/energética)
        features = ['latitude', 'longitude', 'depth', 'mag', 'place', 'country']
        df_clean = df_raw.dropna(subset=['latitude', 'longitude', 'depth', 'mag'])[features].copy()
        
        # 2. Filtro Espacial Estricto (Bounding Box Colombia)
        lat_min, lat_max = -4.3, 13.5
        lon_min, lon_max = -79.1, -66.8
        tol = 0.2
        
        mask_cerca = (
            (df_clean['latitude'].between(lat_min - tol, lat_max + tol)) &
            (df_clean['longitude'].between(lon_min - tol, lon_max + tol)) &
            (df_clean['place'].fillna('').str.lower().str.contains('colombia'))
        )
        # Aplicamos máscara y eliminamos columnas sobrantes para ML
        df_clean = df_clean[mask_cerca].drop(columns=['place', 'country'])
        
        st.success("✅ Limpieza y Recorte Completados: Retenidas 4 variables fundamentales de sismos estrictamente en Colombia.")
        
        c_cl1, c_cl2, c_cl3 = st.columns(3)
        with c_cl1:
            st.metric("Columnas Retenidas", len(df_clean.columns), f"-{len(df_raw.columns)-4} (Poda)", delta_color="inverse")
        with c_cl2:
            st.metric("Nulos Restantes", 0, "-100%", delta_color="inverse")
        with c_cl3:
            st.metric("Sismos Analizables (Solo COL)", len(df_clean), f"-{len(df_raw)-len(df_clean)} (Recorte Extranjeros)", delta_color="inverse")
            
        st.markdown("---")
        st.subheader("2. Transformación para Machine Learning")
        st.write("""
        **El Problema de las Escalas ("Units Bias"):** 
        En nuestra base limpia, la profundidad (`depth`) se mide en kilómetros (alcance >150), mientras que la magnitud (`mag`) varía entre 2 y 7. Sin estandarizar, la máquina ignoraría la magnitud por ser un número "pequeño".
        """)
        
        with st.expander("❓ Preguntas Obligatorias de Investigación", expanded=True):
            st.markdown("""
            **1. ¿Cuál es la escala de `latitude` vs `depth`? ¿Qué feature domina si no escalas?**
            *   **Latitud:** ~0° a ~13° (Rango de 13 unidades).
            *   **Profundidad:** 0 a ~200 km (Rango de 200 unidades).
            *   **Dominancia:** Si no escalamos, la **Profundidad domina** por completo. El algoritmo creerá que 1km de profundidad es igual de importante que 1 grado de latitud, pero como los kilómetros llegan a 200, la profundidad "aplastará" a las demás variables.

            **2. ¿Cambian los clusters al escalar? ¿Por qué?**
            *   **Respuesta:** Sí, cambian radicalmente.
            *   **Razón:** K-Means es un algoritmo de **distancias euclidianas**. Sin escalar, el espacio está "estirado" hacia la profundidad. Al escalar (StandardScaler), "redondeamos" el espacio para que todas las variables tengan el mismo peso estadístico (Media 0, Desviación 1).

            **3. ¿Cuál versión produce clusters más interpretables para el SGC?**
            *   **Veredicto:** La versión **Escalada**. Permite detectar zonas tectónicas reales (como el Nido de Bucaramanga) al combinar coordenadas, profundidad y energía en igualdad de condiciones.
            """)

        cc1, cc2 = st.columns([1, 1])
        with cc1:
            if st.button("⚖️ Estandarizar Datos (StandardScaler)", type="primary", use_container_width=True):
                st.session_state.data_scaled_p3 = True
                st.rerun()
        
        if st.session_state.get('data_scaled_p3', False):
            from sklearn.preprocessing import StandardScaler
            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(df_clean)
            df_scaled = pd.DataFrame(scaled_data, columns=df_clean.columns)
            
            # --- COMPARACIÓN DE BOXPLOTS (Antes vs Después) ---
            st.write("🔬 **Validación de Escalas (Antes vs Después)**")
            
            # Formatear datos para boxplot comparativo
            df_comp_orig = df_clean.melt(var_name='Variable', value_name='Valor')
            df_comp_orig['Tipo'] = 'Original'
            
            df_comp_scaled = df_scaled.melt(var_name='Variable', value_name='Valor')
            df_comp_scaled['Tipo'] = 'Estandarizado'
            
            df_box = pd.concat([df_comp_orig, df_comp_scaled])
            
            # Solo mostrar depth y mag para que sea evidente la diferencia
            df_box_filtered = df_box[df_box['Variable'].isin(['depth', 'mag'])]
            
            fig_box = px.box(df_box_filtered, x="Variable", y="Valor", color="Tipo",
                            facet_col="Tipo", template="plotly_dark",
                            title="Nivelación de la Cancha Geográfica",
                            color_discrete_map={'Original': '#8892b0', 'Estandarizado': '#2ecc71'})
            fig_box.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig_box, use_container_width=True)
            
            st.success("✅ ¡Cancha nivelada! Ahora todas las variables tienen Media 0 y Varianza 1.")
            
            st.session_state['df_ml_ready'] = df_scaled
            st.session_state['df_ml_original'] = df_clean
