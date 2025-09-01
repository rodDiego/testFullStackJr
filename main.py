"""
Principal para buscar estaciones de combustible
4 casos de búsqueda requeridos en la prueba técnica
"""

import json
import sys
from typing import Dict, Any, Optional
from utils.api_client import BencinaAPI
from utils.validators import Validators
from utils.calculations import StationCalculator


class StationFinder:

    """ Buscador principal de estaciones de combustible """
    
    def __init__(self):

        """ Inicializa el buscador con sus dependencias """

        self.api_client = BencinaAPI()
        self.calculator = StationCalculator()
        self.validators = Validators()
        self.stations_cache = None
    
    def _get_stations(self) -> list:

        """ Obtiene las estaciones """

        if self.stations_cache is None:
            print(" Obteniendo datos de estaciones...")
            self.stations_cache = self.api_client.get_all_stations()
        return self.stations_cache
    
    def _format_station_response(self, station: Dict[Any, Any], lat: float, lng: float, 
                                product: str, price: float) -> Dict[str, Any]:
        """
        Formatea la respuesta de una estación según el formato requerido
        
        Args:
            station: Datos de la estación
            lat, lng: Coordenadas de búsqueda
            product: Producto buscado
            price: Precio del producto
            
        Returns:
            Dict: Respuesta formateada según especificación
        """
        try:
            station_lat = float(station.get('Latitud', 0))
            station_lng = float(station.get('Longitud', 0))
        except (ValueError, TypeError):
            station_lat = station_lng = 0
        
        # Calcular distancia
        distance = self.calculator.haversine_distance(lat, lng, station_lat, station_lng)
        
        # Información de tienda
        tienda_info = station.get('Tienda', {})
        has_store = self.calculator.has_store(station)
        
        return {
            "id": str(station.get('CodEs', '')),
            "compania": station.get('Compania', ''),
            "direccion": station.get('Direccion', ''),
            "comuna": station.get('Comuna', ''),
            "region": station.get('Region', ''),
            "latitud": station_lat,
            "longitud": station_lng,
            "distancia_lineal": distance,
            "precio_producto": int(price),
            "tienda": {
                "codigo": tienda_info.get('CodigoTienda', '') if has_store else '',
                "nombre": tienda_info.get('NombreTienda', '') if has_store else '',
                "tipo": tienda_info.get('Tipo', '') if has_store else ''
            },
            "tiene_tienda": has_store
        }
    
    def find_nearest_station(self, lat: float, lng: float, product: str) -> Dict[str, Any]:
        
        """ CASO 1: Encuentra la estación más cercana por producto """

        try:
            print(f" Caso 1: Buscando estación más cercana con {product}")
            
            # Validaciones
            valid_coords, error_msg = self.validators.validate_coordinates(lat, lng)
            if not valid_coords:
                return {"success": False, "error": error_msg}
            
            valid_product, error_msg = self.validators.validate_product(product)
            if not valid_product:
                return {"success": False, "error": error_msg}
            
            # Obtener y filtrar estaciones
            stations = self._get_stations()
            product_normalized = self.validators.normalize_product(product)
            filtered_stations = self.calculator.filter_stations_by_product(stations, product_normalized)
            
            if not filtered_stations:
                return {"success": False, "error": f"No se encontraron estaciones con {product}"}
            
            print(f" Encontradas {len(filtered_stations)} estaciones con {product}")
            
            # Encontrar la más cercana
            nearest_station = None
            min_distance = float('inf')
            
            for station in filtered_stations:
                try:
                    station_lat = float(station.get('Latitud', 0))
                    station_lng = float(station.get('Longitud', 0))
                    
                    distance = self.calculator.haversine_distance(lat, lng, station_lat, station_lng)
                    
                    if distance < min_distance:
                        min_distance = distance
                        nearest_station = station
                
                except (ValueError, TypeError):
                    continue
            
            if not nearest_station:
                return {"success": False, "error": "No se pudo calcular distancias"}
            
            # Obtener precio
            product_name = self.validators.VALID_PRODUCTS[product_normalized]
            price = self.calculator.get_product_price(nearest_station, product_name)
            
            response_data = self._format_station_response(nearest_station, lat, lng, product, price)
            
            return {"success": True, "data": response_data}
            
        except Exception as e:
            return {"success": False, "error": f"Error interno: {str(e)}"}
    
    def find_nearest_cheapest_station(self, lat: float, lng: float, product: str) -> Dict[str, Any]:

        """ CASO 2: Encuentra la estación más cercana con menor precio por producto """

        try:
            print(f" Caso 2: Buscando estación más cercana con menor precio de {product}")
            
            # Validaciones
            valid_coords, error_msg = self.validators.validate_coordinates(lat, lng)
            if not valid_coords:
                return {"success": False, "error": error_msg}
            
            valid_product, error_msg = self.validators.validate_product(product)
            if not valid_product:
                return {"success": False, "error": error_msg}
            
            # Obtener y filtrar estaciones
            stations = self._get_stations()
            product_normalized = self.validators.normalize_product(product)
            filtered_stations = self.calculator.filter_stations_by_product(stations, product_normalized)
            
            if not filtered_stations:
                return {"success": False, "error": f"No se encontraron estaciones con {product}"}
            
            print(f" Encontradas {len(filtered_stations)} estaciones con {product}")
            
            # Encontrar precio mínimo
            product_name = self.validators.VALID_PRODUCTS[product_normalized]
            min_price = float('inf')
            
            for station in filtered_stations:
                price = self.calculator.get_product_price(station, product_name)
                if price and price < min_price:
                    min_price = price
            
            if min_price == float('inf'):
                return {"success": False, "error": "No se encontraron precios válidos"}
            
            print(f" Precio mínimo encontrado: ${min_price}")
            
            # Entre las estaciones con precio mínimo, encontrar la más cercana
            cheapest_stations = []
            for station in filtered_stations:
                price = self.calculator.get_product_price(station, product_name)
                if price == min_price:
                    cheapest_stations.append(station)
            
            print(f" {len(cheapest_stations)} estaciones con precio mínimo")
            
            # Encontrar la más cercana entre las más baratas
            nearest_station = None
            min_distance = float('inf')
            
            for station in cheapest_stations:
                try:
                    station_lat = float(station.get('Latitud', 0))
                    station_lng = float(station.get('Longitud', 0))
                    
                    distance = self.calculator.haversine_distance(lat, lng, station_lat, station_lng)
                    
                    if distance < min_distance:
                        min_distance = distance
                        nearest_station = station
                
                except (ValueError, TypeError):
                    continue
            
            if not nearest_station:
                return {"success": False, "error": "No se pudo encontrar estación válida"}
            
            response_data = self._format_station_response(nearest_station, lat, lng, product, min_price)
            
            return {"success": True, "data": response_data}
            
        except Exception as e:
            return {"success": False, "error": f"Error interno: {str(e)}"}
    
    def find_nearest_station_with_store(self, lat: float, lng: float, product: str) -> Dict[str, Any]:

        """ CASO 3: Encuentra la estación más cercana con tienda por producto """

        try:
            print(f" Caso 3: Buscando estación más cercana con tienda que venda {product}")
            
            # Validaciones
            valid_coords, error_msg = self.validators.validate_coordinates(lat, lng)
            if not valid_coords:
                return {"success": False, "error": error_msg}
            
            valid_product, error_msg = self.validators.validate_product(product)
            if not valid_product:
                return {"success": False, "error": error_msg}
            
            # Obtener y filtrar estaciones
            stations = self._get_stations()
            product_normalized = self.validators.normalize_product(product)
            filtered_stations = self.calculator.filter_stations_by_product(stations, product_normalized)
            
            if not filtered_stations:
                return {"success": False, "error": f"No se encontraron estaciones con {product}"}
            
            # Filtrar solo estaciones con tienda
            stations_with_store = [s for s in filtered_stations if self.calculator.has_store(s)]
            
            if not stations_with_store:
                return {"success": False, "error": f"No se encontraron estaciones con tienda que vendan {product}"}
            
            print(f" Encontradas {len(stations_with_store)} estaciones con tienda")
            
            # Encontrar la más cercana
            nearest_station = None
            min_distance = float('inf')
            
            for station in stations_with_store:
                try:
                    station_lat = float(station.get('Latitud', 0))
                    station_lng = float(station.get('Longitud', 0))
                    
                    distance = self.calculator.haversine_distance(lat, lng, station_lat, station_lng)
                    
                    if distance < min_distance:
                        min_distance = distance
                        nearest_station = station
                
                except (ValueError, TypeError):
                    continue
            
            if not nearest_station:
                return {"success": False, "error": "No se pudo calcular distancias"}
            
            # Obtener precio
            product_name = self.validators.VALID_PRODUCTS[product_normalized]
            price = self.calculator.get_product_price(nearest_station, product_name)
            
            response_data = self._format_station_response(nearest_station, lat, lng, product, price)
            
            return {"success": True, "data": response_data}
            
        except Exception as e:
            return {"success": False, "error": f"Error interno: {str(e)}"}
    
    def find_nearest_store_cheapest_station(self, lat: float, lng: float, product: str) -> Dict[str, Any]:

        """ CASO 4: Encuentra la estación más cercana con tienda y menor precio por producto """

        try:
            print(f" Caso 4: Buscando estación más cercana con tienda y menor precio de {product}")
            
            # Validaciones
            valid_coords, error_msg = self.validators.validate_coordinates(lat, lng)
            if not valid_coords:
                return {"success": False, "error": error_msg}
            
            valid_product, error_msg = self.validators.validate_product(product)
            if not valid_product:
                return {"success": False, "error": error_msg}
            
            # Obtener y filtrar estaciones
            stations = self._get_stations()
            product_normalized = self.validators.normalize_product(product)
            filtered_stations = self.calculator.filter_stations_by_product(stations, product_normalized)
            
            if not filtered_stations:
                return {"success": False, "error": f"No se encontraron estaciones con {product}"}
            
            # Filtrar solo estaciones con tienda
            stations_with_store = [s for s in filtered_stations if self.calculator.has_store(s)]
            
            if not stations_with_store:
                return {"success": False, "error": f"No se encontraron estaciones con tienda que vendan {product}"}
            
            print(f" Encontradas {len(stations_with_store)} estaciones con tienda")
            
            # Encontrar precio mínimo entre las estaciones con tienda
            product_name = self.validators.VALID_PRODUCTS[product_normalized]
            min_price = float('inf')
            
            for station in stations_with_store:
                price = self.calculator.get_product_price(station, product_name)
                if price and price < min_price:
                    min_price = price
            
            if min_price == float('inf'):
                return {"success": False, "error": "No se encontraron precios válidos en estaciones con tienda"}
            
            print(f" Precio mínimo en estaciones con tienda: ${min_price}")
            
            # Entre las estaciones con tienda y precio mínimo, encontrar la más cercana
            cheapest_store_stations = []
            for station in stations_with_store:
                price = self.calculator.get_product_price(station, product_name)
                if price == min_price:
                    cheapest_store_stations.append(station)
            
            print(f" {len(cheapest_store_stations)} estaciones con tienda y precio mínimo")
            
            # Encontrar la más cercana
            nearest_station = None
            min_distance = float('inf')
            
            for station in cheapest_store_stations:
                try:
                    station_lat = float(station.get('Latitud', 0))
                    station_lng = float(station.get('Longitud', 0))
                    
                    distance = self.calculator.haversine_distance(lat, lng, station_lat, station_lng)
                    
                    if distance < min_distance:
                        min_distance = distance
                        nearest_station = station
                
                except (ValueError, TypeError):
                    continue
            
            if not nearest_station:
                return {"success": False, "error": "No se pudo encontrar estación válida"}
            
            response_data = self._format_station_response(nearest_station, lat, lng, product, min_price)
            
            return {"success": True, "data": response_data}
            
        except Exception as e:
            return {"success": False, "error": f"Error interno: {str(e)}"}


