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



HimladTV_334277_ObjectIds_1 = (109791,9247696305968991193,9240929911410305321,)

HimladTV_334277_InteractionIds_1 = (
    13710068544955425440,
    17700693976934467854,
    15236484093940299052,
    16757529197716993445,
    12192518291749613614,
    17939397062699262510,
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

