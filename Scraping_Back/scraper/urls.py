from django.urls import path
from .views import (ProductoListView, ProductoDetailView,RunScraperView, scrapear_categoria, CategoriaListView)

#Siempre se ejecutan con el /api/
urlpatterns = [
    #Metodos GET
    path('producto/', ProductoListView.as_view(), name='producto-list'), #Trae todos los productos de la base de datos
    path('producto/<int:pk>/', ProductoDetailView.as_view(), name='producto-detail'),#Trae el producto con el id ingresado en la url
    path('categorias/', CategoriaListView.as_view(), name='categoria-list'),# musetra las categorias en la base de datos  
 
    
    #Metodos POST
    path('scraper/run/', RunScraperView.as_view(), name='run-scraper'),#Ejecuta el scraper por la categoria ingresada como json, y envia mensaje de exito 
    path("scrapear/", scrapear_categoria, name="scrapear_categoria"),#Ejecuta el scraper por la categoria ingresada en el json y muestra el json de los productos
    
]
