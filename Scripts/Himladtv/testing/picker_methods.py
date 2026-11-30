import inspect
from interactions.base.picker_interaction import PickerSuperInteraction
from sims4.commands import Command, CommandType, cheat_output
from Scripts.Himladtv.logger import ModLogger

# Cambio de instancia Gloobal a Local
logger = ModLogger()

@Command("htv.debug.picker_methods", command_type=CommandType.Live)
def htv_debug_picker_methods(_connection=None):
    matches = []
    for name, _ in inspect.getmembers(PickerSuperInteraction):
        low = name.lower()
        if any(k in low for k in ("picker", "choice", "selected", "dialog", "result")):
            matches.append(name)

    msg = "Métodos relacionados con picker: {}".format(", ".join(matches))
    logger.log(msg, source="htv_debug_picker_methods")
    cheat_output(msg, _connection)