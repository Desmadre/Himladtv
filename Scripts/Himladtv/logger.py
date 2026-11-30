import datetime
import inspect
import os
import threading


MODS_BASE_FOLDER = os.path.join( os.path.expanduser("~"), "Documents", "Electronic Arts","Los Sims 4", "Mods",)
MOD_BASE_FOLDER = os.path.join(MODS_BASE_FOLDER, "Himladtv") + os.sep
MOD_LOG_FOLDER = os.path.join(MOD_BASE_FOLDER, "logs") + os.sep


class ModLogger:
    """Logger modular y seguro entre hilos para registrar acciones del mod."""

    def __init__(self, log_folder=MOD_LOG_FOLDER, encoding="utf-8"):
        self.log_folder = log_folder
        self.encoding = encoding
        self._lock = threading.Lock()
        self._ensure_log_folder()

    def _ensure_log_folder(self):
        """Crea la carpeta de logs si todavía no existe."""
        os.makedirs(self.log_folder, exist_ok=True)

    def get_log_file_path(self, date_obj=None):
        """Devuelve la ruta completa del archivo de log para la fecha indicada."""
        target_date = date_obj or datetime.datetime.now()
        filename = "{}.txt".format(target_date.strftime("%Y%m%d"))
        return os.path.join(self.log_folder, filename)

    @staticmethod
    def _resolve_caller_name(depth=2):
        """Obtiene automáticamente 'Clase.metodo' o 'funcion' de quien llamó al log."""
        frame = None
        try:
            frame = inspect.currentframe()
            for _ in range(depth):
                if frame is None:
                    break
                frame = frame.f_back

            if frame is None:
                return "Unknown"

            func_name = frame.f_code.co_name

            # Si el llamante es un método, intentamos extraer el nombre de su clase
            if "self" in frame.f_locals:
                cls_name = frame.f_locals["self"].__class__.__name__
                return "{}.{}".format(cls_name, func_name)
            if "cls" in frame.f_locals:
                cls_name = getattr(frame.f_locals["cls"], "__name__", str(frame.f_locals["cls"]))
                return "{}.{}".format(cls_name, func_name)

            return func_name
        except Exception:
            return "Unknown"
        finally:
            # Liberar referencias a frames evita ciclos de memoria en Python
            del frame

    def format_entry(self, message, source=None, timestamp=None):
        """Construye una línea con el formato exacto requerido."""
        now = timestamp or datetime.datetime.now()
        time_str = now.strftime("%H:%M:%S")
        caller = source if source else self._resolve_caller_name(depth=3)
        clean_message = str(message).rstrip("\r\n")
        return "{}  {} ->    {}\n".format(time_str, caller, clean_message)

    def log(self, message, source=None):
        """Escribe una línea en el archivo de log correspondiente al día actual."""
        entry = self.format_entry(message=message, source=source)
        log_path = self.get_log_file_path()

        with self._lock:
            self._ensure_log_folder()
            with open(log_path, mode="a", encoding=self.encoding) as log_file:
                log_file.write(entry)

