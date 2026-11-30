import sims4.commandsimport servicesfrom protocolbuffers import Consts_pb2
@sims4.commands.Command('sw.clean.pi', command_type=sims4.commands.CommandType.Live)
def HimladTV_CleanPersonalInventory(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    client = services.client_manager().get(_connection)
    sim = client.active_sim
    info = sim.sim_info
    value = info.inventory_value()
    sim.family_funds.add(value, Consts_pb2.TELEMETRY_MONEY_CAREER, sim)
    sim.inventory_component.purge_inventory()
    output('Inventory clean for {} {} with the value of {}'.format(info.first_name, info.last_name, value))
