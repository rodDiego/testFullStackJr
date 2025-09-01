"""Validaciones para parámetros de entrada del buscador de estaciones"""

from typing import Union, Tuple


class Validators:
    """Validaciones para parámetros de entrada"""
    
    # Productos válidos que acepta el sistema
    VALID_PRODUCTS = {
        '93': 'Gasolina 93',
        '95': 'Gasolina 95', 
        '97': 'Gasolina 97',
        'diesel': 'Diesel',
        'kerosene': 'Kerosene'
    }
    
    @staticmethod
    def validate_coordinates(lat: float, lng: float) -> Tuple[bool, str]:

        """ Valida coordenadas de latitud y longitud """

        try:
            lat = float(lat)
            lng = float(lng)
        except (ValueError, TypeError):
            return False, "Las coordenadas deben ser números válidos"
        
        if not (-90 <= lat <= 90):
            return False, "La latitud debe estar entre -90 y 90"
        
        if not (-180 <= lng <= 180):
            return False, "La longitud debe estar entre -180 y 180"
        
        return True, ""
    
    @staticmethod
    def validate_product(product: str) -> Tuple[bool, str]:
        
        """ Valida el tipo de producto de combustible """

        if not product or not isinstance(product, str):
            return False, "El producto es requerido"
        
        product = product.lower().strip()
        
        if product not in Validators.VALID_PRODUCTS:
            valid_options = ", ".join(Validators.VALID_PRODUCTS.keys())
            return False, f"Producto inválido. Opciones válidas: {valid_options}"
        
        return True, ""
    
    @staticmethod
    def normalize_product(product: str) -> str:

        """ Normaliza el nombre del producto (convierte a minúsculas y quita espacios) """

        return product.lower().strip()


# Función de prueba temporal 
def test_function():
    """Función de prueba para verificar que el módulo funciona"""
    # Probar validación de coordenadas
    valid, _ = Validators.validate_coordinates(-33.4489, -70.6693)
    
    # Probar validación de producto
    valid_product, _ = Validators.validate_product("95")
    
    # Probar normalización
    normalized = Validators.normalize_product("  DIESEL  ")
    
    if valid and valid_product and normalized == "diesel":
        return "validators funcionando correctamente"
    else:
        return "validators con errores"