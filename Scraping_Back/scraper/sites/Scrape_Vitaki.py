import requests
from bs4 import BeautifulSoup
from ..categoria_helper import obtener_categoria_normalizada

def scrape_vitaki(categoria):
    url = f"https://vikati.net/categoria-producto/{categoria}/"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    productos = []
    
    # Obtener la categoría normalizada una sola vez
    categoria_obj = obtener_categoria_normalizada("vitaki", categoria)
    
    for item in soup.select("li.product"):
        titulo_tag = item.select_one("h2.woocommerce-loop-product__title")
        url_tag = item.select_one("a.woocommerce-LoopProduct-link")
        img_tag = item.select_one("img.tp-image")
        precio_original_tag = item.select_one("del .woocommerce-Price-amount bdi")
        precio_actual_tag = item.select_one("ins .woocommerce-Price-amount bdi") or item.select_one(".price .woocommerce-Price-amount bdi")
        titulo = titulo_tag.get_text(strip=True) if titulo_tag else None
        enlace = url_tag["href"] if url_tag else None
        imagen = img_tag["src"] if img_tag else None
        precio_original = precio_original_tag.get_text(strip=True) if precio_original_tag else None
        precio_actual = precio_actual_tag.get_text(strip=True) if precio_actual_tag else None
        
        productos.append({
            "nombre": titulo,
            "url": enlace or "",
            "imagen": imagen,
            "precio_original": precio_original or "",
            "precio_actual": precio_actual,
            "tienda": "Vitaki",
            "categoria": categoria_obj,  # Ahora es una instancia de Categoria
        })
    return productos