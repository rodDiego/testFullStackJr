"""Cliente para conectar con la API de Bencina en Línea"""

import requests
import json
from typing import List, Dict, Any


class BencinaAPI:
    """Cliente para la API de Bencina en Línea"""
    
    BASE_URL = "https://integracion.copec.cl/stations"
    
    def __init__(self):
        """Inicializa el cliente con configuración de sesión"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'es-ES,es;q=0.9'
        })
    
    def get_all_stations(self) -> List[Dict[Any, Any]]:

        """ Obtiene todas las estaciones de combustible desde la API """

        try:
            # Parámetros para obtener todas las estaciones
            params = {
                'codEs': -1,      # Todas las estaciones
                'company': -1,    # Todas las compañías
                'region': -1,     # Todas las regiones
                'comuna': -1      # Todas las comunas
            }
            
            print(" Conectando con la API de Bencina en Línea...")
            
            # Realizar la petición con timeout
            response = self.session.get(
                self.BASE_URL, 
                params=params, 
                timeout=30
            )
            
            # Verificar que la respuesta sea exitosa
            response.raise_for_status()
            
            # Decodificar JSON
            data = response.json()
            
            # Validar formato de respuesta
            if not data or not isinstance(data, list):
                raise Exception("Formato de respuesta inválido de la API")
            
            print(f" Se obtuvieron {len(data)} estaciones de la API")
            return data
            
        except requests.exceptions.Timeout:
            raise Exception("Timeout: La API tardó más de 30 segundos en responder")
        except requests.exceptions.ConnectionError:
            raise Exception("Error de conexión: No se pudo conectar con la API")
        except requests.exceptions.HTTPError as e:
            raise Exception(f"Error HTTP {e.response.status_code}: {e.response.reason}")
        except json.JSONDecodeError as e:
            raise Exception(f"Error al decodificar respuesta JSON: {str(e)}")
        except Exception as e:
            raise Exception(f"Error inesperado al obtener estaciones: {str(e)}")
    
    def test_connection(self) -> bool:

        """ Prueba la conexión con la API sin obtener todos los datos """

        try:
            response = self.session.get(
                self.BASE_URL,
                params={'codEs': 1, 'company': -1, 'region': -1, 'comuna': -1},
                timeout=10
            )
            return response.status_code == 200
        except:
            return False


# Función de prueba temporal
def test_function():
    """Función de prueba para verificar que el módulo funciona"""
    client = BencinaAPI()
    
    # Probar conexión básica 
    if client.test_connection():
        return "api_client funcionando - Conexión exitosa"
    else:
        return "api_client funcionando - API no disponible (normal en desarrollo)"