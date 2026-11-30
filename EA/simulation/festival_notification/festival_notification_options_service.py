import servicesfrom event_testing.test_events import TestEventfrom sims4.service_manager import Service
class FestivalNotificationOptionsService(Service):

    def __init__(self):
        self._disabled_option_keys = set()

    def load_options(self, options_proto):
        blacklist = options_proto.festival_notification_blacklist
        if blacklist:
            self._disabled_option_keys = set(blacklist.disabled_option_keys)

    def is_notification_enabled(self, option_key):
        if not option_key:
            return
        return option_key not in self._disabled_option_keys

    def get_disabled_option_keys(self):
        return tuple(self._disabled_option_keys)

    def sync_option(self, option_key:str, enabled:bool):
        if not option_key:
            return
        changed = False
        if enabled:
            if option_key in self._disabled_option_keys:
                self._disabled_option_keys.remove(option_key)
                changed = True
        elif option_key not in self._disabled_option_keys:
            self._disabled_option_keys.add(option_key)
            changed = True
        if changed:
            services.get_event_manager().process_event(TestEvent.TestedGameOptionChanged, custom_keys=(option_key,))
