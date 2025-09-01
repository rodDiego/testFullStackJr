"""
API REST para buscar estaciones de combustible
Desafío extra de la prueba técnica usando FastAPI
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, Union
import uvicorn
from datetime import datetime

# Importar buscador principal
from main import StationFinder


# Modelos Pydantic para validación automática
class StationResponse(BaseModel):
    """Modelo de respuesta para estaciones"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class HealthResponse(BaseModel):
    """Modelo de respuesta para health check"""
    status: str
    message: str
    timestamp: str
    version: str

class ApiInfoResponse(BaseModel):
    """Modelo de respuesta para información de la API"""
    name: str
    description: str
    version: str
    endpoints: Dict[str, str]


# Configurar la aplicación FastAPI
app = FastAPI(
    title=" API de Estaciones de Combustible",
    description="""
    API REST para buscar estaciones de combustible en Chile usando criterios geográficos.
    
    **Funcionalidades:**
    -  Buscar estación más cercana por producto
    -  Buscar más cercana con menor precio
    -  Buscar más cercana con tienda
    -  Buscar más cercana con tienda y menor precio
    
    **Desarrollado para la prueba técnica**
    """,
    version="1.0.0"
)

# Instancia global del buscador
finder = None

def get_finder():

    """ Obtiene la instancia del buscador """

    global finder
    if finder is None:
        finder = StationFinder()
    return finder


@app.get("/", response_model=ApiInfoResponse, tags=["Información"])
async def root():

    """ Endpoint raíz con información general de la API """

    return ApiInfoResponse(
        name="API de Estaciones de Combustible",
        description="API REST para buscar estaciones de combustible en Chile",
        version="1.0.0",
        endpoints={
            "/": "Información de la API",
            "/health": "Estado de salud de la API",
            "/docs": "Documentación interactiva (Swagger UI)",
            "/redoc": "Documentación alternativa (ReDoc)",
            "/api/stations/search": "Buscar estaciones (endpoint principal)"
        }
    )


@app.get("/health", response_model=HealthResponse, tags=["Salud"])
async def health_check():

    """ Health check endpoint para verificar el estado de la API """
    
    try:
        # Verificar que el buscador se puede inicializar
        test_finder = get_finder()
        
        return HealthResponse(
            status="healthy",
            message="API funcionando correctamente",
            timestamp=datetime.now().isoformat(),
            version="1.0.0"
        )
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"API no saludable: {str(e)}"
        )


@app.get("/api/stations/search", response_model=StationResponse, tags=["Búsqueda"])
async def search_stations(
    lat: float = Query(
        ..., 
        description="Latitud de la ubicación", 
        ge=-90, 
        le=90,
        example=-33.4489
    ),
    lng: float = Query(
        ..., 
        description="Longitud de la ubicación", 
        ge=-180, 
        le=180,
        example=-70.6693
    ),
    product: str = Query(
        ..., 
        description="Tipo de combustible", 
        regex="^(93|95|97|diesel|kerosene)$",
        example="95"
    ),
    nearest: bool = Query(
        False, 
        description="Buscar solo la más cercana (Caso 1)"
    ),
    store: bool = Query(
        False, 
        description="Incluir solo estaciones con tienda (Casos 3 y 4)"
    ),
    cheapest: bool = Query(
        False, 
        description="Incluir solo las de menor precio (Casos 2 y 4)"
    )
):
    """
    **Buscar estaciones de combustible según criterios especificados**
    
    ## Parámetros:
    - **lat**: Latitud de ubicación (-90 a 90)
    - **lng**: Longitud de ubicación (-180 a 180)  
    - **product**: Tipo de combustible (93, 95, 97, diesel, kerosene)
    - **nearest**: Solo buscar la más cercana
    - **store**: Incluir solo estaciones con tienda
    - **cheapest**: Incluir solo las de menor precio
    
    ## Casos de búsqueda:
    - **Caso 1** (solo product): Estación más cercana
    - **Caso 2** (product + cheapest): Más cercana con menor precio
    - **Caso 3** (product + store): Más cercana con tienda  
    - **Caso 4** (product + store + cheapest): Más cercana con tienda y menor precio
    
    ## Ejemplos de uso:
    - `GET /api/stations/search?lat=-33.4489&lng=-70.6693&product=95` (Caso 1)
    - `GET /api/stations/search?lat=-33.4489&lng=-70.6693&product=diesel&cheapest=true` (Caso 2)
    - `GET /api/stations/search?lat=-33.4489&lng=-70.6693&product=93&store=true` (Caso 3)
    - `GET /api/stations/search?lat=-33.4489&lng=-70.6693&product=97&store=true&cheapest=true` (Caso 4)
    """
    
    try:
        # Obtener instancia del buscador
        station_finder = get_finder()
        
        # Determinar qué caso ejecutar basado en parámetros
        if store and cheapest:
            # Caso 4: Más cercana con tienda y menor precio
            result = station_finder.find_nearest_store_cheapest_station(lat, lng, product)
        elif cheapest:
            # Caso 2: Más cercana con menor precio
            result = station_finder.find_nearest_cheapest_station(lat, lng, product)
        elif store:
            # Caso 3: Más cercana con tienda
            result = station_finder.find_nearest_station_with_store(lat, lng, product)
        else:
            # Caso 1: Más cercana (por defecto)
            result = station_finder.find_nearest_station(lat, lng, product)
        
        # Si el resultado no es exitoso, devolver error HTTP apropiado
        if not result.get('success'):
            raise HTTPException(
                status_code=404, 
                detail=result.get('error', 'No se encontraron estaciones')
            )
        
        # Devolver resultado exitoso
        return StationResponse(**result)
        
    except HTTPException:
        # Re-lanzar errores HTTP (404, etc.)
        raise
    except Exception as e:
        # Capturar errores inesperados y devolver 500
        raise HTTPException(
            status_code=500, 
            detail=f"Error interno del servidor: {str(e)}"
        )


