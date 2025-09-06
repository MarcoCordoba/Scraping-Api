from django.db import models

class Categoria(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nombre


class producto(models.Model):  # se mantiene minúscula
    nombre = models.CharField(max_length=200)
    precio_actual = models.CharField(max_length=20, null=True, blank=True)
    precio_original = models.CharField(max_length=20, null=True, blank=True)
    imagen = models.URLField(null=True, blank=True)
    tienda = models.CharField(max_length=30)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="productos"
    )
    url = models.URLField(unique=True)

    def __str__(self):
        return self.nombre
