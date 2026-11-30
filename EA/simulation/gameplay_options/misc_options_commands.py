import servicesimport sims4from event_testing.game_option_tests import TestableGameOptionsfrom event_testing.test_events import TestEventfrom sims4.common import Packlogger = sims4.log.Logger('MiscOptionsCommands')
@sims4.commands.Command('misc_options.restrict_npc_werewolves', pack=Pack.GP12, command_type=sims4.commands.CommandType.Live)
def restrict_npc_werewolves(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_restrict_npc_werewolves(enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.RESTRICT_NPC_WEREWOLVES,))
    return True

@sims4.commands.Command('misc_options.restrict_npc_fairies', pack=Pack.EP19, command_type=sims4.commands.CommandType.Live)
def restrict_npc_fairies(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_restrict_npc_fairies(enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.RESTRICT_NPC_FAIRIES,))
    return True

@sims4.commands.Command('misc_options.self_discovery_enabled', pack=Pack.EP13, command_type=sims4.commands.CommandType.Live)
def self_discovery_enabled(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_self_discovery_enabled(enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.SELF_DISCOVERY_ENABLED,))
    return True

@sims4.commands.Command('misc_options.automatic_death_inventory_handling_enabled', command_type=sims4.commands.CommandType.Live)
def automatic_death_inventory_handling_enabled(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_automatic_death_inventory_handling_enabled(enabled)
    return True

@sims4.commands.Command('misc_options.heirloom_objects_enabled', pack=Pack.EP17, command_type=sims4.commands.CommandType.Live)
def heirloom_objects_enabled(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_heirloom_objects_enabled(enabled)
    return True

@sims4.commands.Command('burglar.set_burglar_enabled', command_type=sims4.commands.CommandType.Live)
def set_burglar_enabled(enabled:bool=True, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_burglar_enabled(enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.BURGLAR_ENABLED,))
    return True

@sims4.commands.Command('misc_options.guidance_auto_enabled', command_type=sims4.commands.CommandType.Live)
def set_guidance_auto_enabled(enabled:bool=True, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_guidance_auto_enabled(enabled)
    tutorial_service = services.get_tutorial_service()
    if tutorial_service is None:
        return False
    tutorial_service.set_guidance_auto_enabled(enabled)
    return True

@sims4.commands.Command('misc_options.set_balance_system_enabled', pack=Pack.EP19, command_type=sims4.commands.CommandType.Live)
def set_balance_system_enabled(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_balance_system_enabled(enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.BALANCE_SYSTEM_ENABLED,))
    return True

@sims4.commands.Command('misc_options.set_ailments_enabled', pack=Pack.EP19, command_type=sims4.commands.CommandType.Live)
def set_ailments_enabled(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_ailments_enabled(enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.AILMENTS_ENABLED,))
    return True

@sims4.commands.Command('autonomy.set_autonomy_infants_caregiver_disabled', command_type=sims4.commands.CommandType.Live)
def set_autonomy_infants_caregiver_disabled(enabled:bool=False, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_autonomy_infants_caregiver_disabled(enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.AUTONOMY_INFANTS_CAREGIVER_DISABLED,))
    return True

@sims4.commands.Command('misc_options.sync_festival_notification_option', command_type=sims4.commands.CommandType.Live)
def festival_notification_options_sync_blacklist(disabled_option_key:int, is_checkbox_enabled:bool, _connection=None):
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        logger.error('Misc service is not available.')
        return False
    misc_options_service.sync_festival_notification_option(disabled_option_key, is_checkbox_enabled)
    return True

@sims4.commands.Command('misc_options.set_autosave_sim_time_frequency', command_type=sims4.commands.CommandType.Live)
def set_autosave_sim_time_frequency(value:int=0, _connection=None) -> bool:
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        sims4.commands.output('Misc options service not found.', _connection)
        return False
    if misc_options_service.autosave_sim_time_frequency == value:
        return True
    misc_options_service.set_autosave_sim_time_frequency(value)
    autosave_service = services.get_autosave_service()
    if autosave_service is not None:
        autosave_service.refresh_sim_time_autosave_from_options()
    sims4.commands.output('Autosave sim-time frequency set to {}.'.format(value), _connection)
    return True

@sims4.commands.Command('misc_options.set_save_reminder_frequency', command_type=sims4.commands.CommandType.Live)
def set_save_reminder_frequency(value:int=0, _connection=None) -> bool:
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        sims4.commands.output('Misc options service not found.', _connection)
        return False
    if misc_options_service.save_reminder_frequency == value:
        return True
    misc_options_service.set_save_reminder_frequency(value)
    autosave_service = services.get_autosave_service()
    if autosave_service is not None:
        autosave_service.refresh_save_reminder_from_options()
    sims4.commands.output('Save reminder frequency set to {}.'.format(value), _connection)
    return True

@sims4.commands.Command('misc_options.autosave_status', command_type=sims4.commands.CommandType.Live)
def autosave_status(_connection=None) -> bool:
    autosave_service = services.get_autosave_service()
    if autosave_service is None:
        sims4.commands.output('Autosave service not found.', _connection)
        return False
    sims4.commands.output('sim_time_frequency={} reminder_frequency={} waiting_for_unlock={}'.format(autosave_service._get_autosave_sim_time_frequency(), autosave_service._get_save_reminder_frequency(), autosave_service._autosave_waiting_for_unlock), _connection)
    sims4.commands.output('real_time_handle={} sim_time_handle={} reminder_handle={}'.format(autosave_service._real_time_autosave_alarm_handle is not None, autosave_service._sim_time_autosave_alarm_handle is not None, autosave_service._tns_alarm_handle is not None), _connection)
    return True

@sims4.commands.Command('misc_options.autosave_request_now', command_type=sims4.commands.CommandType.DebugOnly)
def autosave_request_now(_connection=None) -> bool:
    autosave_service = services.get_autosave_service()
    if autosave_service is None:
        sims4.commands.output('Autosave service not found.', _connection)
        return False
    autosave_service._request_autosave()
    sims4.commands.output('Autosave request sent.', _connection)
    return True

@sims4.commands.Command('misc_options.autosave_fire_sim_time_alarm', command_type=sims4.commands.CommandType.DebugOnly)
def autosave_fire_sim_time_alarm(_connection=None) -> bool:
    autosave_service = services.get_autosave_service()
    if autosave_service is None:
        sims4.commands.output('Autosave service not found.', _connection)
        return False
    autosave_service._sim_time_autosave_alarm_callback(None)
    sims4.commands.output('Sim-time autosave alarm callback fired.', _connection)
    return True

@sims4.commands.Command('misc_options.autosave_show_reminder', command_type=sims4.commands.CommandType.DebugOnly)
def autosave_show_reminder(_connection=None) -> bool:
    autosave_service = services.get_autosave_service()
    if autosave_service is None:
        sims4.commands.output('Autosave service not found.', _connection)
        return False
    autosave_service._fire_save_reminder_loot()
    sims4.commands.output('Save reminder shown.', _connection)
    return True

@sims4.commands.Command('misc_options.autosave_fire_reminder_alarm', command_type=sims4.commands.CommandType.DebugOnly)
def autosave_fire_reminder_alarm(_connection=None) -> bool:
    autosave_service = services.get_autosave_service()
    if autosave_service is None:
        sims4.commands.output('Autosave service not found.', _connection)
        return False
    autosave_service._save_reminder_alarm_callback(None)
    sims4.commands.output('Save reminder alarm callback fired.', _connection)
    return True

@sims4.commands.Command('misc_options.set_autosave_on_build_buy_exit', command_type=sims4.commands.CommandType.Live)
def set_autosave_on_build_buy_exit(enabled:bool=False, _connection=None) -> bool:
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_autosave_on_build_buy_exit(enabled)
    sims4.commands.output('Autosave on Build/Buy exit set to {}.'.format(enabled), _connection)
    return True

@sims4.commands.Command('misc_options.set_autosave_on_travel', command_type=sims4.commands.CommandType.Live)
def set_autosave_on_travel(enabled:bool=True, _connection=None) -> bool:
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    misc_options_service.set_autosave_on_travel(enabled)
    sims4.commands.output('Autosave on travel set to {}.'.format(enabled), _connection)
    return True

@sims4.commands.Command('misc_options.set_autosave_real_time_frequency', command_type=sims4.commands.CommandType.Live)
def set_autosave_real_time_frequency(value:int=1, _connection=None) -> bool:
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        return False
    if misc_options_service.autosave_real_time_frequency == value:
        return True
    misc_options_service.set_autosave_real_time_frequency(value)
    autosave_service = services.get_autosave_service()
    if autosave_service is not None:
        autosave_service.refresh_real_time_autosave_from_options()
    sims4.commands.output('Autosave real-time frequency set to {}.'.format(value), _connection)
    return True

@sims4.commands.Command('misc_options.set_weight_changes', command_type=sims4.commands.CommandType.Live)
def set_weight_changes(changes_enabled:bool=True, _connection=None) -> bool:
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        sims4.commands.output('Misc options service not found.', _connection)
        return False
    misc_options_service.refresh_weight_changes_for_all_sims(changes_enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.WEIGHT_CHANGES_ENABLED,))
    return True

@sims4.commands.Command('misc_options.set_muscles_changes', command_type=sims4.commands.CommandType.Live)
def set_muscles_changes(changes_enabled:bool=True, _connection=None) -> bool:
    misc_options_service = services.misc_options_service()
    if misc_options_service is None:
        sims4.commands.output('Misc options service not found.', _connection)
        return False
    misc_options_service.refresh_muscles_changes_for_all_sims(changes_enabled)
    services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(TestableGameOptions.MUSCLES_CHANGES_ENABLED,))
    return True
