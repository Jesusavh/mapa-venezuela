import folium
import json
from folium.utilities import JsCode
from folium.features import GeoJson, GeoJsonTooltip, FeatureGroup
from branca.element import Element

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
    # Usamos .get() para evitar errores si la propiedad 'municipio' no existe
    municipio_nombre = feature['properties'].get('municipio', 'default_value')
    
    # Crea un número único a partir del nombre y lo ajusta al rango de colores (24-bit)
    color_code = hash(municipio_nombre) % 0xFFFFFF
    
    # Formatea el número como un color hexadecimal de 6 dígitos (ej: #a1b2c3)
    color_hex = f'#{color_code:06x}'
    
    return {
        'fillColor': color_hex,
        'color': 'black',       # Color del borde
        'weight': 0.5,          # Grosor del borde
        'fillOpacity': 1,    # Aumentamos un poco la opacidad para que los colores se vean mejor
    }
    
def color_ESTADOS(feature):
    """Genera un color hexadecimal a partir del hash del nombre del municipio."""
    # Usamos .get() para evitar errores si la propiedad 'municipio' no existe
    estado_nombre = feature['properties'].get('ESTADO', 'default_value')
    
    # Crea un número único a partir del nombre y lo ajusta al rango de colores (24-bit)
    color_code = hash(estado_nombre) % 0xFFFFFF
    
    # Formatea el número como un color hexadecimal de 6 dígitos (ej: #a1b2c3)
    color_hex = f'#{color_code:06x}'
    
    return {
        'fillColor': color_hex,
        'color': 'black',       # Color del borde
        'weight': 0.5,          # Grosor del borde
        'fillOpacity': 1,    # Aumentamos un poco la opacidad para que los colores se vean mejor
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
    
try:
    with open('estados2.geojson', 'r', encoding='utf-8') as f:
        geojson_estados2_data = json.load(f)
except FileNotFoundError:
    print("Error: El archivo 'estados.geojson' no fue encontrado.")
    exit()

# 3. Now you can safely call the function with the defined variable
estados_municipios = get_municipios_por_estado(geojson_data)

# 4. Continue with the rest of the code to create the map
m = folium.Map(location=[8.0, -66.0], zoom_start=6)

# Crea un FeatureGroup para la capa de municipios
municipios_fg = folium.FeatureGroup(name='Municipios', show=False).add_to(m)

# Le daremos un estilo diferente: sin relleno y con un borde más grueso y de otro color.
folium.GeoJson(
    geojson_estados_data,
    name='Delimitaciones de Estados de Venezuela',
    tooltip=folium.GeoJsonTooltip(
        fields=['ESTADO'],  # El campo de properties que quieres mostrar
        aliases=['Estado:'] # El texto que aparecerá
    ),
    style_function=lambda x: {
        'fillColor': 'transparent', # Sin color de relleno
        'color': 'red',             # Color del borde
        'weight': 2,                # Grosor del borde
    },
    highlight_function=lambda x: {
        'fillColor': 'yellow',      # Color al pasar el mouse
        'color': 'black',
        'weight': 3,
        'fillOpacity': 0.5
    }
).add_to(m)

# Añade la capa de municipios a su FeatureGroup
folium.GeoJson(
    geojson_data,
    tooltip=folium.GeoJsonTooltip(fields=['ent_fdral', 'municipio'], aliases=['Estado', 'Municipio']),
    style_function=color_municipio,
    highlight_function=lambda x: {'fillColor': '#007bff', 'color': 'white', 'weight': 2, 'fillOpacity': 0.8}
).add_to(municipios_fg)

folium.GeoJson(
    geojson_estados2_data,
    name='Estados de Venezuela',
    show=False,
    tooltip=folium.GeoJsonTooltip(
        fields=['ESTADO'],  # El campo de properties que quieres mostrar
        aliases=['Estado:'] # El texto que aparecerá
    ),
    
    style_function=color_ESTADOS,
    highlight_function=lambda x: {
        'fillColor': 'PURPLE',      # Color al pasar el mouse
        'color': 'black',
        'weight': 3,
        'fillOpacity': 0.5
    }
).add_to(m)

# Añade un control de capas para poder activar/desactivar la visualización
# Añade el control de capas
layer_control = folium.LayerControl().add_to(m)

# ... (the rest of your code to add the HTML and JavaScript)
# Utiliza Javascript para controlar el orden de las capas

js_code = f"""
    var municipios_layer = {municipios_fg.get_name()};
    var layerControl = {layer_control.get_name()};
    {m.get_name()}.on('load', function() {{
        layerControl.on('layeradd', function (e) {{
            if (e.layer._leaflet_id === municipios_layer._leaflet_id) {{
                municipios_layer.bringToFront();
            }}
        }});
    }});
"""
# Agrega el código JavaScript como un Elemento a la raíz del script del mapa.
m.get_root().add_child(Element(f"<script>{js_code}</script>"))
m.save("mapa_venezuela.html")
print("¡Mapa 'mapa_venezuela.html' creado exitosamente!")