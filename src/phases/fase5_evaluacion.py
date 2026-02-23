import streamlit as st
import pandas as pd
import plotly.express as px

def mostrar_fase_5():
    st.subheader("📊 Fase 5: Evaluación y Conclusiones del Negocio")
    st.write("""
    En esta etapa, evaluamos si el modelo matemático desarrollado en la Fase 4 cumple con nuestro objetivo principal:
    **Entregar herramientas accionables al Servicio Geológico Colombiano (SGC) para la gestión del riesgo sísmico territorial.**
    """)

    if 'p4_labels' not in st.session_state or 'p4_k' not in st.session_state:
        st.warning("⚠️ Debes entrenar el modelo en la **Fase 4** antes de poder evaluar los resultados aquí.")
        return

    # Extraer datos de la sesión guardada en Fase 4
    labels = st.session_state['p4_labels']
    df_original = st.session_state['df_ml_original']
    current_k = st.session_state['p4_k']

    # Crear el dataset final
    df_eval = df_original.copy()
    df_eval['Cluster'] = labels.astype(str)

    st.markdown("---")
    
    # 1. MÉTRICAS DE IMPACTO
    st.subheader("📏 1. Impacto del Modelo a Nivel Nacional")
    col1, col2, col3 = st.columns(3)
    
    col1.metric("Zonas Sísmicas Descubiertas", current_k)
    col2.metric("Sismos Analizados & Zonificados", f"{len(df_eval):,}")
    
    # Evaluar qué porcentaje del país requiere atención prioritaria (>5 Mag y <30km Prof)
    alta_amenaza = len(df_eval[(df_eval['mag'] >= 5.0) & (df_eval['depth'] <= 30)])
    porcentaje_critico = (alta_amenaza / len(df_eval)) * 100
    col3.metric("Focos de Alta Amenaza", f"{porcentaje_critico:.1f}%", help="Porcentaje de sismos superficiales históricos con magnitud destructiva (>5.0).")

    st.markdown("---")

    # 2. TRADUCCIÓN A POLÍTICA PÚBLICA (TABLA DE RIESGOS)
    st.subheader("🏛️ 2. Traducción a Política Pública (NSR-10)")
    st.write("¿Qué significa cada clúster para un alcalde o un ingeniero civil? Hemos traducido los patrones matemáticos en **Recomendaciones de Construcción**.")

    # Agrupar estadísticamente para la tabla de decisiones
    resumen_clusters = df_eval.groupby('Cluster').agg({
        'mag': 'mean',
        'depth': 'mean'
    }).reset_index()

    # Función heurística para determinar el riesgo
    def determinar_riesgo(row):
        if row['depth'] < 40 and row['mag'] > 4.5:
            return "🔴 Crítico (Superficial/Fuerte)"
        elif row['depth'] < 70:
            return "🟠 Alto (Intermedio)"
        elif row['depth'] > 120:
            return "🟡 Medio (Profundo pero amplio)"
        else:
            return "🟢 Bajo/Moderado"

    def determinar_politica(riesgo):
        if "Crítico" in riesgo:
            return "Evacuación rápida requerida. Refuerzo estructural máximo."
        elif "Alto" in riesgo:
            return "Sistemas de disipación sísmica recomendados."
        elif "Medio" in riesgo:
            return "Norma estándar funcional. Alerta por ondas largas."
        else:
            return "Construcción convencional permitida."

    resumen_clusters['Nivel de Amenaza'] = resumen_clusters.apply(determinar_riesgo, axis=1)
    resumen_clusters['Recomendación Política Pública'] = resumen_clusters['Nivel de Amenaza'].apply(determinar_politica)
    
    # Renombrar columnas para exportar/mostrar
    resumen_clusters.columns = ['ID Zona', 'Magnitud Promedio', 'Profundidad Promedio (km)', 'Nivel de Amenaza', 'Recomendación Política Pública']
    
    st.dataframe(resumen_clusters, use_container_width=True, hide_index=True)

    st.info("💡 **Conclusión del Proyecto:** El uso de Machine Learning (K-Means estandarizado) nos ha permitido pasar de un listado crudo de coordenadas a un **Mapa de Zonificación de Riesgo** objetivo y matemático, eliminando fronteras políticas arbitrarias y dibujando las verdaderas fronteras geológicas de Colombia.")

    st.markdown("---")

    # 3. ENTREGABLE FINAL (DESCARGA)
    st.subheader("💾 3. Entrega de Base de Datos Interactiva (CSV)")
    st.write("Descarga la base de datos oficial actualizada con la nueva volumetría de clústeres asignada por la Inteligencia Artificial.")

    csv = df_eval.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Descargar Dataset Zonificado Oficial",
        data=csv,
        file_name='dataset_colombia_zonificado.csv',
        mime='text/csv',
        type="primary"
    )
