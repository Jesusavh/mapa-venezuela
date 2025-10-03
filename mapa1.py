import folium
import json
from folium.utilities import JsCode
from folium.features import GeoJson, GeoJsonTooltip, FeatureGroup

# Función para generar color único por municipio
def color_municipio(feature):
    municipio_nombre = feature['properties'].get('municipio', 'default_value')
    color_code = hash(municipio_nombre) % 0xFFFFFF
    color_hex = f'#{color_code:06x}'
    return {
        'fillColor': color_hex,
        'color': 'black',
        'weight': 0.5,
        'fillOpacity': 1,
    }

# Función para generar color único por estado
def color_estado(feature):
    estado_nombre = feature['properties'].get('ent_fdral', 'default_value')
    color_code = hash(estado_nombre) % 0xFFFFFF
    color_hex = f'#{color_code:06x}'
    
    return {
        'fillColor': color_hex,
        'color': 'black',
        'weight': 0.5,
        'fillOpacity': 1,
    }

# Función para estilo solo contornos
# def estilo_contornos(feature):
#     return {
#         'fillColor': 'transparent',
#         'color': 'red',
#         'weight': 2,
#         'fillOpacity': 0,
#     }

# Cargar datos GeoJSON
try:
    with open('municipalities.geojson', 'r', encoding='utf-8') as f:
        geojson_data = json.load(f)
except FileNotFoundError:
    print("Error: The file 'municipalities.geojson' was not found.")
    exit()

try:
    with open('estados.geojson', 'r', encoding='utf-8') as f:
        geojson_estados_data = json.load(f)
except FileNotFoundError:
    print("Error: El archivo 'estados.geojson' no fue encontrado.")
    exit()

# Crear mapa
m = folium.Map(location=[8.0, -66.0], zoom_start=6)

# Crear grupo para estados
estados_group = FeatureGroup(name='Estados', show=True)
municipios_group = FeatureGroup(name='Municipios', show=False)

# Capa 1: Solo delimitaciones (visible por defecto)
folium.GeoJson(
    geojson_estados_data,
    name='Solo Delimitaciones',
    show=True,
    tooltip=folium.GeoJsonTooltip(fields=['ESTADO'], aliases=['Estado:']),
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

# Capa 2: Estados con colores (oculta por defecto)
folium.GeoJson(
    geojson_estados_data,
    name='Estados por Colores',
    show=False,
    tooltip=folium.GeoJsonTooltip(fields=['ESTADO'], aliases=['Estado:']),
    style_function=color_estado,
    highlight_function=lambda x: {
        'fillColor': 'yellow',
        'color': 'black',
        'weight': 3,
        'fillOpacity': 0.5
    }
).add_to(estados_group)

# Añadir municipios (siempre presente pero oculto inicialmente)
folium.GeoJson(
    geojson_data,
    name='Municipios',
    style_function=color_municipio,
    tooltip=folium.GeoJsonTooltip(fields=['ent_fdral', 'municipio'], 
                                aliases=['Estado', 'Municipio'])
).add_to(municipios_group)

# Añadir estados con diferentes estilos
# estados_contornos = folium.GeoJson(
#     geojson_estados_data,
#     name='Estados_contornos',
#     style_function=estilo_contornos,
#     tooltip=folium.GeoJsonTooltip(fields=['ESTADO'], aliases=['Estado:']),
#     show=False
# )

# estados_colores = folium.GeoJson(
#     geojson_estados_data,
#     name='Estados_colores',
#     style_function=color_estado,
#     tooltip=folium.GeoJsonTooltip(fields=['ESTADO'], aliases=['Estado:']),
#     show=True
# )

# estados_contornos.add_to(estados_group)
# estados_colores.add_to(estados_group)

# Añadir grupos al mapa
# estados_group.add_to(m)
# municipios_group.add_to(m)

# Añadir control de capas
folium.LayerControl().add_to(m)
# Obtener el ID del mapa para usar en JavaScript
map_id = m.get_name()

# Añadir botones personalizados para controlar la visualización
html = '''
<div style="position: fixed; top: 10px; right: 10px; z-index: 1000; background-color: white; padding: 10px; border-radius: 5px;">
    <button onclick="mostrarEstadosColores()" style="margin: 5px;">Estados con Colores</button>
    <button onclick="mostrarEstadosContornos()" style="margin: 5px;">Solo Contornos</button>
    <button onclick="mostrarMunicipios()" style="margin: 5px;">Municipios</button>
</div>

<script>
// Obtener referencia al mapa
function getMap() {{
    return {map_id};
}}

function mostrarEstadosColores() {
    map.eachLayer(function(layer) {
        if (layer.feature && layer.options) {
            if (layer.options.name === 'Estados_colores') {
                layer.setStyle(function(feature) {
                    return {
                        fillColor: '#' + (Math.floor(Math.random()*16777215).toString(16)),
                        color: 'black',
                        weight: 0.5,
                        fillOpacity: 1
                    };
                });
                layer.bringToBack();
            }
            if (layer.options.name === 'Estados_contornos') {
                layer.setStyle({fillOpacity: 0});
            }
        }
    });
}

function mostrarEstadosContornos() {
    map.eachLayer(function(layer) {
        if (layer.feature && layer.options) {
            if (layer.options.name === 'Estados_colores') {
                layer.setStyle({fillOpacity: 0});
            }
            if (layer.options.name === 'Estados_contornos') {
                layer.setStyle({
                    fillColor: 'transparent',
                    color: 'red',
                    weight: 2,
                    fillOpacity: 0
                });
                layer.bringToFront();
            }
        }
    });
}

function mostrarMunicipios() {
    map.eachLayer(function(layer) {
        if (layer.feature && layer.options) {
            if (layer.options.name === 'Municipios') {
                layer.setStyle(function(feature) {
                    return {
                        fillColor: '#' + (Math.floor(Math.random()*16777215).toString(16)),
                        color: 'black',
                        weight: 0.5,
                        fillOpacity: 1
                    };
                });
                layer.bringToFront();
            }
        }
    });
}

// Función para generar hash de una cadena (similar a Python hash())
function hashString(str) {{
    var hash = 0;
    for (var i = 0; i < str.length; i++) {{
        var char = str.charCodeAt(i);
        hash = ((hash << 5) - hash) + char;
        hash = hash & hash; // Convertir a entero de 32 bits
    }}
    return Math.abs(hash);
}}
</script>
'''

m.get_root().html.add_child(folium.Element(html))

# Guardar mapa
m.save("mapa_venezuela1.html")
print("¡Mapa 'mapa_venezuela1.html' creado exitosamente!")