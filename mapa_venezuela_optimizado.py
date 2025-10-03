import folium
import json
from folium.plugins import Search, MarkerCluster, Geocoder
import random

# 1. Definir las funciones ANTES de usarlas
def get_municipios_por_estado(geojson_data):
    """Extrae y organiza los municipios por cada estado desde el GeoJSON."""
    estados_municipios = {}
    municipios_data = {}

    for feature in geojson_data['features']:
        properties = feature['properties']
        estado = properties.get('ent_fdral')
        municipio = properties.get('municipio')
        geometry = feature['geometry']

        if estado and municipio:
            if estado not in estados_municipios:
                estados_municipios[estado] = set()
            estados_municipios[estado].add(municipio)

            # Guardar información del municipio para búsqueda
            municipios_data[municipio] = {
                'estado': estado,
                'centroide': geometry['coordinates'][0][0] if geometry['type'] == 'Polygon' else geometry['coordinates'][0][0][0]
            }

    return {estado: sorted(list(municipios)) for estado, municipios in estados_municipios.items()}, municipios_data

def get_color_for_municipio(municipio_nombre):
    """Genera un color único y consistente para cada municipio."""
    random.seed(hash(municipio_nombre) % 10000)
    r = random.randint(50, 200)
    g = random.randint(50, 200)
    b = random.randint(50, 200)
    return f'rgb({r}, {g}, {b})'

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

# 2. Cargar los datos GeoJSON y población
try:
    with open('municipalities.geojson', 'r', encoding='utf-8') as f:
        geojson_data = json.load(f)
    with open('estados.geojson', 'r', encoding='utf-8') as f:
        geojson_estados_data = json.load(f)
    with open('estados2.geojson', 'r', encoding='utf-8') as f:
        geojson_estados2_data = json.load(f)
    with open('poblacion_estado.json', 'r', encoding='utf-8') as f:
        poblacion_data = json.load(f)
except FileNotFoundError as e:
    print(f"Error: No se encontró el archivo {e.filename}.")
    exit()

# 3. Crear diccionario de población por estado
poblacion_por_estado = {estado['estados']: estado['poblacion'] for estado in poblacion_data}

# 4. Obtener municipios organizados y datos para búsqueda
estados_municipios, municipios_data = get_municipios_por_estado(geojson_data)

# 5. Crear el mapa
m = folium.Map(location=[8.0, -66.0], zoom_start=6)

# 6. Crear grupos de capas (FeatureGroup)
estados_group = folium.FeatureGroup(name='Capas de Estados', show=True).add_to(m)
municipios_group = folium.FeatureGroup(name='Capa de Municipios', show=False).add_to(m)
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
    show=False,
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
# NUEVO: Farmacias con más datos y organización por municipio
# ==============================================================================
datos_farmacias = [
    {'nombre': 'Farmatodo El Tigre', 'lat': 8.887, 'lon': -64.25, 'direccion': 'Centro, El Tigre', 'municipio': 'Sir Arthur McGregor'},
    {'nombre': 'Farmacia La Principal', 'lat': 8.892, 'lon': -64.245, 'direccion': 'Av. Bolívar, El Tigre', 'municipio': 'Sir Arthur McGregor'},
    {'nombre': 'Farmatodo Caracas', 'lat': 10.4696, 'lon': -66.8037, 'direccion': 'Centro de Caracas', 'municipio': 'Libertador'},
    {'nombre': 'Locatel Maracaibo', 'lat': 10.6666, 'lon': -71.6124, 'direccion': 'Centro, Maracaibo', 'municipio': 'Maracaibo'},
    {'nombre': 'Farmatodo Valencia', 'lat': 10.1620, 'lon': -67.9071, 'direccion': 'Centro, Valencia', 'municipio': 'Valencia'},
    {'nombre': 'Farmacia San Diego', 'lat': 10.2558, 'lon': -67.9536, 'direccion': 'San Diego, Carabobo', 'municipio': 'San Diego'},
]

# Organizar farmacias por municipio
farmacias_por_municipio = {}
for farmacia in datos_farmacias:
    municipio = farmacia['municipio']
    if municipio not in farmacias_por_municipio:
        farmacias_por_municipio[municipio] = []
    farmacias_por_municipio[municipio].append(farmacia)

