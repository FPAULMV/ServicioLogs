import json, sys
from pathlib import Path
from datetime import datetime


class Registrador():
    """
    Es el objeto controlador del registro.
    """

    def __init__(self,
                 json_output_path: str = None):

        self.JSON_SALIDA_PATH = Path(json_output_path)
        self.LOG_JSON_INICIAL = [{"id": 0, "tipo_aletra": None, "tiempo_inicio": None, "tiempo_fin": None, "mensaje": ""}]
        self.LOG_ACTUAL = None
        self.MAX_ID = 0
        self.TIPOS = ["INFO", "ERROR", "WARNING", "FATAL"]
        self.TIPO = ""
        self.TIEMPO_INICIO = ""
        self.MENSAJE = ""
        self.SIGUIENTE_LOG = None


        self._validar_JSON_SALIDA_PATH()
        self._obtener_LOG_ACTUAL()
        self._obtener_MAX_ID()
        

    def _validar_JSON_SALIDA_PATH(self):
        """Valida:
            - Se haya asignado un valor a  JSON_SALIDA_PATH.
            - Que sea un path existente.
            - Que sea un archivo valido.
            """

        if self.JSON_SALIDA_PATH is None:
            print ("[INFO] - JSON_SALIDA_PATH, no tiene un valor establecido.\n Agregalo usando: -> config_json(json_salida_path='ruta.json') ")
            sys.exit()
        if not self.JSON_SALIDA_PATH.exists():
            print("[ERROR] - No se encuentra la ruta indicada en: JSON_SALIDA_PATH")
            sys.exit()
        if not self.JSON_SALIDA_PATH.is_file():
            print("[ERROR] - JSON_SALIDA_PATH: no es un archivo valido.")
            sys.exit()

    def _obtener_LOG_ACTUAL(self):
        "Obtiene el contenido del json actual, despues de haberse especificado."

        try:
            with open(self.JSON_SALIDA_PATH, "r", encoding='utf-8') as f:
                self.LOG_ACTUAL = json.load(f)
        except json.JSONDecodeError as e:
            print(f"[WARNING] - No se pudo obtener el contenido del archivo json.")
            self.LOG_ACTUAL = self.LOG_JSON_INICIAL

    def _obtener_MAX_ID(self):
        """Obtiene el valor maximo de la columna id. """

        self.MAX_ID = max(self.LOG_ACTUAL, key=lambda x: x['id'])['id']

    def set_TIPO(self, tipo: str):
        if tipo.upper() not in self.TIPOS:
            print(f"[ERROR] - No coincide el tipo de dato.")
        else:
            self.TIPO = f"[{tipo.upper()}]"

    def set_TIEMPO_INICIO(self, tiempo: str) -> None: 
        self.TIEMPO_INICIO = tiempo

    def set_MENSAJE(self, mensaje: str) -> None:
        self.MENSAJE = mensaje

    def _set_SIGUIENTE_LOG(self):
        """Crea un diccionario de salida para el log."""

        self.MAX_ID += 1
        ahora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.SIGUIENTE_LOG = {"id": self.MAX_ID, "tipo_aletra": self.TIPO, "tiempo_inicio": self.TIEMPO_INICIO, "tiempo_fin": ahora, "mensaje": self.MENSAJE}
         
    
    def _set_values(self, tipo: str, inicio: str, mensaje: str) -> None:
        self.set_TIPO(tipo)
        self.set_TIEMPO_INICIO(inicio)
        self.set_MENSAJE(mensaje)
        self._set_SIGUIENTE_LOG()


    def _save_json_log(self) -> None:
        self.LOG_ACTUAL.append(self.SIGUIENTE_LOG)
        try:
            with open(self.JSON_SALIDA_PATH, "w", encoding='utf-8') as f:
                json.dump(self.LOG_ACTUAL, f, indent=1, ensure_ascii=False)
        except Exception as e:
            print(f"[FATAL] - No se pudo guardar la informacion del log.")
            sys.exit(1)


    def log_to_json(self, tipo: str, inicio: str, mensaje: str) -> None:
        self._set_values(tipo, inicio, mensaje)
        self._save_json_log()


registrador = Registrador(json_output_path= r"..\storage\logs\sistem_ejecution_log.json")
