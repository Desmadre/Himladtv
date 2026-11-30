import servicesimport sims4.resourcesfrom sims4.tuning.tunable import TunableReference
class PhysiqueChangeTuning:
    WEIGHT_CHANGE_DISABLED_TRAIT = TunableReference(description='\n        Hidden trait that owns the weight-change blocking buff.\n        Blocks additive FAT commodity changes.\n        ', manager=services.get_instance_manager(sims4.resources.Types.TRAIT), pack_safe=True)
    MUSCLES_CHANGE_DISABLED_TRAIT = TunableReference(description='\n        Hidden trait that owns the muscle-change blocking buff.\n        Blocks additive FIT commodity changes.\n        ', manager=services.get_instance_manager(sims4.resources.Types.TRAIT), pack_safe=True)
