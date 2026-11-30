import sims4.telemetryimport telemetry_helperTELEMETRY_GROUP_OBJECT_DEBUG = 'ODEB'TELEMETRY_HOOK_EXIT_CARRY_POSTURE = 'CECP'TELEMETRY_HOOK_SETUP_TRANSITION = 'SUTN'TELEMETRY_HOOK_MAYBE_TRANSITION = 'MDTN'TELEMETRY_HOOK_SEND_TO_INVENTORY = 'SINV'TELEMETRY_FIELD_INTERACTION_ID = 'intr'TELEMETRY_FIELD_TARGET_ID = 'tgid'TELEMETRY_FIELD_TARGET_PARENT = 'tgpa'TELEMETRY_FIELD_TARGET_MANAGER = 'tgmn'TELEMETRY_FIELD_BODY_POSTURE = 'post'TELEMETRY_FIELD_OLD_CARRY_POSTURE = 'odcp'TELEMETRY_FIELD_NEW_CARRY_POSTURE = 'nwcp'TELEMETRY_FIELD_EXITED_CARRY = 'exca'TELEMETRY_FIELD_USE_POSTURE_ANIMS = 'upan'TELEMETRY_FIELD_FAILURE_REASON = 'fail'TELEMETRY_FIELD_IS_NPC = 'inpc'object_debug_writer = sims4.telemetry.TelemetryWriter(TELEMETRY_GROUP_OBJECT_DEBUG)
def report_telemetry(hook_type, sim, target, interaction, old_carry_posture=None, new_carry_posture=None, exited_carry=None, use_posture_animations=None, failure_reason=None) -> None:
    if sim is None or target is None or not target.send_debug_telemetry:
        return
    with telemetry_helper.begin_hook(object_debug_writer, hook_type, sim=sim, valid_for_npc=True) as hook:
        hook.write_bool(TELEMETRY_FIELD_IS_NPC, sim.sim_info.is_npc)
        hook.write_int(TELEMETRY_FIELD_INTERACTION_ID, interaction.guid64)
        hook.write_string(TELEMETRY_FIELD_BODY_POSTURE, str(sim.posture))
        hook.write_int(TELEMETRY_FIELD_TARGET_ID, target.guid64)
        hook.write_int(TELEMETRY_FIELD_TARGET_PARENT, target.parent.id if target.parent is not None else 0)
        hook.write_string(TELEMETRY_FIELD_TARGET_MANAGER, type(target.manager).__name__ if target.manager is not None else 'None')
        if old_carry_posture is not None:
            hook.write_string(TELEMETRY_FIELD_OLD_CARRY_POSTURE, str(old_carry_posture))
        if new_carry_posture is None:
            new_carry_posture = sim.posture_state.get_carry_posture(target)
        if new_carry_posture is not None:
            hook.write_string(TELEMETRY_FIELD_NEW_CARRY_POSTURE, str(new_carry_posture))
        if exited_carry is not None:
            hook.write_bool(TELEMETRY_FIELD_EXITED_CARRY, exited_carry)
        if use_posture_animations is not None:
            hook.write_bool(TELEMETRY_FIELD_USE_POSTURE_ANIMS, use_posture_animations)
        if failure_reason is not None:
            hook.write_string(TELEMETRY_FIELD_FAILURE_REASON, failure_reason)
