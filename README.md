# Sismicidad Colombia: Un Enfoque CRISP-DM 🌋🇨🇴

Este proyecto aplica la metodología **CRISP-DM** para identificar automáticamente zonas sísmicas en Colombia utilizando Machine Learning (Clustering).

## 🚀 Objetivo del Proyecto
¿Es posible identificar automáticamente zonas sísmicas diferenciadas en Colombia utilizando únicamente las características instrumentales de los sismos?

---

## 📊 Metodología CRISP-DM (Seguimiento)

### 1. Comprensión del Negocio (Business Understanding) ✅
- **Objetivo:** Diferenciación de zonas sísmicas para gestión de riesgo.
- **Técnica de ML:** Aprendizaje No Supervisado (Clustering).
- **Alcance:** Uso de datos instrumentales (Latitud, Longitud, Profundidad, Magnitud).

### 2. Comprensión de los Datos (Data Understanding) ⏳
- *Próximamente: Adquisición de datos del Servicio Geológico Colombiano (SGC) o USGS.*

### 3. Preparación de los Datos (Data Preparation) ⏳
- *Próximamente: Limpieza, normalización y manejo de outliers.*

### 4. Modelado (Modeling) ⏳
- *Próximamente: K-Means, DBSCAN, Gaussian Mixture Models.*

### 5. Evaluación (Evaluation) ⏳
- *Próximamente: Silueta, Validación con fallas geológicas locales.*

### 6. Despliegue (Deployment) ⏳
- *Próximamente: Dashboard interactivo en Streamlit.*

---

## 🛠️ Configuración del Entorno

Para ejecutar este proyecto de forma local y autocontenida:

1. **Clonar el repositorio:**
   ```bash
   git clone <url-del-repo>
   cd proyecto_ml_geologia
   ```

2. **Crear entorno virtual:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Linux/Mac
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Descargar datos:**
   ```bash
   ./venv/bin/python scripts/download_data.py
   ```

5. **Ejecutar el Dashboard:**
   ```bash
   ./venv/bin/streamlit run app.py
   ```

## 📦 Librerías Principales
- **Análisis de Datos:** `pandas`, `numpy`.
- **Machine Learning:** `scikit-learn`.
- **Geo-espacial:** `geopandas`, `folium`.
- **Visualización:** `plotly`, `streamlit`.