def show_help():
    """Muestra la ayuda de uso del script"""
    help_text = """
     BUSCADOR DE ESTACIONES DE COMBUSTIBLE

USO:
    python main.py <latitud> <longitud> <producto> [opciones]

PARÁMETROS:
    latitud    : Latitud de ubicación (ej: -33.4489)
    longitud   : Longitud de ubicación (ej: -70.6693)  
    producto   : Tipo de combustible (93, 95, 97, diesel, kerosene)

OPCIONES DE BÚSQUEDA:
    --nearest        : Buscar la más cercana (caso 1) [POR DEFECTO]
    --cheapest       : Buscar la más cercana con menor precio (caso 2)
    --store          : Buscar la más cercana con tienda (caso 3)
    --store-cheapest : Buscar la más cercana con tienda y menor precio (caso 4)

EJEMPLOS:
    # Caso 1: Estación más cercana con Gasolina 95 en Santiago
    python main.py -33.4489 -70.6693 95 --nearest
    
    # Caso 2: Estación más cercana con menor precio de diesel en Santiago
    python main.py -33.4489 -70.6693 diesel --cheapest
    
    # Caso 3: Estación más cercana con tienda que venda Gasolina 93
    python main.py -33.4489 -70.6693 93 --store
    
    # Caso 4: Estación más cercana con tienda y menor precio de Gasolina 97
    python main.py -33.4489 -70.6693 97 --store-cheapest

UBICACIONES DE EJEMPLO:
    Santiago    : -33.4489, -70.6693
    Valparaíso  : -33.0472, -71.6127
    Antofagasta : -23.6509, -70.3975
    Concepción  : -36.8201, -73.0444

PRODUCTOS DISPONIBLES:
    93      : Gasolina 93
    95      : Gasolina 95
    97      : Gasolina 97
    diesel  : Diesel
    kerosene: Kerosene
    """
    print(help_text)


