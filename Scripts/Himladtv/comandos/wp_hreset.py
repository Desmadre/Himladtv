import osimport sims4import sims4.commandsimport servicesfrom objects.object_enums import ResetReasonWipeFolderExport = os.path.expanduser(os.path.join('~', 'Documents', 'Electronic Arts', 'Los Sims 4', 'Mods', 'Wipeexpress')) + os.sep + 'log' + os.sepWipeexpress_Log_Active_Sim = WipeFolderExport + 'Wipeexpress_Reset_Active_Sim.log'
def Wipeexpress_File_Serialization_A(filename, data):
    WpF = open(filename, 'a')
    WpF.write(data)
    WpF.close()

@sims4.commands.Command('wp.hreset', command_type=sims4.commands.CommandType.Live)
def Wipeexpress_Reset_Active_Household(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    client = services.client_manager().get(_connection)
    sim = client.active_sim
    info = sim.sim_info
    Wipeexpress_Reset = 'Command Type: wp.hreset\n'
    for sim_id in info.household.get_sims_at_home():
        obj_sim = services.object_manager().get(sim_id)
        if obj_sim is not None:
            Wipeexpress_Reset = Wipeexpress_Reset + 'Sim_Id: {}  Name: {} {}\n'.format(obj_sim.sim_id, obj_sim.first_name, obj_sim.last_name)
            obj_sim.reset(ResetReason.RESET_EXPECTED, None, 'wp.hreset')
            output('{} {}, Restablecimiento Ok!'.format(obj_sim.first_name, obj_sim.last_name))
    Wipeexpress_Reset = Wipeexpress_Reset + '\n'
    Wipeexpress_File_Serialization_A(Wipeexpress_Log_Active_Sim, Wipeexpress_Reset)
    return True
