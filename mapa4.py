import folium
import json
from folium.plugins import Search, MarkerCluster # Importamos Search y MarkerCluster

# 1. Definir las funciones ANTES de usarlas
def get_municipios_por_estado(geojson_data):
    """Extrae y organiza los municipios por cada estado desde el GeoJSON."""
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

def color_municipio(feature):
    """Genera un color hexadecimal a partir del hash del nombre del municipio."""
    municipio_nombre = feature['properties'].get('municipio', 'default_value')
    color_code = hash(municipio_nombre) & 0xFFFFFF
    color_hex = f'#{color_code:06x}'
    return {
        'fillColor': color_hex,
        'color': 'black',
        'weight': 0.5,
        'fillOpacity': 1,
    }

colors_estados_dict = {}
def color_estado(feature):
    """Genera un color único y consistente basado en el nombre del estado."""
    estado_nombre = feature['properties'].get('ESTADO', 'default_value')
    if estado_nombre not in colors_estados_dict:
        color_code = hash(estado_nombre) & 0xFFFFFF
        colors_estados_dict[estado_nombre] = f'#{color_code:06x}'
    return {
        'fillColor': colors_estados_dict[estado_nombre],
        'color': 'black',
        'weight': 1,
        'fillOpacity': 0.8
    }

# 2. Cargar los datos GeoJSON
try:
    with open('municipalities.geojson', 'r', encoding='utf-8') as f:
        geojson_data = json.load(f)
    with open('estados.geojson', 'r', encoding='utf-8') as f:
        geojson_estados_data = json.load(f)
    with open('estados2.geojson', 'r', encoding='utf-8') as f:
        geojson_estados2_data = json.load(f)
except FileNotFoundError as e:
    print(f"Error: No se encontró el archivo {e.filename}.")
    exit()

# 3. Llamar a la función para obtener la lista
estados_municipios = get_municipios_por_estado(geojson_data)

# 4. Crear el mapa
m = folium.Map(location=[8.0, -66.0], zoom_start=6)

# 5. Crear grupos de capas (FeatureGroup)
estados_group = folium.FeatureGroup(name='Capas de Estados', show=True).add_to(m)
municipios_group = folium.FeatureGroup(name='Capa de Municipios', show=False).add_to(m) # Oculto por defecto
farmacias_group = folium.FeatureGroup(name='Farmacias', show=True).add_to(m)

# Capa de solo delimitaciones de estados
folium.GeoJson(
    geojson_estados_data,
    name='Solo Delimitaciones',
    tooltip=folium.GeoJsonTooltip(fields=['ESTADO'], aliases=['Estado:']),
    style_function=lambda x: {'fillColor': 'transparent', 'color': 'red', 'weight': 2},
    highlight_function=lambda x: {'fillColor': 'yellow', 'color': 'black', 'weight': 3, 'fillOpacity': 0.5}
).add_to(estados_group)

# Capa de estados con colores
folium.GeoJson(
    geojson_estados2_data,
    name='Estados por Colores',
    show=False, # Oculto por defecto para no solaparse
    tooltip=folium.GeoJsonTooltip(fields=['ESTADO'], aliases=['Estado:']),
    style_function=color_estado,
    highlight_function=lambda x: {'fillColor': 'yellow', 'color': 'black', 'weight': 3, 'fillOpacity': 0.5}
).add_to(estados_group)

# Capa de municipios (la usaremos para la búsqueda)
municipios_layer = folium.GeoJson(
    geojson_data,
    name='Municipios',
    tooltip=folium.GeoJsonTooltip(fields=['ent_fdral', 'municipio'], aliases=['Estado', 'Municipio']),
    style_function=color_municipio,
    highlight_function=lambda x: {'fillColor': '#007bff', 'color': 'white', 'weight': 2, 'fillOpacity': 0.8}
).add_to(municipios_group)


# ==============================================================================
# NUEVO: Panel de Búsqueda de Municipios
# ==============================================================================
# Se añade un buscador que buscará en la capa 'municipios_layer'
# buscará por la propiedad 'municipio' del GeoJSON.
search = Search(
    layer=municipios_layer,
    geom_type='Polygon',
    placeholder='Buscar municipio...',
    collapsed=False,
    search_label='municipio', # Propiedad del GeoJSON por la que se buscará
    search_zoom=10,
    position='topleft'
).add_to(m)


# ==============================================================================
# NUEVO: Cómo agregar las farmacias
# ==============================================================================
# 1. Supongamos que tienes tus datos de farmacias en una lista de diccionarios.
#    Cada farmacia necesita un nombre, latitud y longitud.
datos_farmacias = [
    {'nombre': 'Farmatodo El Tigre', 'lat': 8.887, 'lon': -64.25},
    {'nombre': 'Farmacia La Principal', 'lat': 8.892, 'lon': -64.245},
    # ... puedes tener cientos o miles de farmacias aquí
]

# 2. Para manejar muchos marcadores, es mejor usar MarkerCluster.
#    Agrupa los marcadores cercanos en un solo círculo numerado.
marker_cluster = MarkerCluster().add_to(farmacias_group)

# 3. Itera sobre tus datos y añade cada farmacia al cluster.
for farmacia in datos_farmacias:
    folium.Marker(
        location=[farmacia['lat'], farmacia['lon']],
        popup=f"<strong>{farmacia['nombre']}</strong>", # Lo que se ve al hacer clic
        tooltip='Haz clic para ver detalles'
    ).add_to(marker_cluster)

# ==============================================================================
# NUEVO: Panel lateral con la lista de Estados y Municipios
# ==============================================================================
# Crear una barra lateral como la de la imagen requiere HTML/CSS/JS.
# Aquí tienes un ejemplo de cómo generar el HTML para esa lista.
# Puedes guardar esto en un archivo .html y vincularlo o insertarlo
# en la plantilla del mapa después de generarlo.

html_sidebar = """
<div id='sidebar' style='position: fixed; top: 10px; right: 10px; width: 250px; height: 90%;
                         background-color: white; border: 1px solid grey; z-index: 1000;
                         overflow-y: auto; padding: 10px; font-family: sans-serif;'>
    <h4>Lista de Municipios</h4>
"""

for estado, municipios_lista in sorted(estados_municipios.items()):
    html_sidebar += f"<details><summary><b>{estado}</b></summary><ul>"
    for mun in municipios_lista:
        html_sidebar += f"<li>{mun}</li>"
    html_sidebar += "</ul></details>"

html_sidebar += "</div>"

# Agregamos el HTML al mapa
m.get_root().html.add_child(folium.Element(html_sidebar))


# Añade el control de capas al final
folium.LayerControl().add_to(m)

# Guarda el mapa
m.save("mapa_venezuela_interactivo.html")
print("¡Mapa 'mapa_venezuela_interactivo.html' creado exitosamente!")