from datetime import datetime
from Himladtv.logger import ModLogger
from Himladtv.config import HimladTVBaseConfig
import os
import sys


def dump_loaded_modules_to_txt(filename="loaded_modules_dump.txt"):
    """Lee los módulos cargados en sys.modules y los guarda en un archivo de texto."""
    try:
        # Intentar guardar en Documentos\Electronic Arts\Los Sims 4 (o en el directorio del script si no existe)
        sims4_docs = HimladTVBaseConfig.MOD_BASE_FOLDER
        sims4_docs_es = HimladTVBaseConfig.MOD_LOG_FOLDER

        if os.path.isdir(sims4_docs_es):
            target_dir = sims4_docs_es
        elif os.path.isdir(sims4_docs):
            target_dir = sims4_docs
        else:
            target_dir = os.path.dirname(os.path.abspath(__file__))

        os.makedirs(target_dir, exist_ok=True)
        output_path = os.path.join(target_dir, filename)

        module_names = sorted(sys.modules.keys())
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lines = [
            f"Fecha y hora: {now_str}",
            f"Python version: {sys.version}",
            f"Total modulos cargados: {len(module_names)}",
            "-" * 60,
        ]

        for mod_name in module_names:
            mod = sys.modules.get(mod_name)
            mod_file = getattr(mod, "__file__", "<built-in / namespace>") if mod is not None else "<None>"
            lines.append(f"{mod_name}  -->  {mod_file}")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

        return output_path
    except Exception as exc:
        print(f"[dump_loaded_modules_to_txt] Error: {exc}")
        return None


import sims4.commands


@sims4.commands.Command('dump_mods', command_type=sims4.commands.CommandType.Live)
def dump_mods_command(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    path = dump_loaded_modules_to_txt()
    if path:
        output(f"Modulos volcados en: {path}")
    else:
        output("Error al volcar los modulos. Revisa la consola/salida.")