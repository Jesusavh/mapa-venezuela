import folium
import json
from folium.plugins import Search, MarkerCluster
import random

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

# 4. Llamar a la función para obtener la lista
estados_municipios = get_municipios_por_estado(geojson_data)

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
# NUEVO: Panel de Búsqueda Mejorado
# ==============================================================================
search = Search(
    layer=municipios_layer,
    geom_type='Polygon',
    placeholder='Buscar municipio...',
    collapsed=False,
    search_label='municipio',
    search_zoom=10,
    position='topleft'
).add_to(m)

# ==============================================================================
# NUEVO: Farmacias con más datos
# ==============================================================================
datos_farmacias = [
    {'nombre': 'Farmatodo El Tigre', 'lat': 8.887, 'lon': -64.25, 'direccion': 'Centro, El Tigre'},
    {'nombre': 'Farmacia La Principal', 'lat': 8.892, 'lon': -64.245, 'direccion': 'Av. Bolívar, El Tigre'},
    {'nombre': 'Farmatodo Caracas', 'lat': 10.4696, 'lon': -66.8037, 'direccion': 'Centro de Caracas'},
    {'nombre': 'Locatel Maracaibo', 'lat': 10.6666, 'lon': -71.6124, 'direccion': 'Centro, Maracaibo'},
    {'nombre': 'Farmatodo Valencia', 'lat': 10.1620, 'lon': -67.9071, 'direccion': 'Centro, Valencia'},
]

marker_cluster = MarkerCluster(
    name='Farmacias',
    overlay=True,
    control=True,
    icon_create_function=None
).add_to(farmacias_group)

for farmacia in datos_farmacias:
    popup_html = f"""
    <div style="width: 200px;">
        <h4 style="color: #2E7D32; margin-bottom: 10px;">{farmacia['nombre']}</h4>
        <p><strong>Dirección:</strong> {farmacia['direccion']}</p>
        <p><strong>Teléfono:</strong> (0212) 555-0123</p>
        <p><strong>Horario:</strong> 7:00 AM - 10:00 PM</p>
    </div>
    """

    folium.Marker(
        location=[farmacia['lat'], farmacia['lon']],
        popup=popup_html,
        tooltip=farmacia['nombre'],
        icon=folium.Icon(color='green', icon='plus', prefix='fa')
    ).add_to(marker_cluster)

# ==============================================================================
# NUEVO: Panel lateral mejorado con estilos modernos
# ==============================================================================
html_sidebar = """
<div id='sidebar' style='position: fixed; top: 10px; right: 10px; width: 320px; max-width: 90vw; height: calc(100vh - 20px);
                         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                         border-radius: 15px; box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                         z-index: 1000; overflow-y: auto; padding: 20px; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                         backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.1);'>

    <!-- Header del panel -->
    <div style="text-align: center; margin-bottom: 20px; padding-bottom: 15px; border-bottom: 2px solid rgba(255,255,255,0.2);">
        <h3 style="color: white; margin: 0; font-size: 1.4em; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">
            🗺️ Información de Venezuela
        </h3>
        <p style="color: rgba(255,255,255,0.8); margin: 5px 0 0 0; font-size: 0.9em;">
            Estados, Municipios y Población
        </p>
    </div>

    <!-- Estadísticas generales -->
    <div style="background: rgba(255,255,255,0.1); border-radius: 10px; padding: 15px; margin-bottom: 20px;">
        <h4 style="color: white; margin: 0 0 15px 0; font-size: 1.1em;">📊 Estadísticas</h4>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
            <div style="background: rgba(255,255,255,0.1); padding: 8px; border-radius: 5px; text-align: center;">
                <div style="color: #4CAF50; font-size: 1.2em; font-weight: bold;">{len(estados_municipios)}</div>
                <div style="color: rgba(255,255,255,0.8); font-size: 0.8em;">Estados</div>
            </div>
            <div style="background: rgba(255,255,255,0.1); padding: 8px; border-radius: 5px; text-align: center;">
                <div style="color: #2196F3; font-size: 1.2em; font-weight: bold;">{sum(len(municipios) for municipios in estados_municipios.values())}</div>
                <div style="color: rgba(255,255,255,0.8); font-size: 0.8em;">Municipios</div>
            </div>
        </div>
    </div>
"""

