import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import os

def process_eez_assignment():
    print("🚀 Iniciando procesamiento geoespacial con EEZ...")
    
    # 1. Cargar sismos
    csv_path = "data/sismos_colombia.csv"
    if not os.path.exists(csv_path):
        print("❌ No se encontró sismos_colombia.csv")
        return
    
    df = pd.read_csv(csv_path)
    geometry = [Point(xy) for xy in zip(df.longitude, df.latitude)]
    gdf_sismos = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    
    # 2. Cargar EEZ
    eez_path = "data/world_eez.geojson"
    if not os.path.exists(eez_path):
        print("❌ No se encontró world_eez.geojson")
        return
    
    gdf_eez = gpd.read_file(eez_path)
    
    # 3. Spatial Join
    # Esto asigna a cada sismo el país de la EEZ donde cayó
    print("🔍 Realizando cruzamiento espacial (Spatial Join)...")
    gdf_joined = gpd.sjoin(gdf_sismos, gdf_eez[['Country', 'geometry']], how="left", predicate="within")
    
    # 4. Limpieza de nombres
    country_map = {
        'Colombia': '🇨🇴 Colombia',
        'Venezuela': '🇻🇪 Venezuela',
        'Ecuador': '🇪🇨 Ecuador',
        'Panama': '🇵🇦 Panamá'
    }
    
    def finalize_country(row):
        # Prioridad 1: Resultado del Spatial Join
        if pd.notna(row['Country']):
            return country_map.get(row['Country'], row['Country'])
        
        # Prioridad 2: Si no cayó en EEZ (puede ser tierra firme), usar lógica de texto previa
        place = str(row['place']).lower()
        if 'colombia' in place: return '🇨🇴 Colombia'
        if 'venezuela' in place: return '🇻🇪 Venezuela'
        if 'ecuador' in place: return '🇪🇨 Ecuador'
        if 'panama' in place or 'panamá' in place: return '🇵🇦 Panamá'
        
        return 'Otras Regiones'

    gdf_joined['country_final'] = gdf_joined.apply(finalize_country, axis=1)
    
    # 5. Guardar resultados
    # Eliminamos las columnas extras de geopandas antes de guardar
    df_final = gdf_joined.drop(columns=['geometry', 'index_right', 'Country'])
    df_final = df_final.rename(columns={'country_final': 'country'})
    
    df_final.to_csv("data/sismos_procesados.csv", index=False)
    print("✅ Procesamiento completado. Archivo guardado en: data/sismos_procesados.csv")

if __name__ == "__main__":
    process_eez_assignment()
