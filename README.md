# Buscador de Estaciones de Combustible

Script en Python y API REST para buscar estaciones de combustible en Chile basándose en ubicación geográfica y diferentes filtros de búsqueda, utilizando la API de Bencina en Línea (https://www.bencinaenlinea.cl).

## Características Implementadas

-  **4 casos de búsqueda completos:**
  1. **Estación más cercana** por producto
  2. **Estación más cercana con menor precio** por producto  
  3. **Estación más cercana con tienda** por producto
  4. **Estación más cercana con tienda y menor precio** por producto

-  **Script de línea de comandos** (`main.py`) con interfaz intuitiva
-  **API REST opcional** (`api.py`) con FastAPI y documentación automática
-  **Validaciones completas** de parámetros de entrada
-  **Manejo robusto de errores** y casos límite
-  **Respuestas JSON estructuradas** según especificación
-  **Cálculo preciso de distancias** usando fórmula de Haversine
-  **Arquitectura modular** con separación de responsabilidades

##  Instalación Rápida

### Prerrequisitos

- Python 3.12+ o superior
- pip (gestor de paquetes)

### Pasos

# 1. Clonar repositorio

git clone https://github.com/rodDiego/testFullStackJr
cd testFullStackJr

# 2. Crear entorno virtual

python -m venv venv

# 3. Activar entorno virtual

# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Instalar dependencias

pip install -r requirements.txt

# 5. Ejecutar comando

python main.py --help
- Explicación y ayuda de los comandos disponibles para utilizar.

# 6. Sintaxis general

python main.py <latitud> <longitud> <producto> [opciones]

    - Opciones:

    --nearest        : Buscar la más cercana (caso 1) [POR DEFECTO]
    --cheapest       : Buscar la más cercana con menor precio (caso 2)
    --store          : Buscar la más cercana con tienda (caso 3)
    --store-cheapest : Buscar la más cercana con tienda y menor precio (caso 4)

# 7. Desafío extra API REST

- Iniciar API
python api.py

- Documentación interactiva disponible con Swagger en:

    http://localhost:8000/docs



# 8. Búsquedas generales (Endpoints generales)

- Ejemplos:

 http://localhost:8000/api/stations/nearest?lat=-33.4489&lng=-70.6693&product=95

 http://localhost:8000/api/stations/cheapest?lat=-33.4489&lng=-70.6693&product=diesel

 http://localhost:8000/api/stations/with-store?lat=-33.4489&lng=-70.6693&product=93

 http://localhost:8000/api/stations/store-cheapest?lat=-33.4489&lng=-70.6693&product=97