# Agregar información de estados y municipios con colores únicos
for estado, municipios_lista in sorted(estados_municipios.items()):
    poblacion = poblacion_por_estado.get(estado, 'N/A')
    estado_color = colors_estados_dict.get(estado, '#CCCCCC')

    html_sidebar += f"""
    <!-- Estado -->
    <details style="margin-bottom: 10px;" class="estado-details">
        <summary style="background: rgba(255,255,255,0.1); padding: 12px 15px; border-radius: 8px; cursor: pointer;
                       color: white; font-weight: 600; border: 1px solid rgba(255,255,255,0.2);
                       transition: all 0.3s ease;" class="estado-summary">
            <span style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 12px; height: 12px; background: {estado_color}; border-radius: 50%; display: inline-block;"></span>
                {estado}
                <span style="margin-left: auto; font-size: 0.8em; background: rgba(255,255,255,0.2); padding: 2px 6px; border-radius: 10px;">
                    {len(municipios_lista)} municipios
                </span>
            </span>
        </summary>
        <div style="margin-top: 8px; padding-left: 10px;">
            <div style="background: rgba(255,255,255,0.05); padding: 8px 12px; border-radius: 5px; margin-bottom: 8px; border-left: 3px solid {estado_color};">
                <strong style="color: rgba(255,255,255,0.9);">👥 Población:</strong>
                <span style="color: #81C784; font-weight: bold;">{poblacion} habitantes</span>
            </div>
            <ul style="list-style: none; padding: 0; margin: 0;">
    """

    for municipio in municipios_lista:
        municipio_color = get_color_for_municipio(municipio)
        html_sidebar += f"""
                <li style="background: rgba(255,255,255,0.05); margin: 4px 0; padding: 8px 12px; border-radius: 5px;
                          border-left: 3px solid {municipio_color}; transition: background-color 0.2s ease; cursor: pointer;"
                    onmouseover="this.style.background='rgba(255,255,255,0.1)'"
                    onmouseout="this.style.background='rgba(255,255,255,0.05)'"
                    onclick="highlightMunicipio('{municipio}')">
                    <span style="display: flex; align-items: center; gap: 8px;">
                        <span style="width: 10px; height: 10px; background: {municipio_color}; border-radius: 50%; flex-shrink: 0;"></span>
                        <span style="color: rgba(255,255,255,0.9); font-size: 0.9em;">{municipio}</span>
                    </span>
                </li>
        """

    html_sidebar += """
            </ul>
        </div>
    </details>
    """

# CSS adicional para móviles y funcionalidades
html_sidebar += """
    <style>
        @media (max-width: 768px) {
            #sidebar {
                width: 280px !important;
                right: 5px !important;
                top: 5px !important;
                height: calc(100vh - 10px) !important;
            }
        }

        @media (max-width: 480px) {
            #sidebar {
                width: calc(100vw - 10px) !important;
                left: 5px !important;
                right: 5px !important;
            }
        }

        /* Scrollbar personalizada */
        #sidebar::-webkit-scrollbar {
            width: 6px;
        }

        #sidebar::-webkit-scrollbar-track {
            background: rgba(255,255,255,0.1);
            border-radius: 3px;
        }

        #sidebar::-webkit-scrollbar-thumb {
            background: rgba(255,255,255,0.3);
            border-radius: 3px;
        }

        #sidebar::-webkit-scrollbar-thumb:hover {
            background: rgba(255,255,255,0.5);
        }

        /* Animaciones */
        .estado-details summary {
            transition: all 0.3s ease;
        }

        .estado-details summary:hover {
            background: rgba(255,255,255,0.15) !important;
        }

        /* Efectos de hover mejorados */
        li:hover {
            transform: translateX(5px);
        }
    </style>

    <!-- JavaScript para funcionalidades interactivas -->
    <script>
        function highlightMunicipio(municipioNombre) {
            // Esta función puede ser expandida para interactuar con el mapa
            console.log('Municipio seleccionado:', municipioNombre);

            // Aquí puedes agregar lógica para:
            // 1. Centrar el mapa en el municipio
            // 2. Resaltar el municipio en el mapa
            // 3. Mostrar información adicional

            // Ejemplo básico de feedback visual
            const notification = document.createElement('div');
            notification.textContent = `Seleccionado: ${municipioNombre}`;
            notification.style.cssText = `
                position: fixed;
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                background: #4CAF50;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                z-index: 10000;
                font-size: 14px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            `;
            document.body.appendChild(notification);

            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 2000);
        }

        // Función para buscar en la lista
        function buscarEnLista() {
            const input = document.getElementById('buscador-lista');
            const filter = input.value.toUpperCase();
            const detalles = document.querySelectorAll('.estado-details');

            detalles.forEach(detalle => {
                const texto = detalle.textContent.toUpperCase();
                const liElements = detalle.querySelectorAll('li');

                if (texto.indexOf(filter) > -1) {
                    detalle.style.display = '';
                    liElements.forEach(li => {
                        li.style.display = '';
                    });
                } else {
                    detalle.style.display = 'none';
                }
            });
        }
    </script>
</div>
"""

# Agregamos el HTML al mapa
m.get_root().html.add_child(folium.Element(html_sidebar))

# Añade el control de capas al final
folium.LayerControl(collapsed=False).add_to(m)

# Guarda el mapa
m.save("mapa_venezuela_moderno.html")
print("¡Mapa 'mapa_venezuela_moderno.html' creado exitosamente!")
print("El mapa incluye:")
print("- Panel lateral interactivo con información de estados y municipios")
print("- Colores únicos para cada estado y municipio")
print("- Información de población por estado")
print("- Búsqueda de municipios")
print("- Marcadores de farmacias agrupados")
print("- Diseño responsivo para móviles")