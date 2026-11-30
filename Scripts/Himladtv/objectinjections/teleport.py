from functools import wraps
import services
import sims4.resources
from sims4.tuning.instance_manager import InstanceManager
from sims4.resources import Types
from event_testing.objective_tuning import Objective
from sims.sim_info_manager import SimInfoManager
from sims4.tuning.instances import HashedTunedInstanceMetaclass
import sims4.log
import sims4.tuning.tunable

def inject(target_function, new_function):
    @wraps(target_function)
    def _inject(*args, **kwargs):
        return new_function(target_function, *args, **kwargs)
    return _inject

def inject_to(target_object, target_function_name):
    def _inject_to(new_function):
        target_function = getattr(target_object, target_function_name)
        setattr(target_object, target_function_name, inject(target_function, new_function))
        return new_function
    return _inject_to



HimladTV_334277_ObjectIds_1 = (10244575284582599705,11272920305104512139,16091330027917402623,15627776876792492107,)

HimladTV_334277_InteractionIds_1 = (
    9631597962905444347,
    14878579636981367077,
    13409352754530090592,
    13516282535234238690,
    15811782494067894036,
    17446090059038202981,
    15305667808580892196,
    15074446902229575692,
    11367251289687225784,
    13891725124949279444,
)

@inject_to(InstanceManager, 'load_data_into_class_instances')
def HimladTV_334277_AddSuperAffordances_1(original, self, packs_to_load=None):
    original(self, packs_to_load)
    if self.TYPE == Types.OBJECT:
        affordance_manager = services.affordance_manager()
        sa_list = []
        for sa_id in HimladTV_334277_InteractionIds_1:
            key = sims4.resources.get_resource_key(sa_id, Types.INTERACTION)
            sa_tuning = affordance_manager.get(key)
            if not sa_tuning is None:
                sa_list.append(sa_tuning)
        sa_tuple = tuple(sa_list)
        for obj_id in HimladTV_334277_ObjectIds_1:
            key = sims4.resources.get_resource_key(obj_id, Types.OBJECT)
            obj_tuning = self._tuned_classes.get(key)
            if not obj_tuning is None:
                obj_tuning._super_affordances = obj_tuning._super_affordances + sa_tuple

