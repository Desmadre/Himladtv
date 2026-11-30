import sims4.commandsimport sims4.log as logimport servicesfrom server_commands.argument_helpers import OptionalSimInfoParam, get_optional_target
@sims4.commands.Command('htv.RemoveFromFamily', command_type=sims4.commands.CommandType.Live)
def remove_from_family(opt_sim:OptionalSimInfoParam=None, _connection=None):
    sim_info = get_optional_target(opt_sim, target_type=OptionalSimInfoParam, _connection=_connection)
    if sim_info is not None:
        original_household = sim_info.household
        if original_household is not None and original_household.household_size > 1:
            original_household.remove_sim_info(sim_info)
            sim_info.transfer_to_hidden_household()
            client = services.client_manager().get(_connection)
            if original_household is services.active_household():
                client.remove_selectable_sim_info(sim_info)
            if sim_info.sim_id == client.active_sim.sim_id:
                client.set_next_sim()
            log.info('SimInfo', 'Removing Sim from family: Success')
            return True
    log.info('SimInfo', 'Removing Sim from family: Failure')
    return False
