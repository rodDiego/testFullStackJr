"""Cálculos de distancia y operaciones con estaciones de combustible"""

import math
from typing import List, Dict, Any, Optional


class StationCalculator:
    """Calculadora para operaciones con estaciones de combustible"""
    
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calcula la distancia entre dos puntos usando la fórmula de Haversine
        
        Args:
            lat1, lon1 (float): Coordenadas del primer punto
            lat2, lon2 (float): Coordenadas del segundo punto
            
        Returns:
            float: Distancia en kilómetros (redondeado a 2 decimales)
            
        Example:
            distance = StationCalculator.haversine_distance(-33.4489, -70.6693, -33.4500, -70.6700)
            print(f"{distance:.2f} km")
        """
        # Radio de la Tierra en kilómetros
        R = 6371.0
        
        # Convertir grados a radianes
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Diferencias
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        # Fórmula de Haversine
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        
        return round(distance, 2)
    
    @staticmethod
    def get_product_price(station: Dict[Any, Any], product_name: str) -> Optional[float]:

        """ Obtiene el precio de un producto específico en una estación """

        if 'Prices' not in station or not station['Prices']:
            return None
        
        for price_info in station['Prices']:
            if price_info.get('Producto', '').lower() == product_name.lower():
                try:
                    return float(price_info.get('Precio', 0))
                except (ValueError, TypeError):
                    continue
        
        return None
    
    @staticmethod
    def has_store(station: Dict[Any, Any]) -> bool:

        """Verifica si una estación tiene tienda """
        
        return bool(
            station.get('Tienda') and 
            station.get('Tienda', {}).get('CodigoTienda')
        )
    
    @staticmethod
    def filter_stations_by_product(stations: List[Dict[Any, Any]], product_key: str) -> List[Dict[Any, Any]]:

        """ Filtra estaciones que tengan un producto específico disponible """

        from utils.validators import Validators
        
        product_name = Validators.VALID_PRODUCTS.get(product_key, product_key)
        filtered_stations = []
        
        for station in stations:
            price = StationCalculator.get_product_price(station, product_name)
            if price is not None and price > 0:
                filtered_stations.append(station)
        
        return filtered_stations


# Función de prueba temporal
def test_function():
    """Función de prueba para verificar que el módulo funciona"""
    # Probar cálculo de distancia 
    distance = StationCalculator.haversine_distance(
        -33.4489, -70.6693,  # Santiago
        -33.0472, -71.6127   # Valparaíso
    )
    
    # Probar verificación de tienda
    station_with_store = {"Tienda": {"CodigoTienda": "2510"}}
    has_store = StationCalculator.has_store(station_with_store)
    
    # Probar obtención de precio
    test_station = {
        "Prices": [
            {"Producto": "Gasolina 95", "Precio": "1350"}
        ]
    }
    price = StationCalculator.get_product_price(test_station, "Gasolina 95")
    
    if distance > 0 and has_store and price == 1350.0:
        return f"calculations funcionando - Distancia: {distance}km"
    else:
        return "calculations con errores"