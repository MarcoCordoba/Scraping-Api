from .models import Categoria

# Mapeo original invertido para facilitar la búsqueda
tienda_to_categoria_map = {
    "freres": {
        "remeras": "Remera",
        "pantalones": "Pantalon",
        "hoodies-y-buzos": "Buzos",
    },
    "cardon": {
        "remeras": "Remera",
        "pantalones-hombre": "Pantalon",
        "buzos-hombre-hombre": "Buzos",
    },
    "vitaki": {
        "remeras": "Remera",
        "pantalones-cargo": "Pantalon",
        "hoodies-buzos": "Buzos",
    }
}

def obtener_categoria_normalizada(tienda, categoria_url):
    """
    Obtiene la instancia de Categoria basada en el mapeo de tiendas
    
    Args:
        tienda (str): Nombre de la tienda
        categoria_url (str): Categoría específica de la tienda
    
    Returns:
        Categoria: Instancia del modelo Categoria
    """
    categoria_nombre = tienda_to_categoria_map.get(tienda, {}).get(categoria_url)
    
    if not categoria_nombre:
        # Si no encuentra mapeo, usar la categoria_url como fallback
        categoria_nombre = categoria_url.replace("-", " ").title()
    
    # Buscar o crear la categoría en la base de datos
    categoria_obj, created = Categoria.objects.get_or_create(
        nombre=categoria_nombre
    )
    
    if created:
        print(f"Nueva categoría creada: {categoria_nombre}")
    
    return categoria_obj

def crear_categorias_base():
    """
    Crea las categorías base en la base de datos si no existen
    """
    categorias_base = ["Remera", "Pantalon", "Buzos"]
    
    for categoria_nombre in categorias_base:
        categoria_obj, created = Categoria.objects.get_or_create(nombre=categoria_nombre)
        if created:
            print(f"Categoría base creada: {categoria_nombre}")