from autonomy.autonomy_preference import ObjectPreferenceTagfrom interactions import ParticipantType, ParticipantTypeSinglefrom objects.components.stored_object_info_tuning import _ObjectGeneratorFromStoredObjectComponentfrom objects.gardening.gardening_object_generator import _ObjectGeneratorFromGardeningfrom sims4.tuning.tunable import HasTunableSingletonFactory, AutoFactoryInit, TunableEnumEntry, TunableFactory, TunableVariant, Tunable, TunableReference, TunableSet, OptionalTunable, TunableRangeimport servicesimport sims4
class _ObjectGeneratorFromParticipant(HasTunableSingletonFactory, AutoFactoryInit):

    @TunableFactory.factory_option
    def participant_type_data(*, participant_type, participant_default):
        return {'participant': TunableEnumEntry(description='\n                The participant determining which objects are to be generated.\n                ', tunable_type=participant_type, default=participant_default), 'in_slot': TunableVariant(description='\n                slots of the participant object from which the target objects should be pulled.\n                ', by_name=Tunable(description='\n                    The exact name of a slot on the parent object in which the object should be.  \n                    ', tunable_type=str, default='_ctnm_'), by_reference=TunableReference(description='\n                    A particular slot type in which the object should be.\n                    ', manager=services.get_instance_manager(sims4.resources.Types.SLOT_TYPE)), by_set_of_references=TunableSet(description='\n                    A set of references that the objects should be in.\n                    ', tunable=TunableReference(manager=services.get_instance_manager(sims4.resources.Types.SLOT_TYPE))), locked_args={'use_participant': None}, default='use_participant')}

    def get_objects(self, resolver, *args, **kwargs):
        participants = resolver.get_participants(self.participant, *args, **kwargs)
        if self.in_slot is None:
            return participants
        slotted_objects = set()
        bone_name_hash = None
        slot_types = None
        if isinstance(self.in_slot, str):
            bone_name_hash = sims4.hash_util.hash32(self.in_slot)
        elif isinstance(self.in_slot, frozenset):
            slot_types = self.in_slot
        else:
            slot_types = {self.in_slot}
        for participant in participants:
            for runtime_slot in participant.get_runtime_slots_gen(slot_types=slot_types, bone_name_hash=bone_name_hash):
                slotted_objects.update(runtime_slot.children)
        return slotted_objects

class TunableObjectGeneratorVariant(TunableVariant):

    def __init__(self, *args, participant_type=ParticipantType, participant_default=ParticipantType.Actor, **kwargs):
        super().__init__(*args, from_participant=_ObjectGeneratorFromParticipant.TunableFactory(participant_type_data={'participant_type': participant_type, 'participant_default': participant_default}), from_gardening=_ObjectGeneratorFromGardening.TunableFactory(), from_stored_object_component=_ObjectGeneratorFromStoredObjectComponent.TunableFactory(), from_object_preference=_ObjectGeneratorFromPreference.TunableFactory(), default='from_participant', **kwargs)

class _ObjectGeneratorFromPreference(HasTunableSingletonFactory, AutoFactoryInit):
    FACTORY_TUNABLES = {'participant': TunableEnumEntry(description='\n                The participant whose preferences to generate from.\n                ', tunable_type=ParticipantTypeSingle, default=ParticipantTypeSingle.Object), 'preference_tag': TunableEnumEntry(description='\n            The preference tag to use.\n            ', tunable_type=ObjectPreferenceTag, default=ObjectPreferenceTag.INVALID), 'object_index': OptionalTunable(description="\n            Optional 1-based index from the preference list. If enabled, returns 1\n            object or sim from the participant's preferences. If not enabled, returns \n            all restricted objects or sims from the participant's preferences. \n            ", tunable=TunableRange(tunable_type=int, minimum=1, default=1))}

    def get_objects(self, resolver, *args, **kwargs):
        participants = resolver.get_participants(self.participant, *args, **kwargs)
        tracker = services.object_preference_tracker()
        sim_info_manager = services.sim_info_manager()
        if sim_info_manager is not None:
            restricted_sims = []
            for participant in participants:
                if self.object_index is None:
                    temp_sims = tracker.get_restricted_sims(participant.id, self.preference_tag)
                    if temp_sims is not None:
                        restricted_sims.extend(temp_sims)
                else:
                    sim = tracker.get_restricted_sim(object_id=participant.id, subroot_index=self.object_index - 1, preference_tag=self.preference_tag)
                    if sim is not None:
                        restricted_sims.append(sim)
                if len(restricted_sims) > 0:
                    return tuple(sim_info_manager.get(sim_id) for sim_id in restricted_sims)
        return ()
