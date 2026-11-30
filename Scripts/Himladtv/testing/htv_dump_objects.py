from datetime import datetime
import json
import os
import services
import sims4.commands
from sims4.resources import Types

try:
    from Himladtv.config import HimladTVBaseConfig
except ImportError:
    HimladTVBaseConfig = None


TARGET_IDS_FILENAME = "htv_dump_objects.txt"


def _get_mod_base_folder():
    """Devuelve la ruta base del mod desde HimladTVBaseConfig o ruta por defecto."""
    if HimladTVBaseConfig is not None and hasattr(HimladTVBaseConfig, "MOD_BASE_FOLDER"):
        return HimladTVBaseConfig.MOD_BASE_FOLDER

    user_profile = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    return os.path.join(user_profile, "Documents", "Electronic Arts", "Los Sims 4", "Mods", "Himladtv")


def _get_himladtv_logs_dir():
    """Devuelve la ruta <base_mod>\\himladtv\\logs y crea las carpetas si no existen."""
    base_folder = _get_mod_base_folder()
    logs_dir = os.path.join(base_folder, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    return logs_dir


def load_target_object_ids_from_file(filename=TARGET_IDS_FILENAME):
    """Lee una lista de IDs numéricos desde <MOD_BASE_FOLDER>\\htv_dump_objects.txt."""
    base_folder = _get_mod_base_folder()
    os.makedirs(base_folder, exist_ok=True)
    file_path = os.path.join(base_folder, filename)

    if not os.path.isfile(file_path):
        # Crea un fichero de ejemplo vacío/comentado si aún no existe
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("# Escribe un ID de objeto por linea (admite decimal o hexadecimal 0x...)\n")
            f.write("# Ejemplo:\n")
            f.write("# 15627776876792492107\n")
        return (), file_path

    loaded_ids = []
    with open(file_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            # Permite comentarios con '#' o '//' y espacios/comas alrededor
            clean_line = raw_line.split("#", 1)[0].split("//", 1)[0].strip().rstrip(",")
            if not clean_line:
                continue
            try:
                parsed_id = int(clean_line, 0)  # Soporta decimal y hexadecimal (0x...)
                if parsed_id not in loaded_ids:
                    loaded_ids.append(parsed_id)
            except ValueError:
                continue

    return tuple(loaded_ids), file_path


def _safe_json_value(value):
    """Convierte valores de objetos de Los Sims 4 a tipos serializables en JSON."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple, set)):
        return [_safe_json_value(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _safe_json_value(v) for k, v in value.items()}
    if hasattr(value, "guid64"):
        return {
            "class_name": type(value).__name__,
            "guid64": getattr(value, "guid64", None),
        }
    return str(value)


def _extract_main_properties(obj, definition_id):
    """Extrae las propiedades principales de un objeto encontrado en el juego."""
    props = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "requested_id": definition_id,
        "found_in": getattr(obj, "_source_location", "unknown"),
        "python_class": type(obj).__name__,
        "python_module": type(obj).__module__,
    }

    candidate_attrs = (
        "id",
        "guid64",
        "definition_id",
        "name",
        "is_sim",
        "is_downloaded",
        "is_on_active_lot",
        "location",
        "position",
        "forward",
        "level",
        "routing_surface",
        "state_value",
        "current_object_set_id",
        "owner_household_id",
    )

    attributes_data = {}
    for attr in candidate_attrs:
        if hasattr(obj, attr):
            try:
                attributes_data[attr] = _safe_json_value(getattr(obj, attr))
            except Exception as exc:
                attributes_data[attr] = f"<error leyendo atributo: {exc}>"

    if hasattr(obj, "_super_affordances"):
        try:
            super_affs = getattr(obj, "_super_affordances") or ()
            attributes_data["super_affordances_count"] = len(super_affs)
            attributes_data["super_affordances_guids"] = [
                getattr(aff, "guid64", str(aff)) for aff in super_affs
            ]
        except Exception as exc:
            attributes_data["super_affordances_error"] = str(exc)

    props["properties"] = attributes_data
    return props


def _find_matching_objects(target_id):
    """Busca objetos vivos en el gestor de objetos; si no hay instancia viva, revisa el tuning."""
    matches = []

    object_manager = services.object_manager()
    if object_manager is not None:
        for game_obj in object_manager.get_all():
            obj_id = getattr(game_obj, "id", None)
            def_id = getattr(game_obj, "definition_id", None)
            guid64 = getattr(game_obj, "guid64", None)
            if target_id in (obj_id, def_id, guid64):
                setattr(game_obj, "_source_location", "object_manager")
                matches.append(game_obj)

    if not matches:
        inst_manager = services.get_instance_manager(Types.OBJECT)
        if inst_manager is not None:
            tuned_cls = inst_manager.get(target_id)
            if tuned_cls is not None:
                setattr(tuned_cls, "_source_location", "instance_manager_object")
                matches.append(tuned_cls)

    return matches


def inspect_objects_to_json_logs(object_ids=None):
    """Busca objetos por tupla de IDs (o desde htv_dump_objects.txt) y escribe un JSON por cada uno."""
    if object_ids is None:
        object_ids, _ = load_target_object_ids_from_file()

    logs_dir = _get_himladtv_logs_dir()
    generated_files = []

    for obj_id in object_ids:
        found_items = _find_matching_objects(obj_id)
        if not found_items:
            continue

        report_payload = {
            "object_id": obj_id,
            "matches_count": len(found_items),
            "objects": [_extract_main_properties(item, obj_id) for item in found_items],
        }

        output_path = os.path.join(logs_dir, f"{obj_id}.txt")
        with open(output_path, "w", encoding="utf-8") as report_file:
            json.dump(report_payload, report_file, indent=4, ensure_ascii=False)

        generated_files.append(output_path)

    return generated_files


@sims4.commands.Command("htv_dump_objects", command_type=sims4.commands.CommandType.Live)
def htv_dump_objects_command(_connection=None):
    """Comando de consola en Los Sims 4 que carga htv_dump_objects.txt y genera los reportes JSON."""
    output = sims4.commands.CheatOutput(_connection)
    try:
        target_ids, source_file = load_target_object_ids_from_file()
        if not target_ids:
            output(f"No hay IDs validos en: {source_file}")
            return

        files = inspect_objects_to_json_logs(target_ids)
        if files:
            output(f"Reportes generados ({len(files)}) desde {source_file}:")
            for path in files:
                output(f" - {path}")
        else:
            output(f"No se encontraron objetos coincidentes para los {len(target_ids)} IDs leidos.")
    except Exception as exc:
        output(f"Error al generar reportes: {exc}")