marker_cluster = MarkerCluster(
    name='Farmacias',
    overlay=True,
    control=True,
    icon_create_function=None
).add_to(farmacias_group)

for farmacia in datos_farmacias:
    popup_html = f"""
    <div style="width: 200px; font-family: Arial, sans-serif;">
        <h4 style="color: #2E7D32; margin-bottom: 10px; border-bottom: 1px solid #ddd; padding-bottom: 5px;">
            🏥 {farmacia['nombre']}
        </h4>
        <p style="margin: 5px 0;"><strong>📍 Dirección:</strong> {farmacia['direccion']}</p>
        <p style="margin: 5px 0;"><strong>🏛️ Municipio:</strong> {farmacia['municipio']}</p>
        <p style="margin: 5px 0;"><strong>📞 Teléfono:</strong> (0212) 555-0123</p>
        <p style="margin: 5px 0;"><strong>🕒 Horario:</strong> 7:00 AM - 10:00 PM</p>
    </div>
    """

    folium.Marker(
        location=[farmacia['lat'], farmacia['lon']],
        popup=popup_html,
        tooltip=farmacia['nombre'],
        icon=folium.Icon(color='green', icon='plus', prefix='fa')
    ).add_to(marker_cluster)

# ==============================================================================
# NUEVO: Panel de búsqueda y filtros mejorado
# ==============================================================================
search_html = f"""
<div id="search-panel" style="position: fixed; top: 10px; left: 10px; background: white; padding: 15px;
                              border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 1000;
                              width: 300px; max-width: calc(100vw - 20px); font-family: Arial, sans-serif;">

    <div style="margin-bottom: 15px;">
        <h4 style="margin: 0 0 10px 0; color: #333; font-size: 16px;">🔍 Buscar en Venezuela</h4>

        <!-- Campo de búsqueda unificado -->
        <input type="text" id="search-input" placeholder="Buscar municipios, estados o farmacias..."
               style="width: 100%; padding: 8px 12px; border: 2px solid #ddd; border-radius: 5px;
                      font-size: 14px; box-sizing: border-box;"
               onkeyup="filtrarResultados()">

        <!-- Filtros por tipo -->
        <div id="filter-buttons" style="margin-top: 8px; display: flex; gap: 5px; flex-wrap: wrap;">
            <button onclick="setFilter('todos')" class="filter-btn active"
                    style="padding: 4px 8px; border: 1px solid #007bff; background: #007bff; color: white;
                           border-radius: 3px; font-size: 11px; cursor: pointer;">Todos</button>
            <button onclick="setFilter('municipios')" class="filter-btn"
                    style="padding: 4px 8px; border: 1px solid #28a745; background: transparent; color: #28a745;
                           border-radius: 3px; font-size: 11px; cursor: pointer;">Municipios</button>
            <button onclick="setFilter('estados')" class="filter-btn"
                    style="padding: 4px 8px; border: 1px solid #ffc107; background: transparent; color: #ffc107;
                           border-radius: 3px; font-size: 11px; cursor: pointer;">Estados</button>
            <button onclick="setFilter('farmacias')" class="filter-btn"
                    style="padding: 4px 8px; border: 1px solid #dc3545; background: transparent; color: #dc3545;
                           border-radius: 3px; font-size: 11px; cursor: pointer;">Farmacias</button>
        </div>
    </div>

    <!-- Resultados de búsqueda -->
    <div id="search-results" style="max-height: 300px; overflow-y: auto; border-top: 1px solid #eee; padding-top: 10px;">
        <div id="resultados-placeholder" style="color: #666; font-size: 12px; text-align: center;">
            Escribe para buscar...
        </div>
    </div>
</div>

<style>
.filter-btn:hover {{
    opacity: 0.8;
}}

.filter-btn.active {{
    background: var(--color) !important;
    color: white !important;
}}

#search-results::-webkit-scrollbar {{
    width: 4px;
}}

#search-results::-webkit-scrollbar-track {{
    background: #f1f1f1;
}}

#search-results::-webkit-scrollbar-thumb {{
    background: #c1c1c1;
    border-radius: 2px;
}}

@media (max-width: 768px) {{
    #search-panel {{
        width: calc(100vw - 20px) !important;
        left: 0 !important;
        top: 0 !important;
        border-radius: 0 !important;
        max-height: 200px !important;
    }}
}}
</style>
"""

