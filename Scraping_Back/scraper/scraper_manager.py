from .sites import Scrape_Cardon, Scrape_Freres, Scrape_Vitaki
from .map_Categoria import categoria_map
from .models import producto
from .categoria_helper import obtener_categoria_normalizada


# Función que guarda o actualiza los productos en la base de datos 
def guardar_productos(productos):
    for p in productos:
        producto.objects.update_or_create(
            url=p['url'],  # usamos la URL como identificador único
            defaults={
                'nombre': p['nombre'],
                'precio_actual': p['precio_actual'],
                'precio_original': p['precio_original'],
                'imagen': p['imagen'],
                'tienda': p['tienda'],
                'categoria': p['categoria'],  # Ahora ya es una instancia de Categoria
            }
        )


# Función que ejecuta los scrapers y guarda los productos en la base de datos   
def scrape_total(categoria, guardar_en_db=True):
    mapped = categoria_map.get(categoria)
    if not mapped: 
        raise ValueError("categoria incorrecta")
    
    productos = []

    # Scrape Freres
    freres = Scrape_Freres.scrape_freres(mapped["freres"])
    # Ya no necesitamos modificar la categoría aquí porque viene como instancia
    productos.extend(freres)

    # Scrape Cardon
    cardon = Scrape_Cardon.scrape_cardon(mapped["cardon"])
    # Ya no necesitamos modificar la categoría aquí porque viene como instancia
    productos.extend(cardon)

    # Scrape Vitaki
    vitaki = Scrape_Vitaki.scrape_vitaki(mapped["vitaki"])
    # Ya no necesitamos modificar la categoría aquí porque viene como instancia
    productos.extend(vitaki)

    # Guardar en DB
    if guardar_en_db:
        guardar_productos(productos)

    return productos