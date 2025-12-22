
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

import sys, json
from datetime import datetime
from pathlib import Path

class RegistradorJSON:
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
        "Establece la fecha y hora actual a la variable 'self.tiempo_fin' en formato '%Y-%m-%d %H:%M:%S'"
        ahora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.tiempo_fin = ahora

    def _set_DICCIONARIO_ENTRADA(self, diccionario_entrada: dict = {}):
        """Establece el diccionario que contiene el log actual de entrada a la variable 'self.DICCIONARIO_ENTRADA'. """
        if not diccionario_entrada:
            msg = f"[ERROR] - El diccionario no contiene informacion."
            sys.exit(msg)
        self.DICCIONARIO_ENTRADA = diccionario_entrada


    def _set_CLAVE_Y_ADICIONAL(self, diccionario_entrada: dict = None) -> None:
        """Divide el diccionario de entrada en diccionarios de elementos clave y adicionales.

        Los elementos clave son campos predeterminados del aplicativo que normalizan el formato
        del registro (log), proporcionando una estructura consistente. Los elementos adicionales
        son cualquier otro campo que se desee incluir en el registro.

        Nota:
            - La comparación de claves se realiza en minúsculas para los elementos clave.
            - Solo se incluyen elementos clave que existan en el diccionario de entrada.
            - Los elementos adicionales son todos aquellos cuyas claves no están en 
            self.ELEMENTOS_CLAVE (comparación exacta, sensible a mayúsculas).
            """
        if diccionario_entrada:
            diccionario = diccionario_entrada   
        else:
            diccionario = self.DICCIONARIO_ENTRADA

        self.DICCIONARIO_CLAVE = {clave: diccionario[clave] for clave in self.ELEMENTOS_CLAVE if clave.lower() in diccionario}
        self.DICCIONARIO_ADICIONAL = {clave: valor for clave, valor in diccionario.items() if clave not in self.ELEMENTOS_CLAVE}

    def _set_ELEMENTOS(self) -> None:
        """Asigna los valores de los elementos clave como atributos de la instancia.
        
        Itera sobre la lista de elementos clave definidos (self.ELEMENTOS_CLAVE) y, para cada uno
        que exista en self.DICCIONARIO_CLAVE, asigna su valor al atributo correspondiente de la
        instancia. Esto transforma el diccionario de datos en atributos accesibles directamente
        mediante `self.<nombre_elemento>`.
        
        Raises:
            SystemExit: Si self.DICCIONARIO_CLAVE está vacío, imprime un error y termina la ejecución.
        
        Nota:
            - Solo se asignan los elementos definidos en self.ELEMENTOS_CLAVE.
            - La comparación es sensible a mayúsculas/minúsculas.
            - Los elementos no encontrados en el diccionario se ignoran (no se asignan).
        """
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
        """Construye el diccionario final del registro con una estructura normalizada.

        Nota:
            - El orden de los campos clave es fijo y garantiza consistencia entre registros.
            - Los elementos adicionales se añaden al final, manteniendo sus propios órdenes.
            - self.tiempo_fin debe estar previamente establecido por otro método.
            - Este método debe ejecutarse después de _set_ELEMENTOS().
        """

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
        """Incrementa en 1 el valor de 'self.ultimo_id' necesario para llevar el registro ordenado de logs."""
        self.ultimo_id += 1

    def _crear_log_actual(self):
        """Depura el diccionario 'self.DICCIONARIO_ORDENADO' quitando de el los valores vacios o nulos.
        Dejando solo el nuevo que se va a adjuntar en el archivo json.
        """
        self.LOG_ACTUAL = {clave: valor for clave, valor in self.DICCIONARIO_ORDENADO.items() if valor not in [None, "", "null", "NULL"]}

    def _agregar_log(self):
        """ Agrega el 'elf.LOG_ACTUAL' al conjunto de logs a imprimir en el archivo json."""
        self.JSON_ACTUAL.append(self.LOG_ACTUAL)

    def _set_varios(self, diccionario: dict) -> None:
        """Ejecuta el pipeline completo para crear un registro (log) estructurado.

        Orquesta secuencialmente todos los pasos necesarios para transformar un diccionario
        de datos en bruto en un registro normalizado, formateado y persistido, siguiendo
        el estándar definido por la aplicación.

        Nota:
            - Este es el método principal de la clase para crear registros.
            - El orden de ejecución es crítico y no debe modificarse.
            - Cada llamada procesa un registro independiente.
            - Los campos adicionales se preservan en el registro final.
        """
        self._set_AHORA()
        self._set_DICCIONARIO_ENTRADA(diccionario)
        self._set_CLAVE_Y_ADICIONAL()
        self._set_ELEMENTOS()
        self._set_DICCIONARIO_ORDENADO()
        self._crear_log_actual()
        self._agregar_log()

    def log_to_json(self, diccionario: dict) -> None:
        """ Entrada principal para crear y guardar un registro (log) en formato JSON.
        
        Método público que expone la funcionalidad completa del logger en una sola llamada.
        Recibe un diccionario con los datos del evento, lo procesa a través del pipeline
        de normalización y lo persiste inmediatamente en el archivo JSON configurado.
        
        Este es el método que los usuarios de la clase deben llamar para generar logs,
        abstrayendo toda la complejidad interna del procesamiento y serialización.
        """
        self._set_varios(diccionario)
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
        """Persiste el registro actual en formato JSON en el sistema de archivos.
        
        Guarda el contenido de `self.JSON_ACTUAL` en el archivo especificado por
        `self.JSON_SALIDA_PATH` con formato JSON legible (indentado). Este método
        es fundamental para la persistencia de los registros generados.

        Nota:
            - Usa indentación de 4 espacios para mejor legibilidad humana.
            - Codificación UTF-8 garantiza compatibilidad con caracteres especiales.
            - Sobrescribe el archivo completo en cada ejecución.
            - En caso de error, termina la ejecución ya que es considerado fatal.
            - Considera implementar rotación de logs si se generan muchos registros.

        """

        try:
            with open(self.JSON_SALIDA_PATH, "w", encoding='utf-8') as f:
                json.dump(self.JSON_ACTUAL, f, indent=4)
        except Exception as e:
            print(f"[FATAL] - No se pudo guardar la informacion del log.")
            sys.exit(1)