# ==============================================================================
# NUEVO: Panel lateral mejorado y compacto
# ==============================================================================
sidebar_html = f"""
<div id='sidebar' style='position: fixed; top: 10px; right: 10px; width: 280px; max-width: calc(100vw - 20px);
                         height: calc(100vh - 20px); background: rgba(255,255,255,0.95);
                         border-radius: 10px; box-shadow: 0 4px 20px rgba(0,0,0,0.1);
                         z-index: 999; overflow-y: auto; padding: 15px; font-family: Arial, sans-serif;
                         backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.2);'>

    <!-- Header compacto -->
    <div style="text-align: center; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 1px solid #eee;">
        <h4 style="margin: 0; color: #333; font-size: 14px;">📊 Información Venezuela</h4>
    </div>

    <!-- Estadísticas rápidas -->
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 15px;">
        <div style="background: #e3f2fd; padding: 8px; border-radius: 5px; text-align: center;">
            <div style="color: #1976d2; font-size: 16px; font-weight: bold;">{len(estados_municipios)}</div>
            <div style="color: #666; font-size: 10px;">Estados</div>
        </div>
        <div style="background: #fff3e0; padding: 8px; border-radius: 5px; text-align: center;">
            <div style="color: #f57c00; font-size: 16px; font-weight: bold;">{sum(len(municipios) for municipios in estados_municipios.values())}</div>
            <div style="color: #666; font-size: 10px;">Municipios</div>
        </div>
    </div>

    <!-- Lista de estados y municipios -->
    <div style="max-height: calc(100vh - 200px); overflow-y: auto;">
"""

for estado, municipios_lista in sorted(estados_municipios.items()):
    poblacion = poblacion_por_estado.get(estado, 'N/A')
    estado_color = colors_estados_dict.get(estado, '#CCCCCC')

    sidebar_html += f"""
        <details style="margin-bottom: 8px;" class="estado-details">
            <summary style="background: {estado_color}; padding: 8px 10px; border-radius: 5px; cursor: pointer;
                           color: white; font-weight: 600; font-size: 12px; border: 1px solid rgba(255,255,255,0.2);">
                <span style="display: flex; align-items: center; gap: 5px;">
                    <span style="width: 8px; height: 8px; background: rgba(255,255,255,0.8); border-radius: 50%;"></span>
                    {estado} ({len(municipios_lista)})
                </span>
            </summary>
            <div style="margin-top: 5px; padding-left: 8px;">
                <div style="background: #f8f9fa; padding: 5px 8px; border-radius: 3px; margin-bottom: 5px; font-size: 11px;">
                    <strong>👥 Población:</strong> {poblacion}
                </div>
                <div style="max-height: 120px; overflow-y: auto;">
    """

    for municipio in municipios_lista:
        municipio_color = get_color_for_municipio(municipio)
        num_farmacias = len(farmacias_por_municipio.get(municipio, []))

        sidebar_html += f"""
            <div style="background: white; margin: 2px 0; padding: 4px 6px; border-radius: 3px; font-size: 10px;
                       border-left: 3px solid {municipio_color}; cursor: pointer;"
                 onclick="zoomToMunicipio('{municipio}')"
                 onmouseover="this.style.background='#f0f0f0'"
                 onmouseout="this.style.background='white'">
                <span style="display: flex; align-items: center; gap: 4px;">
                    <span style="width: 6px; height: 6px; background: {municipio_color}; border-radius: 50%;"></span>
                    <span style="flex: 1;">{municipio}</span>
                    {f'<span style=\"background: #28a745; color: white; padding: 1px 4px; border-radius: 8px; font-size: 9px;\">🏥 {num_farmacias}</span>' if num_farmacias > 0 else ''}
                </span>
            </div>
        """

    sidebar_html += """
                </div>
            </div>
        </details>
    """

sidebar_html += """
    </div>

    <!-- Información de farmacias por municipio -->
    <div style="margin-top: 15px; padding-top: 10px; border-top: 1px solid #eee;">
        <h5 style="margin: 0 0 8px 0; color: #333; font-size: 12px;">🏥 Farmacias por Municipio</h5>
        <div style="max-height: 150px; overflow-y: auto; font-size: 10px;">
"""

