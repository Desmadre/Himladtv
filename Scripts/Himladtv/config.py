import os

class HimladTVBaseConfig:
    """Configuración base del mod Himladtv."""

    MODS_BASE_FOLDER = os.path.join(
        os.path.expanduser("~"),
        "Documents",
        "Electronic Arts",
        "Los Sims 4",
        "Mods",
    )
    MOD_BASE_FOLDER = os.path.join(MODS_BASE_FOLDER, "Himladtv") + os.sep
    MOD_LOG_FOLDER = MOD_BASE_FOLDER + os.path.join(MODS_BASE_FOLDER, "logs") + os.sep

    @classmethod
    def get_mod_folder(cls):
        """Devuelve la ruta base de la carpeta del mod."""
        return cls.MOD_BASE_FOLDER

    @classmethod
    def get_path(cls, *parts):
        """Construye una ruta segura dentro de MOD_BASE_FOLDER."""
        return os.path.join(cls.MOD_BASE_FOLDER, *parts)

    @classmethod
    def get_log_folder(cls):
        """ Construye la ruta base de la carpeta para los Logs """
        return cls.MOD_LOG_FOLDER