# Endpoints adicionales para casos específicos (más RESTful)

@app.get("/api/stations/nearest", response_model=StationResponse, tags=["Casos Específicos"])
async def get_nearest_station(
    lat: float = Query(..., description="Latitud", ge=-90, le=90, example=-33.4489),
    lng: float = Query(..., description="Longitud", ge=-180, le=180, example=-70.6693),
    product: str = Query(..., description="Tipo de combustible", regex="^(93|95|97|diesel|kerosene)$", example="95")
):
    """**Caso 1: Obtener la estación más cercana por producto**"""
    return await search_stations(lat=lat, lng=lng, product=product, nearest=True, store=False, cheapest=False)


@app.get("/api/stations/cheapest", response_model=StationResponse, tags=["Casos Específicos"])
async def get_cheapest_nearest_station(
    lat: float = Query(..., description="Latitud", ge=-90, le=90, example=-33.4489),
    lng: float = Query(..., description="Longitud", ge=-180, le=180, example=-70.6693),
    product: str = Query(..., description="Tipo de combustible", regex="^(93|95|97|diesel|kerosene)$", example="95")
):
    """**Caso 2: Obtener la estación más cercana con menor precio**"""
    return await search_stations(lat=lat, lng=lng, product=product, nearest=False, store=False, cheapest=True)


@app.get("/api/stations/with-store", response_model=StationResponse, tags=["Casos Específicos"])
async def get_nearest_station_with_store(
    lat: float = Query(..., description="Latitud", ge=-90, le=90, example=-33.4489),
    lng: float = Query(..., description="Longitud", ge=-180, le=180, example=-70.6693),
    product: str = Query(..., description="Tipo de combustible", regex="^(93|95|97|diesel|kerosene)$", example="95")
):
    """**Caso 3: Obtener la estación más cercana con tienda**"""
    return await search_stations(lat=lat, lng=lng, product=product, nearest=False, store=True, cheapest=False)


@app.get("/api/stations/store-cheapest", response_model=StationResponse, tags=["Casos Específicos"])
async def get_nearest_store_cheapest_station(
    lat: float = Query(..., description="Latitud", ge=-90, le=90, example=-33.4489),
    lng: float = Query(..., description="Longitud", ge=-180, le=180, example=-70.6693),
    product: str = Query(..., description="Tipo de combustible", regex="^(93|95|97|diesel|kerosene)$", example="95")
):
    """**Caso 4: Obtener la estación más cercana con tienda y menor precio**"""
    return await search_stations(lat=lat, lng=lng, product=product, nearest=False, store=True, cheapest=True)


# Manejador de errores personalizado
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Manejador personalizado para errores 404"""
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "error": "Endpoint no encontrado",
            "message": "Verifica la URL. Usa /docs para ver endpoints disponibles.",
            "available_endpoints": ["/", "/health", "/docs", "/api/stations/search"]
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Manejador personalizado para errores 500"""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Error interno del servidor",
            "message": "Ocurrió un error inesperado. Intenta nuevamente más tarde."
        }
    )


# Configuración para CORS
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica dominios específicos
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


def main():
    """Función principal para ejecutar la API"""
    print(" Iniciando API de Estaciones de Combustible...")
    print(" Documentación disponible en:")
    print("   • Swagger UI: http://localhost:8000/docs")
    print("   • ReDoc: http://localhost:8000/redoc")
    print(" API disponible en: http://localhost:8000")
    print("  Health check: http://localhost:8000/health")
    print("\n Endpoints principales:")
    print("   • GET /api/stations/search - Búsqueda general")
    print("   • GET /api/stations/nearest - Caso 1")
    print("   • GET /api/stations/cheapest - Caso 2")  
    print("   • GET /api/stations/with-store - Caso 3")
    print("   • GET /api/stations/store-cheapest - Caso 4")
    print("\n  Para detener: Ctrl+C")
    print("="*60)
    
    # Ejecutar servidor con uvicorn
    uvicorn.run(
        "api:app",  
        host="0.0.0.0",
        port=8000,
        reload=True
    )


if __name__ == "__main__":
    main()