for municipio, farmacias in sorted(farmacias_por_municipio.items()):
    estado_del_municipio = next((estado for estado, municipios in estados_municipios.items() if municipio in municipios), "Desconocido")

    sidebar_html += f"""
        <div style="margin-bottom: 5px;">
            <div style="font-weight: bold; color: #2E7D32; padding: 3px 5px; background: #e8f5e8; border-radius: 3px;">
                {municipio} ({estado_del_municipio})
            </div>
            <div style="padding-left: 8px; margin-top: 2px;">
    """

    for farmacia in farmacias:
        sidebar_html += f"""
            <div style="padding: 2px 0; cursor: pointer; color: #666;"
                 onclick="zoomToFarmacia({farmacia['lat']}, {farmacia['lon']})"
                 onmouseover="this.style.color='#2E7D32'"
                 onmouseout="this.style.color='#666'">
                • {farmacia['nombre']}
            </div>
        """

    sidebar_html += """
            </div>
        </div>
    """

sidebar_html += """
        </div>
    </div>

    <style>
        @media (max-width: 768px) {
            #sidebar {
                width: 250px !important;
                right: 5px !important;
            }
        }

        @media (max-width: 480px) {
            #sidebar {
                display: none !important;
            }
        }

        #sidebar::-webkit-scrollbar {
            width: 4px;
        }

        #sidebar::-webkit-scrollbar-track {
            background: #f1f1f1;
        }

        #sidebar::-webkit-scrollbar-thumb {
            background: #c1c1c1;
            border-radius: 2px;
        }
    </style>
</div>
"""

# JavaScript para funcionalidades - separado para evitar conflictos de f-strings
javascript_data = {
    'municipios': municipios_data,
    'estados': {estado: {'poblacion': poblacion_por_estado.get(estado, 0), 'municipios': municipios} for estado, municipios in estados_municipios.items()},
    'farmacias': datos_farmacias
}

