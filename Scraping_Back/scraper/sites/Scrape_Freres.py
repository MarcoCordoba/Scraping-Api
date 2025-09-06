import requests
from bs4 import BeautifulSoup
from decimal import Decimal
from ..categoria_helper import obtener_categoria_normalizada

BASE_URL = "https://freres.ar"

def scrape_freres(categoria):
    url = f"{BASE_URL}/collections/{categoria}"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()  # lanza error si falla

    soup = BeautifulSoup(response.text, "lxml")
    products = []

    # Obtener la categoría normalizada una sola vez
    categoria_obj = obtener_categoria_normalizada("freres", categoria)

    # Cada bloque de producto está en <product-block>
    for product in soup.select("product-block.product-block"):
        # Nombre del producto
        title_tag = product.select_one(".product-block__title")
        nombre = title_tag.get_text(strip=True) if title_tag else None

        # URL del producto
        link_tag = product.select_one("a.product-link")
        relative_url = link_tag["href"] if link_tag else None
        url_producto = BASE_URL + relative_url if relative_url else None

        # Precio
        price_tag = product.select_one(".price__current")
        if price_tag:
            precio_texto = price_tag.get_text(strip=True).replace("$", "").replace(".", "")
            precio_actual = Decimal(precio_texto)
        else:
            precio_actual = None

        price_tag_old = product.select_one(".price__was")
        if price_tag_old:
            precio_texto_old = price_tag_old.get_text(strip=True).replace("$", "").replace(".", "")
            precio_anterior = Decimal(precio_texto_old)
        else:
            precio_anterior = None

        # Imagen principal
        img_tag = product.select_one("img.theme-img")
        imagen_url = None
        if img_tag and img_tag.get("src"):
            imagen_url = "https:" + img_tag["src"] if img_tag["src"].startswith("//") else img_tag["src"]

        products.append({
            "nombre": nombre,
            "url": url_producto or "",
            "precio_actual": precio_actual,
            "precio_original": precio_anterior or "",
            "imagen": imagen_url,
            "tienda": "Freres",
            "categoria": categoria_obj  # Ahora es una instancia de Categoria
        })

    return products