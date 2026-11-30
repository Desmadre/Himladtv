import festival_notificationimport servicesimport sims4from festival_notification.festival_notification_options_tuning import FestivalNotificationOptionKeyfrom sims4 import logfrom event_testing.results import TestResultfrom event_testing.test_base import BaseTestfrom event_testing.test_events import TestEventfrom sims4.tuning.tunable import HasTunableSingletonFactory, AutoFactoryInit, TunableEnumEntrylogger = sims4.log.Logger('FestivalNotificationTests', default_owner='pmatuck')
class FestivalNotificationOptionsTest(HasTunableSingletonFactory, AutoFactoryInit, BaseTest):
    FACTORY_TUNABLES = {'option_key': TunableEnumEntry(description='\n                Festival Notification Option key to test. Must match the Festival Notification Tuning option key.\n                This option_key is part of a blacklist. The test will fail if the key is present on the list;\n                otherwise, the case will succeed.\n                ', tunable_type=FestivalNotificationOptionKey, default=FestivalNotificationOptionKey.INVALID, invalid_enums=(FestivalNotificationOptionKey.INVALID,))}

    def get_expected_args(self):
        return {}

    def get_test_events_to_register(self):
        return (TestEvent.TestedGameOptionChanged,)

    def get_custom_event_registration_keys(self):
        return ((TestEvent.TestedGameOptionChanged, self.option_key),)

    def __call__(self):
        misc_service = services.misc_options_service()
        if misc_service is None:
            return TestResult(False, 'Misc Service is unavailable.', tooltip=self.tooltip)
        value = misc_service.is_festival_notification_enabled(self.option_key)
        if value is None:
            return TestResult(False, 'Festival Notification option {} is unknown.', self.option_key, tooltip=self.tooltip)
        if not value:
            return TestResult(False, 'Festival Notification option {} is disabled.', self.option_key, tooltip=self.tooltip)
        return TestResult.TRUE
