from copy import deepcopy
from io import BytesIO

import streamlit as st
import streamlit.components.v1 as components
from lxml import etree


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

TARGET_WIDTH = 1000
TARGET_HEIGHT = 660

REQUIRED_LAYERS = [
    "Capa_1",
    "Capa_2",
    "Capa_3",
    "Capa_4",
]

st.set_page_config(
    page_title="Adaptador de banners SVG",
    page_icon="🖼️",
    layout="wide",
)


# ============================================================
# FUNCIONES SVG
# ============================================================

def parse_svg(svg_content: bytes):
    """
    Lee el SVG permitiendo archivos grandes y elementos incrustados
    como imágenes PNG en Base64.
    """
    parser = etree.XMLParser(
        huge_tree=True,
        remove_blank_text=False,
        recover=False,
    )

    return etree.fromstring(svg_content, parser=parser)


def find_element_by_id(root, element_id):
    """
    Encuentra cualquier elemento SVG por su atributo id,
    independientemente del namespace.
    """
    results = root.xpath(
        './/*[@id=$element_id]',
        element_id=element_id,
    )

    return results[0] if results else None


def get_existing_layers(root):
    """
    Devuelve los ID correspondientes a las capas encontradas.
    """
    existing = []

    for layer_name in REQUIRED_LAYERS:
        if find_element_by_id(root, layer_name) is not None:
            existing.append(layer_name)

    return existing


def apply_matrix(element, scale_x, scale_y, translate_x, translate_y):
    """
    Aplica una matriz SVG al grupo completo.

    matrix(
        scale_x,
        skew_y,
        skew_x,
        scale_y,
        translate_x,
        translate_y
    )
    """
    element.set(
        "transform",
        (
            f"matrix("
            f"{scale_x:.6f} 0 "
            f"0 {scale_y:.6f} "
            f"{translate_x:.2f} {translate_y:.2f}"
            f")"
        ),
    )


def transform_svg(
    original_root,
    background_scale_x,
    background_scale_y,
    discount_scale,
    discount_x,
    discount_y,
    products_scale,
    products_x,
    products_y,
    header_scale,
    header_x,
    header_y,
):
    """
    Crea una copia del SVG original y aplica el nuevo layout.
    """
    root = deepcopy(original_root)

    # Nuevo tamaño del documento
    root.set("viewBox", f"0 0 {TARGET_WIDTH} {TARGET_HEIGHT}")
    root.set("width", str(TARGET_WIDTH))
    root.set("height", str(TARGET_HEIGHT))

    # Evita que algunos visores recorten elementos movidos.
    root.set("overflow", "visible")

    # --------------------------------------------------------
    # CAPA 1: fondo
    # --------------------------------------------------------
    background = find_element_by_id(root, "Capa_1")

    if background is not None:
        apply_matrix(
            background,
            scale_x=background_scale_x,
            scale_y=background_scale_y,
            translate_x=0,
            translate_y=0,
        )

    # --------------------------------------------------------
    # CAPA 2: descuento
    #
    # En el archivo original, el elemento principal está
    # aproximadamente en x=322 e y=162.
    #
    # La fórmula permite que los controles representen
    # directamente la posición superior izquierda deseada.
    # --------------------------------------------------------
    discount = find_element_by_id(root, "Capa_2")

    if discount is not None:
        original_discount_x = 322.58
        original_discount_y = 162.13

        discount_translate_x = (
            discount_x - discount_scale * original_discount_x
        )

        discount_translate_y = (
            discount_y - discount_scale * original_discount_y
        )

        apply_matrix(
            discount,
            scale_x=discount_scale,
            scale_y=discount_scale,
            translate_x=discount_translate_x,
            translate_y=discount_translate_y,
        )

    # --------------------------------------------------------
    # CAPA 3: productos
    #
    # En el archivo entregado, esta capa contiene una imagen
    # incrustada posicionada aproximadamente en:
    # x=787.65, y=63.58.
    # --------------------------------------------------------
    products = find_element_by_id(root, "Capa_3")

    if products is not None:
        original_products_x = 787.65
        original_products_y = 63.58

        products_translate_x = (
            products_x - products_scale * original_products_x
        )

        products_translate_y = (
            products_y - products_scale * original_products_y
        )

        apply_matrix(
            products,
            scale_x=products_scale,
            scale_y=products_scale,
            translate_x=products_translate_x,
            translate_y=products_translate_y,
        )

    # --------------------------------------------------------
    # CAPA 4: Dermocosmética + logo
    #
    # Según el banner original, esta capa está en el sector
    # superior derecho. Los valores aproximados de origen se
    # utilizan para llevarla al nuevo layout.
    # --------------------------------------------------------
    header = find_element_by_id(root, "Capa_4")

    if header is not None:
        original_header_x = 1510
        original_header_y = 35

        header_translate_x = (
            header_x - header_scale * original_header_x
        )

        header_translate_y = (
            header_y - header_scale * original_header_y
        )

        apply_matrix(
            header,
            scale_x=header_scale,
            scale_y=header_scale,
            translate_x=header_translate_x,
            translate_y=header_translate_y,
        )

    return etree.tostring(
        root,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
        standalone=False,
    )


