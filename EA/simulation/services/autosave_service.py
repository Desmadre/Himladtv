from __future__ import annotationsimport alarmsimport build_buyimport clockimport servicesfrom event_testing.resolver import SingleSimResolverfrom gameplay_options.autosave_options import AutoSaveSimTimeTimer, SaveReminderFrequency, AutoSaveRealTimeFrequencyfrom typing import TYPE_CHECKINGfrom ui.ui_dialog_notification import UiDialogNotificationimport sims4.loglogger = sims4.log.Logger('AutoSaveService', default_owner='carlos.nieto')if TYPE_CHECKING:
    from typing import *from sims4.service_manager import Servicefrom sims4.tuning.tunable import TunableEnumEntry, TunableRange, TunablePackSafeReferencefrom date_and_time import TimeSpan, create_date_and_time, create_time_span, sim_ticks_per_weekfrom distributor.ops import GenericProtocolBufferOpfrom distributor.system import Distributorfrom protocolbuffers import DistributorOps_pb2, S4Common_pb2from sims4.math import clamp
class AutosaveService(Service):
    REAL_TIME_AUTOSAVE_SHORT_INTERVAL_MINUTES = TunableRange(description='\n        Interval in real minutes between autosaves when the frequency is set to Short.\n        ', tunable_type=int, default=30, minimum=1)
    REAL_TIME_AUTOSAVE_LONG_INTERVAL_MINUTES = TunableRange(description='\n        Interval in real minutes between autosaves when the frequency is set to Long.\n        ', tunable_type=int, default=60, minimum=1)
    REAL_TIME_AUTOSAVE_EXTRA_LONG_INTERVAL_MINUTES = TunableRange(description='\n        Interval in real minutes between autosaves when the frequency is set to Extra Long.\n        ', tunable_type=int, default=120, minimum=1)
    SAVE_REMINDER_SHORT_INTERVAL_MINUTES = TunableRange(description='\n            Real-world minutes for the short save reminder option.\n            ', tunable_type=int, default=15, minimum=1)
    SAVE_REMINDER_LONG_INTERVAL_MINUTES = TunableRange(description='\n            Real-world minutes for the long save reminder option.\n            ', tunable_type=int, default=30, minimum=1)
    SAVE_REMINDER_EXTRA_LONG_INTERVAL_MINUTES = TunableRange(description='\n                Real-world minutes for the extra long save reminder option.\n                ', tunable_type=int, default=60, minimum=1)
    SAVE_REMINDER_EXTRA_EXTRA_LONG_INTERVAL_MINUTES = TunableRange(description='\n                    Real-world minutes for the extra extra long save reminder option.\n                    ', tunable_type=int, default=120, minimum=1)
    SAVE_REMINDER_LOOT = TunablePackSafeReference(description='\n        Random weighted loot used to determine which save reminder experience to show.\n        ', manager=services.get_instance_manager(sims4.resources.Types.ACTION), class_restrictions=('RandomWeightedLoot',))
    WEEKLY_AUTOSAVE_DAY = 0

    def __init__(self):
        super().__init__()
        self._tns_alarm_handle = None
        self._sim_time_autosave_alarm_handle = None
        self._autosave_waiting_for_unlock = False
        self._real_time_autosave_alarm_handle = None

    def start(self):
        persistence_service = services.get_persistence_service()
        persistence_service.add_manual_save_complete_callback(self._on_manual_save_complete)
        build_buy.register_build_buy_exit_callback(self._on_build_buy_exit)
        self.refresh_from_options()

    def stop(self):
        persistence_service = services.get_persistence_service()
        persistence_service.remove_manual_save_complete_callback(self._on_manual_save_complete)
        build_buy.unregister_build_buy_exit_callback(self._on_build_buy_exit)
        self._clear_all_autosave_alarms()
        self._clear_save_reminder_alarm()

    def refresh_from_options(self):
        logger.info('Refreshing autosave options.')
        self.refresh_autosave_from_options()
        self.refresh_save_reminder_from_options()

    def refresh_autosave_from_options(self):
        self._refresh_autosave_alarms()

    def refresh_sim_time_autosave_from_options(self):
        self._refresh_sim_time_autosave_alarm()

    def refresh_real_time_autosave_from_options(self):
        self._refresh_real_time_autosave_alarm()

    def refresh_save_reminder_from_options(self):
        self._refresh_save_reminder_alarm()

    def load_options(self, options_proto):
        self.refresh_from_options()

    def _add_real_time_autosave_alarm(self):
        frequency = self._get_real_time_autosave_frequency()
        time_span = self._get_real_time_autosave_interval(frequency)
        if time_span is None:
            return
        logger.info('Scheduling real-time autosave. frequency={} delay={}', frequency, time_span)
        self._real_time_autosave_alarm_handle = alarms.add_alarm_real_time(self, time_span, self._real_time_autosave_alarm_callback, cross_zone=True)

    def _clear_all_autosave_alarms(self):
        self._clear_sim_time_autosave_alarm()
        self._clear_real_time_autosave_alarm()
        self._autosave_waiting_for_unlock = False

    def _add_save_reminder_alarm(self):
        frequency = self._get_save_reminder_frequency()
        time_span = self._get_save_reminder_interval(frequency)
        if time_span is None:
            return
        logger.info('Scheduling save reminder. frequency={} delay={}', frequency, time_span)
        self._tns_alarm_handle = alarms.add_alarm_real_time(self, time_span, self._save_reminder_alarm_callback, cross_zone=True)

    def _clear_save_reminder_alarm(self):
        if self._tns_alarm_handle is not None:
            alarms.cancel_alarm(self._tns_alarm_handle)
            self._tns_alarm_handle = None

    def _save_reminder_alarm_callback(self, _alarm_handle):
        self._tns_alarm_handle = None
        self._add_save_reminder_alarm()
        self._fire_save_reminder_loot()

    def _on_manual_save_complete(self):
        self._refresh_save_reminder_alarm()
        self._refresh_real_time_autosave_alarm()

    def _fire_save_reminder_loot(self):
        sim_info = services.active_sim_info()
        if sim_info is None:
            return
        resolver = SingleSimResolver(sim_info)
        if self.SAVE_REMINDER_LOOT is not None:
            self.SAVE_REMINDER_LOOT.apply_to_resolver(resolver)

    def _add_sim_time_autosave_alarm(self):
        frequency = self._get_autosave_sim_time_frequency()
        if frequency == AutoSaveSimTimeTimer.OFF:
            return
        if frequency == AutoSaveSimTimeTimer.DAILY:
            time_span = self._get_time_until_next_daily_midnight()
        elif frequency == AutoSaveSimTimeTimer.WEEKLY:
            time_span = self._get_time_until_next_weekly_midnight()
        else:
            return
        logger.info('Scheduling sim-time autosave. frequency={} delay={}', frequency, time_span)
        self._sim_time_autosave_alarm_handle = alarms.add_alarm(self, time_span, self._sim_time_autosave_alarm_callback, cross_zone=True)

    def _clear_sim_time_autosave_alarm(self):
        if self._sim_time_autosave_alarm_handle is not None:
            alarms.cancel_alarm(self._sim_time_autosave_alarm_handle)
            self._sim_time_autosave_alarm_handle = None

    def _get_time_until_next_daily_midnight(self):
        sim_now = services.time_service().sim_now
        midnight = create_date_and_time(hours=0)
        time_span = sim_now.time_till_next_day_time(midnight)
        if time_span == TimeSpan.ZERO:
            time_span += create_time_span(days=1)
        return time_span

    def _get_time_until_next_weekly_midnight(self):
        sim_now = services.time_service().sim_now
        sunday_midnight = create_date_and_time(days=self.WEEKLY_AUTOSAVE_DAY, hours=0)
        time_span = sim_now.time_to_week_time(sunday_midnight)
        if time_span.in_ticks() <= 0:
            time_span = TimeSpan(time_span.in_ticks() + sim_ticks_per_week())
        return time_span

    def _sim_time_autosave_alarm_callback(self, _alarm_handle):
        logger.info('Sim-time autosave alarm fired.')
        self._sim_time_autosave_alarm_handle = None
        self._add_sim_time_autosave_alarm()
        self._handle_due_autosave()

    def _handle_due_autosave(self):
        if self._autosave_waiting_for_unlock:
            return
        persistence_service = services.get_persistence_service()
        if persistence_service.is_save_locked():
            logger.warn('Autosave due while save is locked. Deferring.')
            self._defer_autosave_until_unlock()
            return
        self._request_autosave()

    def _defer_autosave_until_unlock(self):
        if self._autosave_waiting_for_unlock:
            logger.info('Autosave unlock callback already registered.')
            return
        self._autosave_waiting_for_unlock = True
        persistence_service = services.get_persistence_service()
        persistence_service.add_save_unlock_callback(self._on_autosave_unlocked)

    def _on_autosave_unlocked(self):
        if not self._autosave_waiting_for_unlock:
            return
        self._autosave_waiting_for_unlock = False
        self._request_autosave()

    def _clear_real_time_autosave_alarm(self):
        if self._real_time_autosave_alarm_handle is not None:
            alarms.cancel_alarm(self._real_time_autosave_alarm_handle)
            self._real_time_autosave_alarm_handle = None

    def _real_time_autosave_alarm_callback(self, _alarm_handle):
        logger.info('Real-time autosave alarm fired.')
        self._real_time_autosave_alarm_handle = None
        self._handle_due_autosave()
        if not self._autosave_waiting_for_unlock:
            logger.info('Re-arming real-time autosave after callback.')
            self._add_real_time_autosave_alarm()

    def _request_autosave(self):
        logger.info('Sending REQUEST_AUTOSAVE op to client.')
        msg = S4Common_pb2.BoolValue()
        msg.value = True
        Distributor.instance().add_op_with_no_owner(GenericProtocolBufferOp(DistributorOps_pb2.Operation.REQUEST_AUTOSAVE, msg))

    def _get_real_time_autosave_frequency(self) -> 'AutoSaveRealTimeFrequency':
        misc_options_service = services.misc_options_service()
        if misc_options_service is None:
            return AutoSaveRealTimeFrequency.SHORT
        frequency = clamp(AutoSaveRealTimeFrequency.OFF, misc_options_service.autosave_real_time_frequency, AutoSaveRealTimeFrequency.EXTRA_LONG)
        return AutoSaveRealTimeFrequency(frequency)

    def _get_real_time_autosave_interval(self, frequency) -> 'Optional[TimeSpan]':
        if frequency == AutoSaveRealTimeFrequency.OFF:
            return
        if frequency == AutoSaveRealTimeFrequency.SHORT:
            return clock.interval_in_real_minutes(self.REAL_TIME_AUTOSAVE_SHORT_INTERVAL_MINUTES)
        if frequency == AutoSaveRealTimeFrequency.LONG:
            return clock.interval_in_real_minutes(self.REAL_TIME_AUTOSAVE_LONG_INTERVAL_MINUTES)
        elif frequency == AutoSaveRealTimeFrequency.EXTRA_LONG:
            return clock.interval_in_real_minutes(self.REAL_TIME_AUTOSAVE_EXTRA_LONG_INTERVAL_MINUTES)

    def _get_autosave_sim_time_frequency(self):
        misc_options_service = services.misc_options_service()
        if misc_options_service is None:
            return AutoSaveSimTimeTimer.OFF
        frequency = clamp(AutoSaveSimTimeTimer.OFF, misc_options_service.autosave_sim_time_frequency, AutoSaveSimTimeTimer.WEEKLY)
        return AutoSaveSimTimeTimer(frequency)

    def _get_save_reminder_frequency(self):
        misc_options_service = services.misc_options_service()
        if misc_options_service is None:
            return SaveReminderFrequency.OFF
        frequency = clamp(SaveReminderFrequency.OFF, misc_options_service.save_reminder_frequency, SaveReminderFrequency.EXTRA_EXTRA_LONG)
        return SaveReminderFrequency(frequency)

    def _get_save_reminder_interval(self, frequency):
        if frequency == SaveReminderFrequency.OFF:
            return
        if frequency == SaveReminderFrequency.SHORT:
            return clock.interval_in_real_minutes(self.SAVE_REMINDER_SHORT_INTERVAL_MINUTES)
        if frequency == SaveReminderFrequency.LONG:
            return clock.interval_in_real_minutes(self.SAVE_REMINDER_LONG_INTERVAL_MINUTES)
        if frequency == SaveReminderFrequency.EXTRA_LONG:
            return clock.interval_in_real_minutes(self.SAVE_REMINDER_EXTRA_LONG_INTERVAL_MINUTES)
        elif frequency == SaveReminderFrequency.EXTRA_EXTRA_LONG:
            return clock.interval_in_real_minutes(self.SAVE_REMINDER_EXTRA_EXTRA_LONG_INTERVAL_MINUTES)

    def _refresh_autosave_alarms(self):
        self._clear_all_autosave_alarms()
        self._add_sim_time_autosave_alarm()
        self._add_real_time_autosave_alarm()

    def _refresh_save_reminder_alarm(self):
        self._clear_save_reminder_alarm()
        self._add_save_reminder_alarm()

    def _refresh_sim_time_autosave_alarm(self):
        self._clear_sim_time_autosave_alarm()
        self._add_sim_time_autosave_alarm()

    def _refresh_real_time_autosave_alarm(self):
        self._clear_real_time_autosave_alarm()
        self._add_real_time_autosave_alarm()

    def _is_build_buy_exit_autosave_enabled(self):
        misc_options_service = services.misc_options_service()
        if misc_options_service is None:
            return False
        return misc_options_service.autosave_on_build_buy_exit

    def _on_build_buy_exit(self):
        if not self._is_build_buy_exit_autosave_enabled():
            return
        self._handle_due_autosave()