javascript_code = f"""
<script>
// Datos para búsqueda
const municipiosData = {json.dumps(municipios_data)};
const estadosData = {json.dumps(javascript_data['estados'])};
const farmaciasData = {json.dumps(datos_farmacias)};
let currentFilter = 'todos';

function setFilter(filter) {{
    currentFilter = filter;
    document.querySelectorAll('.filter-btn').forEach(btn => {{
        btn.classList.remove('active');
    }});
    event.target.classList.add('active');
    filtrarResultados();
}}

function filtrarResultados() {{
    const query = document.getElementById('search-input').value.toLowerCase();
    const resultsDiv = document.getElementById('search-results');

    if (!query) {{
        resultsDiv.innerHTML = '<div id="resultados-placeholder" style="color: #666; font-size: 12px; text-align: center;">Escribe para buscar...</div>';
        return;
    }}

    let resultados = [];

    if (currentFilter === 'todos' || currentFilter === 'municipios') {{
        Object.keys(municipiosData).forEach(municipio => {{
            if (municipio.toLowerCase().includes(query)) {{
                resultados.push({{
                    tipo: 'municipio',
                    nombre: municipio,
                    estado: municipiosData[municipio].estado,
                    data: municipiosData[municipio]
                }});
            }}
        }});
    }}

    if (currentFilter === 'todos' || currentFilter === 'estados') {{
        Object.keys(estadosData).forEach(estado => {{
            if (estado.toLowerCase().includes(query)) {{
                resultados.push({{
                    tipo: 'estado',
                    nombre: estado,
                    data: estadosData[estado]
                }});
            }}
        }});
    }}

    if (currentFilter === 'todos' || currentFilter === 'farmacias') {{
        farmaciasData.forEach(farmacia => {{
            if (farmacia.nombre.toLowerCase().includes(query) ||
                farmacia.municipio.toLowerCase().includes(query)) {{
                resultados.push({{
                    tipo: 'farmacia',
                    nombre: farmacia.nombre,
                    municipio: farmacia.municipio,
                    data: farmacia
                }});
            }}
        }});
    }}

    mostrarResultados(resultados);
}}

function mostrarResultados(resultados) {
    const resultsDiv = document.getElementById('search-results');

    if (resultados.length === 0) {
        resultsDiv.innerHTML = '<div style="color: #999; font-size: 12px; text-align: center; padding: 10px;">No se encontraron resultados</div>';
        return;
    }

    let html = '<div style="font-size: 12px;">Encontrados: ' + resultados.length + ' resultados</div>';

    resultados.forEach((resultado, index) => {
        let icono = '';
        let color = '';
        let extraInfo = '';
        let onclickFunction = '';

        if (resultado.tipo === 'municipio') {
            icono = '🏛️';
            color = 'background: #e3f2fd; border-left: 3px solid #2196f3;';
            extraInfo = '<br><small style="color: #666;">Estado: ' + resultado.estado + '</small>';
            onclickFunction = 'zoomToMunicipio("' + resultado.nombre + '")';
        } else if (resultado.tipo === 'estado') {
            icono = '🗺️';
            color = 'background: #fff3e0; border-left: 3px solid #ff9800;';
            extraInfo = '<br><small style="color: #666;">Población: ' + resultado.data.poblacion.toLocaleString() + ' hab.</small>';
            onclickFunction = 'zoomToEstado("' + resultado.nombre + '")';
        } else if (resultado.tipo === 'farmacia') {
            icono = '🏥';
            color = 'background: #e8f5e8; border-left: 3px solid #4caf50;';
            extraInfo = '<br><small style="color: #666;">Municipio: ' + resultado.municipio + '</small>';
            onclickFunction = 'zoomToFarmacia(' + resultado.data.lat + ', ' + resultado.data.lon + ')';
        }

        html += '<div style="margin: 3px 0; padding: 6px 8px; border-radius: 3px; cursor: pointer; ' + color + '" ' +
                'onmouseover="this.style.opacity=\'0.8\'" onmouseout="this.style.opacity=\'1\'" ' +
                'onclick="' + onclickFunction + '">' +
                '<strong>' + icono + ' ' + resultado.nombre + '</strong>' + extraInfo +
                '</div>';
    });

    resultsDiv.innerHTML = html;
}

function zoomToMunicipio(municipio) {{
    if (municipiosData[municipio]) {{
        const coords = municipiosData[municipio].centroide;
        window.map.setView([coords[1], coords[0]], 10);

        // Resaltar el municipio
        window.municipios_layer.eachLayer(layer => {{
            if (layer.feature && layer.feature.properties.municipio === municipio) {{
                layer.setStyle({{
                    fillColor: '#ff0000',
                    fillOpacity: 0.8,
                    color: '#ff0000',
                    weight: 3
                }});
                setTimeout(() => {{
                    layer.setStyle(layer.feature.properties.style || {{
                        fillColor: '#3388ff',
                        fillOpacity: 0.2,
                        color: '#3388ff',
                        weight: 3
                    }});
                }}, 2000);
            }}
        }});
    }}
}}

function zoomToEstado(estado) {{
    // Buscar el centroide del estado
    let centroide = null;
    window.municipios_layer.eachLayer(layer => {{
        if (layer.feature && layer.feature.properties.ent_fdral === estado) {{
            if (!centroide) {{
                centroide = layer.getBounds().getCenter();
            }}
        }}
    }});

    if (centroide) {{
        window.map.setView(centroide, 8);
    }}
}}

function zoomToFarmacia(lat, lon) {{
    window.map.setView([lat, lon], 12);
}}
</script>
"""

# Agregar elementos al mapa
m.get_root().html.add_child(folium.Element(search_html))
m.get_root().html.add_child(folium.Element(sidebar_html))

# Agregar JavaScript con referencias globales
javascript_with_globals = f"""
{javascript_code}

<script>
// Hacer el mapa y las capas accesibles globalmente para las funciones de zoom
window.map = {m.get_name()};
window.municipios_layer = municipios_layer;
</script>
"""

m.get_root().html.add_child(folium.Element(javascript_with_globals))

# Añade el control de capas al final
folium.LayerControl(collapsed=True).add_to(m)

# Guarda el mapa
m.save("mapa_venezuela_moderno.html")
print("¡Mapa 'mapa_venezuela_moderno.html' creado exitosamente!")
print("Características implementadas:")
print("✅ Panel de búsqueda unificado (municipios, estados, farmacias)")
print("✅ Búsqueda en tiempo real")
print("✅ Centrado automático al seleccionar resultados")
print("✅ Panel lateral compacto que no tapa el mapa")
print("✅ Información de farmacias por municipio")
print("✅ Diseño responsivo mejorado para móviles")
print("✅ Colores únicos para estados y municipios")
print("✅ Información de población por estado")