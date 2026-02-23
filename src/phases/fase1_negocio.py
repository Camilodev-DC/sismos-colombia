import streamlit as st

def mostrar_fase_1():
    st.subheader("🇨🇴 Colombia: Zonificación Autónoma y el Enigma de la Triple Unión")
    st.markdown("""
    Aunque sabemos que Colombia se mueve constantemente, no existe un mapa dictado por la naturaleza que nos diga exactamente dónde termina una zona sísmica y empieza otra. Históricamente, estas zonas se han definido por criterios geológicos subjetivos.

    **¿Por qué ahora?** El Servicio Geológico Colombiano (SGC) genera hoy miles de registros instrumentales anuales. Un analista humano ya no puede "visualizar" manualmente los patrones ocultos en esta avalancha de Big Data. Aprovechando la **Triple Unión** de placas y el fenómeno del **Nido de Bucaramanga**, nos planteamos el reto de utilizar inteligencia artificial para dibujar este mapa de forma objetiva.
    
    **¿Es posible identificar automáticamente zonas sísmicas diferenciadas utilizando solo datos instrumentales para eliminar sesgos en la planificación territorial?**
    """)

    with st.expander("⚠️ El Valor Público: ¿Por qué esto le importa al Estado?"):
        st.write("""
        **La gestión del riesgo es una responsabilidad estratégica.** Para el Sector Público, un sismo es una amenaza directa a la infraestructura crítica (hospitales, puentes, represas) y a la vida ciudadana.
        
        Lograr una **Zonificación Autónoma de Amenaza** dictada por los datos permite:
        1.  **Priorizar la Inversión:** ¿Dónde debemos reforzar infraestructura de transporte primero?
        2.  **Actualizar la Norma NSR-10:** Ajustar las exigencias de construcción basado en la realidad sísmica detectada, no en suposiciones.
        3.  **Optimizar la Respuesta:** Entender los clústeres permite a la UNGRD pre-ubicar recursos de socorro en nodos estratégicos.
        """)

    st.markdown("---")

    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🏛️ Misión y Estrategia Pública")
        st.info("""
        - **Específico:** Delimitar **Zonas de Amenaza** objetivas mediante Clustering Espacial.
        - **Medible:** Validar la coherencia con el **Nido de Bucaramanga** (nuestro "clúster de control" natural).
        - **Alcanzable:** Uso de bases de datos instrumentales USGS (2010-2025).
        - **Relevante:** Base técnica para la toma de decisiones en el ordenamiento territorial nacional.
        """)
        
        with st.expander("🤖 El Enfoque Científico: Zonificación Autónoma"):
            st.write("""
            Utilizamos **Clustering** (Aprendizaje No Supervisado) porque no buscamos predecir un valor, sino **descubrir estructuras geológicas latentes**. 
            
            Al no tener etiquetas previas, dejamos que la máquina agrupe los eventos por su similitud intrínseca (coordenadas, profundidad y energía). Si el modelo es exitoso, deberá identificar de forma autónoma el Nido de Bucaramanga, validando así su precisión para detectar otras zonas menos evidentes.
            """)
    
    with col2:
        st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Fallas_activas_de_Colombia.png/400px-Fallas_activas_de_Colombia.png", 
                 caption="Configuración Tectónica de Colombia (Referencia)")

    st.markdown("---")
    
    # Nueva sección: Stakeholders, Hipótesis y Alcance
    col_u, col_h, col_s = st.columns(3)
    
    with col_u:
        st.subheader("📋 Stakeholders")
        st.info("""
        1. **SGC:** Validación de micro-zonificación profunda.
        2. **UNGRD:** Optimización de nodos de logística de emergencia.
        3. **Alcaldías:** Sustento técnico para Planes de Ordenamiento Territorial (POT).
        """)

    with col_h:
        st.subheader("🔮 Hipótesis")
        st.success("""
        Estimamos descubrir entre **5 y 8 zonas diferenciadas**, donde el Nido de Bucaramanga actúe como el epicentro de validación de nuestra red neuronal/algoritmo.
        """)

    with col_s:
        st.subheader("🛑 Alcance")
        st.warning("""
        - **Análisis Espacial:** Caracterización objetiva del "dónde".
        - **NO Predicción:** La ciencia no permite predecir el "cuándo".
        - **Fuente:** Registros oficiales USGS procesados por big data.
        """)
