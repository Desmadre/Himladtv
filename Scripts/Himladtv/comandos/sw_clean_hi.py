import sims4.commandsimport servicesimport build_buy
@sims4.commands.Command('sw.clean.hi', command_type=sims4.commands.CommandType.Live)
def HimladTV_CleanHouseholdInventory(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    client = services.client_manager().get(_connection)
    sim = client.active_sim
    info = sim.sim_info
    householdid = info.household_id
    household = services.household_manager().get(householdid)
    household_msg = build_buy.get_object_ids_in_household_inventory(householdid)
    for object in household_msg:
        if build_buy.object_exists_in_household_inventory(object, householdid):
            build_buy.remove_object_from_household_inventory(object, household)
    output('Objects have been sold. This command requires the household object list to be saved to your game. If your items were not sold please save the game and then try again.')
