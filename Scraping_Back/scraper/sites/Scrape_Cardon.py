import requests
from bs4 import BeautifulSoup
from ..categoria_helper import obtener_categoria_normalizada

def scrape_cardon(categoria):
    URL = f"https://cardon.com.ar/categoria/hombre/{categoria}/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
    }
    response = requests.get(URL, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    productos = []
    items = soup.select("div.product-summary")
    
    # Obtener la categoría normalizada una sola vez
    categoria_obj = obtener_categoria_normalizada("cardon", categoria)
    
    for item in items:
        nombre_tag = item.select_one("h2.woocommerce-loop-product__title a")
        nombre = nombre_tag.text.strip()
        link = nombre_tag["href"]
        img_tag = item.find_previous("div", class_="product-thumbnail").find("img")
        imagen = img_tag["src"] if img_tag else None
        precio_actual_tag = item.select_one("span.price ins span.woocommerce-Price-amount")
        precio_actual = precio_actual_tag.text.strip() if precio_actual_tag else None
        precio_anterior_tag = item.select_one("span.price del span.woocommerce-Price-amount")
        precio_anterior = precio_anterior_tag.text.strip() if precio_anterior_tag else None
        
        productos.append({
            "nombre": nombre,
            "url": link or "",
            "imagen": imagen,
            "precio_actual": precio_actual,
            "precio_original": precio_anterior or "",
            "tienda": "Cardon",
            "categoria": categoria_obj,  # Ahora es una instancia de Categoria
        })
    return productos