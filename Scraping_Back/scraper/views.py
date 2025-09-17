from rest_framework import generics, status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.utils.timezone import now
import datetime
from .scraper_manager import scrape_total
from .serializers import ProductoSerializer, CategoriaSerializer
from .models import producto, Categoria
from .categoria_helper import crear_categorias_base

# Variable global para cachear la última actualización
ULTIMA_ACTUALIZACION = None
TIEMPO_REFRESCO = 3600  # 1 hora en segundos


# --- PRODUCTOS ---
class ProductoListView(generics.ListAPIView):
    serializer_class = ProductoSerializer

    def get_queryset(self):
        global ULTIMA_ACTUALIZACION
        categoria = self.request.query_params.get('categoria')
        tienda = self.request.query_params.get('tienda')
        ordenar = self.request.query_params.get('ordenar')

        # --- Sincronización de productos SOLO si es necesario ---
        if not ULTIMA_ACTUALIZACION or (now() - ULTIMA_ACTUALIZACION).total_seconds() > TIEMPO_REFRESCO:
            try:
                crear_categorias_base()  # aseguro que existan categorías
                # scrapea TODAS las categorías y guarda en DB usando URL como identificador único
                scrape_total(None, guardar_en_db=True)
                # Actualizamos la hora de la última sincronización si no hubo excepción
                ULTIMA_ACTUALIZACION = now()
            except Exception as e:
                # No rompemos el listado si el scraping falla; registramos el error y seguimos con datos existentes
                # En un entorno real, usar logging
                print(f"Error durante sincronización automática: {e}")

        # --- Ahora filtramos y ordenamos normalmente ---
        queryset = producto.objects.all()

        if categoria:
            queryset = queryset.filter(categoria__nombre__iexact=categoria)

        if tienda:
            queryset = queryset.filter(tienda__iexact=tienda)

        if ordenar == "precio_asc":
            queryset = queryset.order_by("precio_actual")
        else:
            queryset = queryset.order_by("-precio_actual")

        return queryset


class ProductoDetailView(generics.RetrieveAPIView):
    queryset = producto.objects.all()
    serializer_class = ProductoSerializer


# --- SCRAPER ---
class RunScraperView(APIView):
    """
    Endpoint para ejecutar el scraper y guardar productos en la DB.
    """
    def post(self, request):
        categoria_nombre = request.data.get("categoria")
        if not categoria_nombre:
            return Response({"error": "Debes enviar la categoría"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            crear_categorias_base()
            productos = scrape_total(categoria_nombre)
            return Response({
                "detail": f"Scraping ejecutado con éxito. {len(productos)} productos guardados."
            }, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"Error inesperado: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# --- VIEWSETS (opcional) ---
class ProductoViewSet(viewsets.ModelViewSet):
    queryset = producto.objects.all().order_by('-id')
    serializer_class = ProductoSerializer


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all().order_by('nombre')
    serializer_class = CategoriaSerializer


# --- SCRAPEAR CATEGORÍA ---
@api_view(["POST"])
def scrapear_categoria(request):
    categoria_nombre = request.data.get("categoria")
    if not categoria_nombre:
        return Response({"error": "Falta la categoría"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        crear_categorias_base()
        productos = scrape_total(categoria_nombre, guardar_en_db=True)
        categoria_obj = Categoria.objects.get(nombre=categoria_nombre)
        queryset = producto.objects.filter(categoria=categoria_obj)
        serializer = ProductoSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    except Categoria.DoesNotExist:
        return Response({"error": f"Categoría '{categoria_nombre}' no encontrada"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CategoriaListView(APIView):
    """
    Endpoint para listar y crear categorías.
    GET → lista todas las categorías
    POST → crea una categoría nueva
    """
    def get(self, request):
        categorias = Categoria.objects.all()
        serializer = CategoriaSerializer(categorias, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategoriaSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