def render_svg_preview(svg_bytes):
    """
    Muestra el SVG en un contenedor HTML.
    """
    svg_text = svg_bytes.decode("utf-8")

    html = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <style>
            html, body {{
                margin: 0;
                padding: 0;
                background-color: #e9e9e9;
                font-family: Arial, sans-serif;
            }}

            .preview-container {{
                width: 100%;
                padding: 20px;
                box-sizing: border-box;
                display: flex;
                justify-content: center;
                align-items: center;
            }}

            .artboard {{
                width: 100%;
                max-width: 1000px;
                background-color: white;
                border: 1px solid #cccccc;
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.18);
            }}

            .artboard svg {{
                width: 100%;
                height: auto;
                display: block;
            }}
        </style>
    </head>

    <body>
        <div class="preview-container">
            <div class="artboard">
                {svg_text}
            </div>
        </div>
    </body>
    </html>
    """

    components.html(
        html,
        height=760,
        scrolling=True,
    )


# ============================================================
# INTERFAZ
# ============================================================

st.title("Adaptador de banner Web a App")

st.write(
    """
    Sube el archivo SVG de **2000 × 460 px**. La aplicación generará
    una versión de **1000 × 660 px**, manteniendo las cuatro capas
    identificadas como `Capa_1`, `Capa_2`, `Capa_3` y `Capa_4`.
    """
)

uploaded_file = st.file_uploader(
    "Sube el SVG exportado desde Illustrator",
    type=["svg", "txt"],
    help=(
        "También se admite TXT si el contenido del archivo comienza "
        "con la etiqueta XML y contiene un elemento <svg>."
    ),
)

if uploaded_file is None:
    st.info("Sube el archivo para visualizar y ajustar el nuevo layout.")
    st.stop()


# ============================================================
# LECTURA Y VALIDACIÓN
# ============================================================

try:
    file_content = uploaded_file.getvalue()
    original_root = parse_svg(file_content)

except etree.XMLSyntaxError as error:
    st.error("El archivo no contiene un SVG válido.")
    st.code(str(error))
    st.stop()

root_tag = etree.QName(original_root).localname

if root_tag.lower() != "svg":
    st.error("El elemento raíz del archivo no es `<svg>`.")
    st.stop()


existing_layers = get_existing_layers(original_root)

missing_layers = [
    layer
    for layer in REQUIRED_LAYERS
    if layer not in existing_layers
]

if missing_layers:
    st.error(
        "No se encontraron todas las capas requeridas: "
        + ", ".join(missing_layers)
    )
    st.stop()

st.success(
    "Archivo válido. Se encontraron las capas: "
    + ", ".join(existing_layers)
)


# ============================================================
# CONTROLES DEL LAYOUT
# ============================================================

with st.sidebar:
    st.header("Configuración del layout")

    st.caption("Destino: 1000 × 660 px")

    st.divider()

    st.subheader("Capa 1: fondo")

    background_scale_x = st.slider(
        "Escala horizontal del fondo",
        min_value=0.10,
        max_value=2.00,
        value=0.50,
        step=0.01,
    )

    background_scale_y = st.slider(
        "Escala vertical del fondo",
        min_value=0.10,
        max_value=2.50,
        value=1.435,
        step=0.005,
    )

    st.divider()

    st.subheader("Capa 2: descuento")

    discount_scale = st.slider(
        "Escala del descuento",
        min_value=0.20,
        max_value=1.50,
        value=0.90,
        step=0.01,
    )

    discount_x = st.slider(
        "Posición horizontal del descuento",
        min_value=-300,
        max_value=1000,
        value=50,
        step=5,
    )

    discount_y = st.slider(
        "Posición vertical del descuento",
        min_value=-300,
        max_value=660,
        value=220,
        step=5,
    )

    st.divider()

    st.subheader("Capa 3: productos")

    products_scale = st.slider(
        "Escala de los productos",
        min_value=0.10,
        max_value=1.20,
        value=0.70,
        step=0.01,
    )

    products_x = st.slider(
        "Posición horizontal de los productos",
        min_value=-500,
        max_value=1000,
        value=440,
        step=5,
    )

    products_y = st.slider(
        "Posición vertical de los productos",
        min_value=-300,
        max_value=660,
        value=280,
        step=5,
    )

    st.divider()

    st.subheader("Capa 4: Dermocosmética + logo")

    header_scale = st.slider(
        "Escala del encabezado",
        min_value=0.10,
        max_value=1.50,
        value=0.75,
        step=0.01,
    )

    header_x = st.slider(
        "Posición horizontal del encabezado",
        min_value=-500,
        max_value=1000,
        value=530,
        step=5,
    )

    header_y = st.slider(
        "Posición vertical del encabezado",
        min_value=-300,
        max_value=660,
        value=70,
        step=5,
    )


# ============================================================
# GENERACIÓN
# ============================================================

output_svg = transform_svg(
    original_root=original_root,
    background_scale_x=background_scale_x,
    background_scale_y=background_scale_y,
    discount_scale=discount_scale,
    discount_x=discount_x,
    discount_y=discount_y,
    products_scale=products_scale,
    products_x=products_x,
    products_y=products_y,
    header_scale=header_scale,
    header_x=header_x,
    header_y=header_y,
)

preview_tab, details_tab = st.tabs(
    ["Vista previa", "Información técnica"]
)

with preview_tab:
    render_svg_preview(output_svg)

with details_tab:
    st.subheader("Resultado")

    st.write(f"Dimensiones: **{TARGET_WIDTH} × {TARGET_HEIGHT} px**")
    st.write("Capas conservadas:")

    for layer in REQUIRED_LAYERS:
        st.write(f"- `{layer}`")

    st.warning(
        "La Capa_3 contiene una imagen PNG incrustada. "
        "La capa se puede mover y redimensionar, pero los productos "
        "individuales no quedan separados como objetos vectoriales."
    )


# ============================================================
# DESCARGA
# ============================================================

original_name = uploaded_file.name.rsplit(".", 1)[0]
output_name = f"{original_name}_app_1000x660.svg"

st.download_button(
    label="Descargar SVG editable",
    data=BytesIO(output_svg),
    file_name=output_name,
    mime="image/svg+xml",
    type="primary",
    use_container_width=True,
)
