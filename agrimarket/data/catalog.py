
"""
Catálogo maestro de referencia de AgriMarket.

Estos productos son informativos: no representan publicaciones
de productores, no tienen precio ni inventario y no permiten
generar solicitudes de compra.
"""

REFERENCE_PRODUCTS = [
    # FRUTAS
    {
        "id": "ref-mango",
        "name": "Mango",
        "category": "frutas",
        "description": "Fruta tropical de pulpa dulce y jugosa, cultivada en diferentes regiones de Colombia.",
        "unit": "kilo",
        "emoji": "🥭",
        "image_query": "mango fresco maduro",
    },
    {
        "id": "ref-banano",
        "name": "Banano",
        "category": "frutas",
        "description": "Fruta de consumo cotidiano, fuente de energía y potasio.",
        "unit": "kilo",
        "emoji": "🍌",
        "image_query": "bananos frescos en racimo",
    },
    {
        "id": "ref-papaya",
        "name": "Papaya",
        "category": "frutas",
        "description": "Fruta tropical de pulpa suave, utilizada en jugos, ensaladas y consumo fresco.",
        "unit": "unidad",
        "emoji": "🍈",
        "image_query": "papaya fresca abierta",
    },
    {
        "id": "ref-naranja",
        "name": "Naranja",
        "category": "frutas",
        "description": "Cítrico reconocido por su contenido de vitamina C y su uso en jugos.",
        "unit": "kilo",
        "emoji": "🍊",
        "image_query": "naranjas frescas",
    },
    {
        "id": "ref-aguacate",
        "name": "Aguacate",
        "category": "frutas",
        "description": "Fruto de pulpa cremosa utilizado en preparaciones dulces y saladas.",
        "unit": "unidad",
        "emoji": "🥑",
        "image_query": "aguacate hass cortado",
    },
    {
        "id": "ref-pina",
        "name": "Piña",
        "category": "frutas",
        "description": "Fruta tropical aromática, de sabor dulce y ligeramente ácido.",
        "unit": "unidad",
        "emoji": "🍍",
        "image_query": "piña fresca entera",
    },
    {
        "id": "ref-fresa",
        "name": "Fresa",
        "category": "frutas",
        "description": "Fruta pequeña y aromática, utilizada en postres, bebidas y consumo fresco.",
        "unit": "libra",
        "emoji": "🍓",
        "image_query": "fresas frescas en canastilla",
    },
    {
        "id": "ref-limon",
        "name": "Limón",
        "category": "frutas",
        "description": "Cítrico empleado como ingrediente en bebidas, salsas y preparaciones culinarias.",
        "unit": "kilo",
        "emoji": "🍋",
        "image_query": "limones frescos verdes",
    },

    # HORTALIZAS
    {
        "id": "ref-tomate",
        "name": "Tomate",
        "category": "hortalizas",
        "description": "Hortaliza de uso frecuente en ensaladas, guisos y salsas.",
        "unit": "kilo",
        "emoji": "🍅",
        "image_query": "tomates rojos frescos",
    },
    {
        "id": "ref-cebolla",
        "name": "Cebolla cabezona",
        "category": "hortalizas",
        "description": "Ingrediente esencial en preparaciones tradicionales y culinarias.",
        "unit": "kilo",
        "emoji": "🧅",
        "image_query": "cebollas cabezonas frescas",
    },
    {
        "id": "ref-zanahoria",
        "name": "Zanahoria",
        "category": "hortalizas",
        "description": "Hortaliza de raíz rica en betacarotenos, utilizada en ensaladas y sopas.",
        "unit": "kilo",
        "emoji": "🥕",
        "image_query": "zanahorias frescas con hojas",
    },
    {
        "id": "ref-lechuga",
        "name": "Lechuga",
        "category": "hortalizas",
        "description": "Hortaliza de hojas frescas utilizada principalmente en ensaladas.",
        "unit": "unidad",
        "emoji": "🥬",
        "image_query": "lechuga fresca verde",
    },
    {
        "id": "ref-brocoli",
        "name": "Brócoli",
        "category": "hortalizas",
        "description": "Hortaliza verde rica en fibra y utilizada en diferentes preparaciones.",
        "unit": "unidad",
        "emoji": "🥦",
        "image_query": "brocoli fresco",
    },
    {
        "id": "ref-pepino",
        "name": "Pepino cohombro",
        "category": "hortalizas",
        "description": "Hortaliza de alto contenido de agua, ideal para ensaladas.",
        "unit": "kilo",
        "emoji": "🥒",
        "image_query": "pepinos cohombros frescos",
    },
    {
        "id": "ref-pimenton",
        "name": "Pimentón",
        "category": "hortalizas",
        "description": "Hortaliza de diferentes colores, utilizada en ensaladas y guisos.",
        "unit": "kilo",
        "emoji": "🫑",
        "image_query": "pimentones rojos amarillos verdes",
    },

    # TUBÉRCULOS
    {
        "id": "ref-papa",
        "name": "Papa",
        "category": "tuberculos",
        "description": "Tubérculo fundamental en la alimentación colombiana, con múltiples variedades.",
        "unit": "kilo",
        "emoji": "🥔",
        "image_query": "papas frescas colombianas",
    },
    {
        "id": "ref-yuca",
        "name": "Yuca",
        "category": "tuberculos",
        "description": "Raíz rica en carbohidratos, utilizada cocida y en preparaciones tradicionales.",
        "unit": "kilo",
        "emoji": "🌱",
        "image_query": "yuca fresca raiz",
    },
    {
        "id": "ref-papa-criolla",
        "name": "Papa criolla",
        "category": "tuberculos",
        "description": "Variedad de papa de tamaño pequeño y pulpa amarilla, muy popular en Colombia.",
        "unit": "kilo",
        "emoji": "🥔",
        "image_query": "papa criolla colombiana",
    },
    {
        "id": "ref-arracacha",
        "name": "Arracacha",
        "category": "tuberculos",
        "description": "Raíz andina de textura suave, utilizada en sopas y preparaciones tradicionales.",
        "unit": "kilo",
        "emoji": "🌿",
        "image_query": "arracacha raiz fresca",
    },
    {
        "id": "ref-name",
        "name": "Ñame",
        "category": "tuberculos",
        "description": "Tubérculo cultivado en regiones tropicales y utilizado en sopas y platos tradicionales.",
        "unit": "kilo",
        "emoji": "🍠",
        "image_query": "name tuberculo fresco",
    },

    # GRANOS
    {
        "id": "ref-arroz",
        "name": "Arroz",
        "category": "granos",
        "description": "Cereal básico de la alimentación colombiana, comercializado en diferentes presentaciones.",
        "unit": "kilo",
        "emoji": "🌾",
        "image_query": "arroz blanco grano cosecha",
    },
    {
        "id": "ref-maiz",
        "name": "Maíz",
        "category": "granos",
        "description": "Cereal utilizado para preparar arepas, harinas, bebidas y otros alimentos.",
        "unit": "kilo",
        "emoji": "🌽",
        "image_query": "mazorcas de maiz fresco",
    },
    {
        "id": "ref-frijol",
        "name": "Fríjol",
        "category": "granos",
        "description": "Leguminosa rica en proteína vegetal, ampliamente consumida en Colombia.",
        "unit": "kilo",
        "emoji": "🫘",
        "image_query": "frijoles secos granos",
    },
    {
        "id": "ref-lenteja",
        "name": "Lenteja",
        "category": "granos",
        "description": "Leguminosa utilizada en sopas y preparaciones por su aporte nutricional.",
        "unit": "kilo",
        "emoji": "🫘",
        "image_query": "lentejas secas",
    },
    {
        "id": "ref-arveja",
        "name": "Arveja",
        "category": "granos",
        "description": "Leguminosa comercializada fresca o seca y utilizada en múltiples recetas.",
        "unit": "kilo",
        "emoji": "🫛",
        "image_query": "arvejas frescas en vaina",
    },

    # CAFÉ Y CACAO
    {
        "id": "ref-cafe",
        "name": "Café",
        "category": "cafe-cacao",
        "description": "Producto agrícola emblemático de Colombia, comercializado en grano verde o tostado.",
        "unit": "kilo",
        "emoji": "☕",
        "image_query": "granos de cafe colombiano",
    },
    {
        "id": "ref-cacao",
        "name": "Cacao",
        "category": "cafe-cacao",
        "description": "Fruto tropical del que se obtienen granos utilizados en la producción de chocolate.",
        "unit": "kilo",
        "emoji": "🍫",
        "image_query": "mazorca de cacao abierta granos",
    },
    {
        "id": "ref-panela",
        "name": "Panela",
        "category": "cafe-cacao",
        "description": "Producto tradicional obtenido de la transformación del jugo de caña de azúcar.",
        "unit": "kilo",
        "emoji": "🟫",
        "image_query": "panela colombiana bloques",
    },

    # LÁCTEOS Y HUEVOS
    {
        "id": "ref-huevos",
        "name": "Huevos campesinos",
        "category": "lacteos-huevos",
        "description": "Producto de origen avícola, comercializado habitualmente por unidades o docenas.",
        "unit": "docena",
        "emoji": "🥚",
        "image_query": "huevos campesinos en carton",
    },
    {
        "id": "ref-leche",
        "name": "Leche",
        "category": "lacteos-huevos",
        "description": "Producto de origen pecuario que requiere condiciones adecuadas de conservación.",
        "unit": "litro",
        "emoji": "🥛",
        "image_query": "leche fresca en botella de vidrio",
    },

]
def get_reference_products():
    """Devuelve los productos con sus rutas de imágenes locales."""
    products = []

    for product in REFERENCE_PRODUCTS:
        item = product.copy()
        image_name = item["id"].replace("ref-", "", 1)
        item["image_path"] = f"/static/catalog/{image_name}.webp"
        products.append(item)

    return products
