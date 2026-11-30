import servicesfrom event_testing.test_events import TestEventfrom gameplay_options.autosave_options import SaveReminderFrequencyfrom sims4.service_manager import Service
class MiscOptionsService(Service):

    def __init__(self) -> None:
        self._restrict_npc_werewolves = False
        self._self_discovery_enabled = True
        self._automatic_death_inventory_handling_enabled = True
        self._heirloom_objects_enabled = True
        self._burglar_enabled = True
        self._cheat_sheet_enabled = False
        self._guidance_auto_enabled = True
        self._restrict_npc_fairies = False
        self._balance_system_enabled = True
        self._ailments_enabled = True
        self._autonomy_infants_caregiver_disabled = False
        self._festivals_disabled_option_keys = set()
        self._autosave_real_time_frequency = 0
        self._autosave_sim_time_frequency = 0
        self._save_reminder_frequency = SaveReminderFrequency.EXTRA_EXTRA_LONG
        self._autosave_on_build_buy_exit = False
        self._autosave_on_travel = True
        self._weight_changes_enabled = True
        self._muscles_changes_enabled = True

    def save_options(self, options_proto) -> None:
        options_proto.restrict_npc_werewolves = self._restrict_npc_werewolves
        options_proto.self_discovery_enabled = self._self_discovery_enabled
        options_proto.automatic_death_inventory_handling_enabled = self._automatic_death_inventory_handling_enabled
        options_proto.heirloom_objects_enabled = self._heirloom_objects_enabled
        options_proto.burglar_enabled = self._burglar_enabled
        options_proto.cheat_sheet_enabled = self._cheat_sheet_enabled
        try:
            if options_proto.guidance_auto_enabled is not None:
                options_proto.guidance_auto_enabled = self._guidance_auto_enabled
        except:
            options_proto.guidance_auto_enabled = False
        options_proto.restrict_npc_fairies = self._restrict_npc_fairies
        options_proto.balance_system_enabled = self._balance_system_enabled
        options_proto.ailments_enabled = self._ailments_enabled
        options_proto.autosave_real_time_frequency = self._autosave_real_time_frequency
        options_proto.autosave_sim_time_frequency = self._autosave_sim_time_frequency
        options_proto.save_reminder_frequency = self._save_reminder_frequency
        options_proto.autosave_on_build_buy_exit = self._autosave_on_build_buy_exit
        options_proto.autosave_on_travel = self._autosave_on_travel
        if options_proto.HasField('autonomy_infants_caregiver_disabled'):
            options_proto.autonomy_infants_caregiver_disabled = self._autonomy_infants_caregiver_disabled
        options_proto.weight_changes_enabled = self._weight_changes_enabled
        options_proto.muscles_changes_enabled = self._muscles_changes_enabled

    def load_options(self, options_proto) -> None:
        self._restrict_npc_werewolves = options_proto.restrict_npc_werewolves
        self._self_discovery_enabled = options_proto.self_discovery_enabled
        self._automatic_death_inventory_handling_enabled = options_proto.automatic_death_inventory_handling_enabled
        self._heirloom_objects_enabled = options_proto.heirloom_objects_enabled
        self._burglar_enabled = options_proto.burglar_enabled
        self._cheat_sheet_enabled = options_proto.cheat_sheet_enabled
        self._restrict_npc_fairies = options_proto.restrict_npc_fairies
        self._balance_system_enabled = options_proto.balance_system_enabled
        self._ailments_enabled = options_proto.ailments_enabled
        if options_proto.HasField('autosave_real_time_frequency'):
            self._autosave_real_time_frequency = options_proto.autosave_real_time_frequency
        else:
            self._autosave_real_time_frequency = 1 if options_proto.autosave_real_time_enabled else 0
        self._autosave_sim_time_frequency = options_proto.autosave_sim_time_frequency
        self._save_reminder_frequency = options_proto.save_reminder_frequency
        self._autosave_on_build_buy_exit = options_proto.autosave_on_build_buy_exit
        self._autosave_on_travel = options_proto.autosave_on_travel
        if options_proto.HasField('autonomy_infants_caregiver_disabled'):
            self._autonomy_infants_caregiver_disabled = options_proto.autonomy_infants_caregiver_disabled
        if options_proto.HasField('festival_notification_blacklist'):
            blacklist = options_proto.festival_notification_blacklist
            self._festivals_disabled_option_keys = set(blacklist.disabled_option_keys)
        try:
            if options_proto.guidance_auto_enabled is not None:
                self._guidance_auto_enabled = options_proto.guidance_auto_enabled
        except:
            self._guidance_auto_enabled = False
        if options_proto.HasField('weight_changes_enabled'):
            self.init_weight_changes(options_proto.weight_changes_enabled)
        if options_proto.HasField('muscles_changes_enabled'):
            self.init_muscles_changes(options_proto.muscles_changes_enabled)

    @property
    def restrict_npc_werewolves(self) -> bool:
        return self._restrict_npc_werewolves

    def set_restrict_npc_werewolves(self, enabled:bool) -> None:
        self._restrict_npc_werewolves = enabled

    @property
    def restrict_npc_fairies(self) -> bool:
        return self._restrict_npc_fairies

    def set_restrict_npc_fairies(self, enabled:bool) -> None:
        self._restrict_npc_fairies = enabled

    @property
    def self_discovery_enabled(self) -> bool:
        return self._self_discovery_enabled

    def set_self_discovery_enabled(self, enabled:bool) -> None:
        self._self_discovery_enabled = enabled

    @property
    def automatic_death_inventory_handling_enabled(self) -> bool:
        return self._automatic_death_inventory_handling_enabled

    def set_automatic_death_inventory_handling_enabled(self, enabled:bool) -> None:
        self._automatic_death_inventory_handling_enabled = enabled

    @property
    def heirloom_objects_enabled(self) -> bool:
        return self._heirloom_objects_enabled

    def set_heirloom_objects_enabled(self, enabled:bool) -> None:
        self._heirloom_objects_enabled = enabled

    def set_burglar_enabled(self, enabled:bool) -> None:
        self._burglar_enabled = enabled

    def cheat_sheet_enabled(self) -> bool:
        return self._cheat_sheet_enabled

    def set_cheat_sheet_enabled(self, enabled:bool):
        self._cheat_sheet_enabled = enabled

    def guidance_auto_enabled(self) -> bool:
        return self._guidance_auto_enabled

    def set_guidance_auto_enabled(self, enabled:bool):
        self._guidance_auto_enabled = enabled

    @property
    def balance_system_enabled(self) -> bool:
        return self._balance_system_enabled

    def set_balance_system_enabled(self, enabled:bool) -> None:
        self._balance_system_enabled = enabled

    @property
    def ailments_enabled(self) -> bool:
        return self._ailments_enabled

    def set_ailments_enabled(self, enabled:bool) -> None:
        self._ailments_enabled = enabled

    @property
    def autonomy_infants_caregiver_disabled(self) -> bool:
        return self._autonomy_infants_caregiver_disabled

    def set_autonomy_infants_caregiver_disabled(self, enabled:bool) -> None:
        self._autonomy_infants_caregiver_disabled = enabled

    def is_festival_notification_enabled(self, option_key):
        if not option_key:
            return
        return option_key not in self._festivals_disabled_option_keys

    def sync_festival_notification_option(self, option_key:str, enabled:bool):
        if not option_key:
            return
        changed = False
        if enabled:
            if option_key in self._festivals_disabled_option_keys:
                self._festivals_disabled_option_keys.remove(option_key)
                changed = True
        elif option_key not in self._festivals_disabled_option_keys:
            self._festivals_disabled_option_keys.add(option_key)
            changed = True
        if changed:
            services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(option_key,))

    @property
    def autosave_real_time_frequency(self) -> int:
        return self._autosave_real_time_frequency

    def set_autosave_real_time_frequency(self, value:int) -> None:
        self._autosave_real_time_frequency = value

    @property
    def autosave_sim_time_frequency(self) -> int:
        return self._autosave_sim_time_frequency

    def set_autosave_sim_time_frequency(self, value:int) -> None:
        self._autosave_sim_time_frequency = value

    @property
    def save_reminder_frequency(self) -> int:
        return self._save_reminder_frequency

    def set_save_reminder_frequency(self, value:int) -> None:
        self._save_reminder_frequency = value

    @property
    def autosave_on_build_buy_exit(self) -> bool:
        return self._autosave_on_build_buy_exit

    def set_autosave_on_build_buy_exit(self, enabled:bool) -> None:
        self._autosave_on_build_buy_exit = enabled

    @property
    def autosave_on_travel(self) -> bool:
        return self._autosave_on_travel

    def set_autosave_on_travel(self, enabled:bool) -> None:
        self._autosave_on_travel = enabled

    @property
    def is_weight_changes_enabled(self):
        return self._weight_changes_enabled

    def init_weight_changes(self, changes_enabled:bool) -> None:
        self._weight_changes_enabled = changes_enabled
        sim_info_manager = services.sim_info_manager()
        if sim_info_manager is None:
            return
        for sim_info in sim_info_manager.get_all():
            sim_info.set_can_weight_change(self.is_weight_changes_enabled)

    @property
    def is_muscles_changes_enabled(self):
        return self._muscles_changes_enabled

    def init_muscles_changes(self, changes_enabled:bool) -> None:
        self._muscles_changes_enabled = changes_enabled
        sim_info_manager = services.sim_info_manager()
        if sim_info_manager is None:
            return
        for sim_info in sim_info_manager.get_all():
            sim_info.set_can_muscles_change(self.is_muscles_changes_enabled)

    def refresh_weight_changes_for_all_sims(self, changes_enabled:bool) -> None:
        self._weight_changes_enabled = changes_enabled
        sim_info_manager = services.sim_info_manager()
        if sim_info_manager is None:
            return
        for sim_info in sim_info_manager.get_all():
            sim_info.set_can_weight_change(self.is_weight_changes_enabled)
            sim_info.refresh_weight_changes()

    def refresh_muscles_changes_for_all_sims(self, changes_enabled:bool) -> None:
        self._muscles_changes_enabled = changes_enabled
        sim_info_manager = services.sim_info_manager()
        if sim_info_manager is None:
            return
        for sim_info in sim_info_manager.get_all():
            sim_info.set_can_muscles_change(self.is_muscles_changes_enabled)
            sim_info.refresh_muscles_changes()
