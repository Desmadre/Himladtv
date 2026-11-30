import sims4import sims4.commandsimport services
@sims4.commands.Command('sw.move.pi', command_type=sims4.commands.CommandType.Live)
def HimladTV_MovePersonalInventoryToHouseholdInventory(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    client = services.client_manager().get(_connection)
    sim = client.active_sim
    info = sim.sim_info
    value = info.inventory_value()
    sim.inventory_component.push_items_to_household_inventory()
    output('Inventory moved to household inventory for {} {} with the value of {}'.format(info.first_name, info.last_name, value))
