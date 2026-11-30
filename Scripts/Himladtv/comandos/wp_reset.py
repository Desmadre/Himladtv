import os
import sims4
import sys
from sims4.reload import reload_module
from sims4.commands import Command, CommandType, CheatOutput
import services
from objects.object_enums import ResetReason
from Scripts.Himladtv.config.config import HimladTVBaseConfig


WipeFileExport = HimladTVBaseConfig.get_log_folder()
Wipeexpress_Log_Active_Sim = WipeFileExport + 'Wipeexpress_Reset_Active_Sim.log'

def Wipeexpress_File_Serialization_A(filename, data):
    WpF = open(filename, 'a')
    WpF.write(data)
    WpF.close()


@sims4.commands.Command('wp.reset', command_type=CommandType.Live)
def Wipeexpress_Reset_Active_Sim(_connection=None):
    output = CheatOutput(_connection)
    client = services.client_manager().get(_connection)
    sim = client.active_sim
    Wipeexpress_Reset = 'Command Type: wp.reset\n'
    Wipeexpress_Reset = Wipeexpress_Reset + 'Sim_Id: {}  Name: {} {}\n\n'.format(sim.sim_id, sim.first_name, sim.last_name)
    Wipeexpress_File_Serialization_A(Wipeexpress_Log_Active_Sim, Wipeexpress_Reset)
    sim.reset(ResetReason.RESET_EXPECTED, None, 'wp.reset')
    output('{} {}, Restablecimiento Ok!'.format(sim.first_name, sim.last_name))


@sims4.commands.Command('wp.reload', command_type=CommandType.Live)
def Wipeexpress_Reload_Active_Sim(_connection=None):
    output = CheatOutput(_connection)
    m = sys.modules
    f = WipeFileExport + 'Modulos.txt'
    r = '{}'.format(m)
    Wipeexpress_File_Serialization_A(f, r)
    output('Realizado Ok...')

