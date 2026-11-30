import sims4
import services
import build_buy

from sims.sim_info import SimInfo
from objects.household_inventory_management import SendToInventory

@sims4.commands.Command('mc.move.householdinventory', command_type=sims4.commands.CommandType.Live)
def mc_move_household_inventory(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    output("Moving the contents of the household inventory to your Sim's inventory")
    sim = services.get_active_sim()
    household = services.active_household()
    object_ids = build_buy.get_object_ids_in_household_inventory(household.id)
    inventory_objects = []
    for object_id in object_ids:
        obj = build_buy.get_object_in_household_inventory(object_id, household.id)
        inventory_objects.append(obj)
    for obj in inventory_objects:
        sim.inventory_component.add_from_load(obj)
    output('All done!')

