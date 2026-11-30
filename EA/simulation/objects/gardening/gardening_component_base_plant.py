from __future__ import annotationsimport date_and_timefrom date_and_time import TimeSpan, DateAndTimefrom objects.components.spawner_component_enums import SpawnResultfrom objects.components.utils.enchantment_component import EnchantmentComponentfrom protocolbuffers import SimObjectAttributes_pb2 as protocolsfrom protocolbuffers import UI_pb2 as ui_protocolsfrom objects.gardening.gardening_component import _GardeningComponentfrom objects.gardening.gardening_tuning import GardeningTuningfrom objects.hovertip import TooltipFieldsfrom objects.components.types import ENCHANTMENT_COMPONENT, GARDENING_COMPONENT, STATE_COMPONENT, STATISTIC_COMPONENTimport servicesimport sims4.logfrom statistics.commodity import Commodityfrom typing import TYPE_CHECKINGif TYPE_CHECKING:
    from typing import *
    from objects.components.state import ObjectState, ObjectStateValue, StateComponent
    from zone import Zonelogger = sims4.log.Logger('Gardening', default_owner='swhitehurst')
class _GardeningBasePlantComponent(_GardeningComponent, component_name=GARDENING_COMPONENT, persistence_key=protocols.PersistenceMaster.PersistableData.GardeningComponent):

    @property
    def is_plant(self) -> 'bool':
        return True

    def on_add(self, *args, **kwargs) -> 'None':
        zone = services.current_zone()
        if not zone.is_zone_loading:
            gardening_service = services.get_gardening_service()
            gardening_service.add_gardening_object(self.owner)
        return super().on_add(*args, **kwargs)

    def on_remove(self, *_, **__) -> 'None':
        wisp_service = services.get_wisp_service()
        if wisp_service is not None:
            wisp_service.on_plant_removed(self.owner)
        gardening_service = services.get_gardening_service()
        gardening_service.remove_gardening_object(self.owner)

    def on_finalize_load(self):
        gardening_service = services.get_gardening_service()
        gardening_service.add_gardening_object(self.owner)
        self.spawn_fruits_for_time_passed_since_last_save()

    def on_location_changed(self, old_location):
        zone = services.current_zone()
        if not zone.is_zone_loading:
            gardening_service = services.get_gardening_service()
            gardening_service.move_gardening_object(self.owner)

    def on_state_changed(self, state:'ObjectState', old_value:'ObjectStateValue', new_value:'ObjectStateValue', from_init:'bool') -> 'None':
        self.update_hovertip()
        if GardeningTuning.is_enchanted(self.owner):
            if not self.owner.has_component(ENCHANTMENT_COMPONENT):
                self.owner.add_component(EnchantmentComponent(self.owner))
        elif self.owner.has_component(ENCHANTMENT_COMPONENT):
            self.owner.remove_component(ENCHANTMENT_COMPONENT)

    def _ui_metadata_gen(self) -> 'Generator[str, Any]':
        if not self.show_gardening_tooltip():
            self.owner.hover_tip = ui_protocols.UiObjectMetadata.HOVER_TIP_DISABLED
            return
        if self.show_gardening_details():
            if self.show_evolution_in_tooltip() and self.owner.has_state(GardeningTuning.EVOLUTION_STATE):
                state_value = self.owner.get_state(GardeningTuning.EVOLUTION_STATE)
                evolution_value = state_value.range.upper_bound
                yield ('evolution_progress', evolution_value)
            if GardeningTuning.SEASONAL_STATUS_STATE is not None and self.owner.has_state(GardeningTuning.SEASONAL_STATUS_STATE):
                seasonal_status_state_value = self.owner.get_state(GardeningTuning.SEASONAL_STATUS_STATE)
                if seasonal_status_state_value is not None:
                    yield (TooltipFields.season_text.name, seasonal_status_state_value.display_name)
                    active_seasons_text = GardeningTuning.get_active_seasons_text_from_plant(self.owner.default_definition)
                    if active_seasons_text:
                        yield (TooltipFields.active_seasons_text.name, active_seasons_text)
            if self.owner.has_state(GardeningTuning.QUALITY_STATE_VALUE):
                quality_state_value = self.owner.get_state(GardeningTuning.QUALITY_STATE_VALUE)
                if quality_state_value is not None:
                    quality_value = quality_state_value.value
                    yield ('quality', quality_value)
        yield from super()._ui_metadata_gen()

    def is_fruit_valid_in_current_states(self) -> 'bool':
        for state in GardeningTuning.FRUIT_STATES:
            if state is not None and self.owner.has_state(state):
                state_value = self.owner.get_state(state)
                if state_value not in GardeningTuning.FRUIT_STATES[state].states:
                    return False
        return True

    def spawn_fruits_for_time_passed_since_last_save(self) -> 'None':
        zone = services.current_zone()
        if zone is None or not zone.time_has_passed_in_world_since_zone_save():
            return
        if not self.is_fruit_valid_in_current_states():
            return
        spurt_state_info = GardeningTuning.GROWTH_SPURT_STATE_INFO
        if spurt_state_info is None or (spurt_state_info.state is None or spurt_state_info.on is None) or spurt_state_info.off is None:
            logger.warn('GardeningTuning.GROWTH_SPURT_STATE_INFO is missing tuned fields {0}', spurt_state_info)
            return
        if not self.owner.has_state(spurt_state_info.state):
            return
        statistic_comp = self.owner.get_component(STATISTIC_COMPONENT)
        if statistic_comp is None:
            return
        fruit_spawn_commodity = statistic_comp.get_stat_instance(GardeningTuning.FRUIT_SPAWN_COMMODITY)
        if fruit_spawn_commodity is None:
            logger.error('fruit_spawn_commodity is missing for {0}', self.owner)
            return
        interval_start = zone.time_of_last_save()
        interval_end = interval_start + zone.time_elapsed_since_last_save()
        eligible_growth_minutes = self._calculate_eligible_growth_minutes(interval_start, interval_end)
        if eligible_growth_minutes <= 0:
            return
        state_component = self.owner.get_component(STATE_COMPONENT)
        try:
            state_component.set_state(spurt_state_info.state, spurt_state_info.on)
        except KeyError:
            logger.error('{0} failed to change to Spurt On state for fixup', self)
        growth_timespan = date_and_time.create_time_span(minutes=eligible_growth_minutes)
        value_to_converge = abs(fruit_spawn_commodity.get_value() - fruit_spawn_commodity.convergence_value)
        total_change = abs(growth_timespan.in_real_world_seconds()*fruit_spawn_commodity.get_change_rate())
        fruit_spawn_count = int(total_change/value_to_converge) if value_to_converge > 0 else 0
        if fruit_spawn_count == 0:
            fruit_spawn_commodity.add_value(total_change, from_load=True)
        else:
            for i in range(fruit_spawn_count):
                result = self.owner.force_spawn_object()
                if result not in (SpawnResult.SUCCESS, SpawnResult.FAILED_BY_CHANCE):
                    if result != SpawnResult.FAILED_BY_LIMIT:
                        logger.warn('fixup for zone failed with reason {0} on {1}', result, self.owner)
                    break
        try:
            state_component.set_state(spurt_state_info.state, spurt_state_info.off)
        except KeyError:
            logger.error('{0} failed to change to Spurt Off state for fixup', self)

    @staticmethod
    def _get_growth_spurt_windows_from_time_of_day() -> 'list[tuple[int, int]]':
        return GardeningTuning.GROWTH_SPURT_STATE_INFO.growth_time_windows

    def _calculate_eligible_growth_minutes(self, interval_start:'DateAndTime', interval_end:'DateAndTime') -> 'int':
        spurt_windows = self._get_growth_spurt_windows_from_time_of_day()
        if not spurt_windows:
            return 0
        total_minutes = 0
        for (window_start, window_end) in self._iter_daily_window_overlaps(interval_start, interval_end, spurt_windows):
            total_minutes += (window_end - window_start).in_minutes()
        return total_minutes

    @staticmethod
    def _iter_daily_window_overlaps(interval_start:'DateAndTime', interval_end:'DateAndTime', windows:'list[tuple[int, int]]') -> 'Iterator[DateAndTime, DateAndTime]':
        one_day = date_and_time.create_time_span(days=1)
        base_day = int(interval_start.absolute_days())
        for (start_hour, end_hour) in windows:
            window_start = date_and_time.create_date_and_time(days=base_day, hours=start_hour)
            window_end = date_and_time.create_date_and_time(days=base_day, hours=end_hour)
            window_end += one_day
            while not end_hour <= start_hour or window_end <= interval_start:
                window_start += one_day
                window_end += one_day
            overlap_start = interval_start if interval_start > window_start else window_start
            overlap_end = interval_end if interval_end < window_end else window_end
            if overlap_start < overlap_end:
                yield (overlap_start, overlap_end)
            window_start += one_day
            window_end += one_day
