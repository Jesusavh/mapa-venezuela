import folium
import json
from folium.utilities import JsCode
from folium.features import GeoJson, GeoJsonTooltip, FeatureGroup

# 1. Define the function BEFORE using it
def get_municipios_por_estado(geojson_data):
    estados_municipios = {}
    for feature in geojson_data['features']:
        properties = feature['properties']
        estado = properties.get('ent_fdral')
        municipio = properties.get('municipio')
        if estado and municipio:
            if estado not in estados_municipios:
                estados_municipios[estado] = set()
            estados_municipios[estado].add(municipio)
    return {estado: sorted(list(municipios)) for estado, municipios in estados_municipios.items()}

# Función para generar un color único y consistente basado en el nombre del municipio
def color_municipio(feature):
    """Genera un color hexadecimal a partir del hash del nombre del municipio."""
    municipio_nombre = feature['properties'].get('municipio', 'default_value')
    color_code = hash(municipio_nombre) % 0xFFFFFF
    color_hex = f'#{color_code:06x}'
    
    return {
        'fillColor': color_hex,
        'color': 'black',
        'weight': 0.5,
        'fillOpacity': 1,
    }

# NEW: Dictionary to store colors for consistent state coloring
colors_estados_dict = {}
def color_estado(feature):
    """Generates a unique and consistent hexadecimal color based on the state name."""
    estado_nombre = feature['properties'].get('ESTADO', 'default_value')
    
    if estado_nombre not in colors_estados_dict:
        color_code = hash(estado_nombre) % 0xFFFFFF
        colors_estados_dict[estado_nombre] = f'#{color_code:06x}'
        
    return {
        'fillColor': colors_estados_dict[estado_nombre],
        'color': 'black',
        'weight': 1,
        'fillOpacity': 0.8
    }

# 2. Load the GeoJSON data
try:
    with open('municipalities.geojson', 'r', encoding='utf-8') as f:
        geojson_data = json.load(f)
except FileNotFoundError:
    print("Error: The file 'municipalities.geojson' was not found.")
    exit()
    
# Cargar el NUEVO GeoJSON de los estados
try:
    with open('estados.geojson', 'r', encoding='utf-8') as f:
        geojson_estados_data = json.load(f)
except FileNotFoundError:
    print("Error: El archivo 'estados.geojson' no fue encontrado.")
    exit()
    
# NEW: Load the new GeoJSON file for colored states
try:
    with open('estados2.geojson', 'r', encoding='utf-8') as f:
        geojson_estados2_data = json.load(f)
except FileNotFoundError:
    print("Error: El archivo 'estados2.geojson' no fue encontrado.")
    exit()

# 3. Now you can safely call the function with the defined variable
estados_municipios = get_municipios_por_estado(geojson_data)

# 4. Continue with the rest of the code to create the map
m = folium.Map(location=[8.0, -66.0], zoom_start=6)

# NEW: Create a FeatureGroup for states to manage them easily
estados_group = FeatureGroup(name='Visualización de Estados').add_to(m)
municipios_group = FeatureGroup(name='Municipios').add_to(m)

# Original layer for outlines (now in the estados_group)
folium.GeoJson(
    geojson_estados_data,
    name='Solo Delimitaciones',
    show=True, # Visible by default
    tooltip=folium.GeoJsonTooltip(
        fields=['ESTADO'],
        aliases=['Estado:']
    ),
    style_function=lambda x: {
        'fillColor': 'transparent',
        'color': 'red',
        'weight': 2,
    },
    highlight_function=lambda x: {
        'fillColor': 'yellow',
        'color': 'black',
        'weight': 3,
        'fillOpacity': 0.5
    }
).add_to(estados_group)

# NEW: Layer with states colored from estados2.geojson
folium.GeoJson(
    geojson_estados2_data,
    name='Estados por Colores',
    show=True, # Hidden by default
    tooltip=folium.GeoJsonTooltip(fields=['ESTADO'], aliases=['Estado:']),
    style_function=color_estado,
    highlight_function=lambda x: {
        'fillColor': 'yellow',
        'color': 'black',
        'weight': 3,
        'fillOpacity': 0.5
    }
).add_to(estados_group)

# Add the municipalities layer (now in its own FeatureGroup)
folium.GeoJson(
    geojson_data,
    name='Municipios',
    show=True,
    tooltip=folium.GeoJsonTooltip(fields=['ent_fdral', 'municipio'], aliases=['Estado', 'Municipio']),
    style_function=color_municipio,
    highlight_function=lambda x: {'fillColor': '#007bff', 'color': 'white', 'weight': 2, 'fillOpacity': 0.8}
).add_to(municipios_group)

# Añade un control de capas para poder activar/desactivar la visualización
folium.LayerControl().add_to(m)

m.save("mapa_venezuela4.html")
print("¡Mapa 'mapa_venezuela4.html' creado exitosamente!")