def main():

    """ Función principal para ejecutar el script desde línea de comandos """
    
    # Mostrar ayuda si no hay suficientes argumentos
    if len(sys.argv) < 4 or '--help' in sys.argv or '-h' in sys.argv:
        show_help()
        return
    
    try:
        # Obtener parámetros
        lat = float(sys.argv[1])
        lng = float(sys.argv[2])
        product = sys.argv[3]
        
        print(f" Buscando estaciones cerca de ({lat}, {lng}) para {product}")
        print("=" * 60)
        
        # Crear buscador
        finder = StationFinder()
        result = None
        
        # Determinar qué caso ejecutar basado en argumentos
        if '--store-cheapest' in sys.argv:
            result = finder.find_nearest_store_cheapest_station(lat, lng, product)
        elif '--cheapest' in sys.argv:
            result = finder.find_nearest_cheapest_station(lat, lng, product)
        elif '--store' in sys.argv:
            result = finder.find_nearest_station_with_store(lat, lng, product)
        else:  # --nearest o por defecto
            result = finder.find_nearest_station(lat, lng, product)
        
        # Mostrar resultado
        print("\n" + "="*60)
        print(" RESULTADO:")
        print("="*60)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        # Mostrar resumen si fue exitoso
        if result.get('success'):
            data = result['data']
            print(f"\n RESUMEN:")
            print(f" Estación: {data['compania']} - {data['direccion']}")
            print(f" Ubicación: {data['comuna']}, {data['region']}")
            print(f" Distancia: {data['distancia_lineal']} km")
            print(f" Precio {product}: ${data['precio_producto']}")
            if data['tiene_tienda']:
                print(f" Tienda: {data['tienda']['nombre']} ({data['tienda']['tipo']})")
            else:
                print(" Tienda: No disponible")
        else:
            print(f"\n Error: {result.get('error')}")
        
    except ValueError:
        print(" Error: Las coordenadas deben ser números válidos")
        print(" Ejemplo: python main.py -33.4489 -70.6693 95 --nearest")
    except KeyboardInterrupt:
        print("\n\n Búsqueda cancelada por el usuario")
    except Exception as e:
        print(f" Error inesperado: {str(e)}")
        print(" Usa 'python main.py --help' para ver la ayuda")


if __name__ == "__main__":
    main()