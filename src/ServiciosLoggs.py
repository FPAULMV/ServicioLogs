
# ----- HECHO -----
# Pasarle un diccionario
# Obtener los datos que coincidan con el establecido.
# Agregar al final todas las columnas que no coincidan.
# Setear valores que coincidan con los esperados.
# Crear diccionario con los valores seteados mas los valores adicionales.
# Eliminar los elementos none o "" del diccionario.
# Guardar resultado como el log actual.
# Al crear el objeto 
#  - Leer el archivo de salida, si existe. 
#  - Si existe guardar la informacion en una variable a la que agregaremos los logs siguientes.
#  - Obtener el valor mas alto del id, si existe y asignarlo al 'ultimo id'
# Agregar el LOG_ACTUAL al JSON_ACTUAL para unificarlos.
# Guardar el JSON_ACTUAL.

# ----- PENDIENTE -----



import sys, json, time
from datetime import datetime
from pathlib import Path

class Registrador:
    def __init__(self, json_salida_path: str):
        # Elementos clave.
        self.id = 0
        self.tipo_aletra = None
        self.tiempo_inicio = None
        self.tiempo_fin = None
        self.modulo = None
        self.funcion = None
        self.mensaje = None
        self.detalles = None
        self.ultimo_id = None
        self.JSON_SALIDA_PATH = Path(json_salida_path)

        # Elementos de apoyo.

        # Diccionarios y listas clave.
        self.DICCIONARIO_ENTRADA = {}
        self.DICCIONARIO_CLAVE = {}
        self.DICCIONARIO_ADICIONAL = {}
        self.DICCIONARIO_ORDENADO = {}
        self.LOG_ACTUAL = []
        self.JSON_ACTUAL = None
        self.ELEMENTOS_CLAVE =  ['id', 'tipo_aletra', 'tiempo_inicio', 'modulo', 'funcion', 'mensaje', 'detalles']

        # Ejecuciones.
        self._validar_JSON_SALIDA_PATH()
        self._get_JSON_ACTUAL()
        self._get_ULTIMO_ID()

    def _set_AHORA(self) -> None:
        ahora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.tiempo_fin = ahora

    def _set_DICCIONARIO_ENTRADA(self, diccionario_entrada: dict = {}):
        if not diccionario_entrada:
            msg = f"[ERROR] - El diccionario no contiene informacion."
            sys.exit(msg)
        self.DICCIONARIO_ENTRADA = diccionario_entrada

    def _set_CLAVE_ADICIONAL(self, diccionario_entrada: dict = {}) -> None:

        if diccionario_entrada:
            diccionario = diccionario_entrada
        else:
            diccionario = self.DICCIONARIO_ENTRADA

        self.DICCIONARIO_CLAVE = {clave: diccionario[clave] for clave in self.ELEMENTOS_CLAVE if clave.lower() in diccionario}
        self.DICCIONARIO_ADICIONAL = {clave: valor for clave, valor in diccionario.items() if clave not in self.ELEMENTOS_CLAVE}

    def _set_ELEMENTOS(self) -> None:
        if not self.DICCIONARIO_CLAVE:
            msg = f"[ERROR] - El diccionario ordenado no tiene informacion para setear."
            print(msg)

        dicc = self.DICCIONARIO_CLAVE
        for elemento in self.ELEMENTOS_CLAVE:
            if elemento in dicc.keys():
                if elemento == 'id':
                    self.id = dicc[elemento]
                elif elemento == 'tipo_aletra':
                    self.tipo_aletra = dicc[elemento]
                elif elemento == 'tiempo_inicio':
                    self.tiempo_inicio = dicc[elemento]
                elif elemento == 'modulo':
                    self.modulo = dicc[elemento]
                elif elemento == 'funcion':
                    self.funcion = dicc[elemento]
                elif elemento == 'mensaje':
                    self.mensaje = dicc[elemento]
                elif elemento == 'detalles':
                    self.detalles = dicc[elemento]

    def _set_DICCIONARIO_ORDENADO(self):
        dicc = {
            "id": self.ultimo_id,
            "tipo_aletra": self.tipo_aletra,
            "tiempo_inicio": self.tiempo_inicio,
            "tiempo_fin": self.tiempo_fin,
            "modulo": self.modulo,
            "funcion": self.funcion,
            "mensaje": self.mensaje,
            "detalles": self.detalles,
        }
        dicc.update(self.DICCIONARIO_ADICIONAL)
        self._incrementar_ultimo_id()
        self.DICCIONARIO_ORDENADO = dicc

    def _incrementar_ultimo_id(self):
        self.ultimo_id += 1

    def _crear_log_actual(self):
        self.LOG_ACTUAL = {clave: valor for clave, valor in self.DICCIONARIO_ORDENADO.items() if valor not in [None, "", "null", "NULL"]}

    def _agregar_log(self):
        """ Agrega el log actual a la lista de logs."""
        self.JSON_ACTUAL.append(self.LOG_ACTUAL)

    def _set_varios(self, diccionario: dict) -> None:
        self._set_AHORA()
        self._set_DICCIONARIO_ENTRADA(diccionario)
        self._set_CLAVE_ADICIONAL()
        self._set_ELEMENTOS()
        self._set_DICCIONARIO_ORDENADO()
        self._crear_log_actual()
        self._agregar_log()

    def log_to_json(self, diccionario: dict) -> None:
        self._set_varios(diccionario)
        input("Enter para guardar.")
        self._save_json_log()


    # ---------- PARTE 2 ----------

    def _validar_JSON_SALIDA_PATH(self):
        """Valida:
            - Se haya asignado un valor a  JSON_SALIDA_PATH.
            - Que sea un path existente.
            - Que sea un archivo valido.
            """

        if self.JSON_SALIDA_PATH is None:
            print ("[INFO] - JSON_SALIDA_PATH, no tiene un valor establecido.")
            sys.exit()
        if not self.JSON_SALIDA_PATH.exists():
            print("[ERROR] - No se encuentra la ruta indicada en: JSON_SALIDA_PATH")
            sys.exit()
        if not self.JSON_SALIDA_PATH.is_file():
            print("[ERROR] - JSON_SALIDA_PATH: no es un archivo valido.")
            sys.exit()

    def _get_JSON_ACTUAL(self) -> None:
        "Obtiene el contenido del json actual, despues de haberse especificado."

        try:
            with open(self.JSON_SALIDA_PATH, "r", encoding='utf-8') as f:
                self.JSON_ACTUAL = json.load(f)
        except json.JSONDecodeError as e:
            print(f"[WARNING] - No se pudo obtener el contenido del archivo json.\n{e}")
            self.JSON_ACTUAL = [{"id": self.id}]

    def _get_ULTIMO_ID(self) -> None:
        """ Obtiene el valor mas alto del 'id'."""
        dicc = self.JSON_ACTUAL
        max_id = max(dicc, key=lambda x: x['id'])['id']
        self.ultimo_id = max_id+1

    def _save_json_log(self) -> None:
        try:
            with open(self.JSON_SALIDA_PATH, "w", encoding='utf-8') as f:
                json.dump(self.JSON_ACTUAL, f, indent=4)
        except Exception as e:
            print(f"[FATAL] - No se pudo guardar la informacion del log.")
            sys.exit(1)


log = Registrador(json_salida_path=r"..\storage\logs\sistem_ejecution_log.json")
log.log_to_json()


