#Panel de administrador para el modelo de los productos

from django.contrib import admin
from .models import producto

class productoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria')  
    list_filter = ('categoria',)           

admin.site.register(producto, productoAdmin)