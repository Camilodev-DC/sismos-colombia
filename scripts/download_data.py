import pandas as pd
import os
from datetime import datetime

def download_seismic_data():
    """
    Descarga datos sísmicos del USGS utilizando los parámetros proporcionados.
    Guarda el resultado en data/sismos_colombia.csv
    """
    print("🚀 Iniciando descarga de datos desde USGS...")
    
    # URL proporcionada por el profesor
    url = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query"
        "?format=csv&starttime=2010-01-01&endtime=2026-02-20"
        "&minlatitude=-4.5&maxlatitude=13.5"
        "&minlongitude=-82&maxlongitude=-66.5"
        "&minmagnitude=1.5&orderby=time&limit=20000"
    )
    
    try:
        # Descarga directa con pandas
        df = pd.read_csv(url)
        
        # Verificar que la carpeta data existe
        os.makedirs('data', exist_ok=True)
        
        output_path = 'data/sismos_colombia.csv'
        df.to_csv(output_path, index=False)
        
        print(f"✅ ¡Descarga exitosa!")
        print(f"📊 Total de sismos recuperados: {len(df)}")
        print(f"📍 Datos guardados en: {output_path}")
        
        # Mostrar las primeras filas y resumen
        print("\nPrimeras 5 filas de datos:")
        print(df.head())
        
        return df

    except Exception as e:
        print(f"❌ Error al descargar los datos: {e}")
        return None

if __name__ == "__main__":
    download_seismic_data()
