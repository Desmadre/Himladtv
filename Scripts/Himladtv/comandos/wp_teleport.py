import sims4.commands
import services
import sims
import traits.trait_tracker
from sims4.localization import _create_localized_string
from traits.trait_type import TraitType
from sims import sim_info, sim
from ui.ui_dialog_picker import SimPickerRow, UiSimPicker
from sims.sim_info_types import Age, Species
from sims4.math import Location, Transform
from routing import SurfaceIdentifier, SurfaceType
from objects.object_enums import ResetReason
from sims.sim_spawner import SimSpawner
from world.spawn_point import SpawnPointOption
from objects import ALL_HIDDEN_REASONS, ALL_HIDDEN_REASONS_EXCEPT_UNINITIALIZED, HiddenReasonFlag
import alarms
import clock
import random
import zone_types
with sims4.reload.protected(globals()):
    summoned_sims = []
    summoning_alarm_handle = None

def randomize_motive(stat_type, sim, min_value, max_value):
    if min_value is None or min_value < stat_type.min_value:
        min_value = stat_type.min_value
    if max_value is None or max_value > stat_type.max_value:
        max_value = stat_type.max_value
    random_value = random.uniform(min_value, max_value)
    sim.set_stat_value(stat_type, random_value)


def is_reaper(sim_info):
    for trait in sim_info.trait_tracker:
        if trait.guid64 == 16851:
            return True
    return False


def max_commodities(self):
    global summoning_alarm_handle, summoned_sims
    alarms.cancel_alarm(summoning_alarm_handle)
    summoning_alarm_handle = None
    for sim in summoned_sims:
        sim.sim_info.commodity_tracker.set_all_commodities_to_best_value(visible_only=True)
        sim.sim_info.singed = False
        for stat_type in tuple(sim.commodity_tracker):
            if not stat_type.is_visible:
                pass
            else:
                randomize_motive(stat_type, sim, 50, 90)
        sim.commodity_tracker.update_all_commodities()
    summoned_sims = []
    current_zone = services.current_zone()
    current_zone.unregister_callback(zone_types.ZoneState.SHUTDOWN_STARTED, remove_alarm)


def remove_alarm(*args):
    global summoning_alarm_handle, summoned_sims
    alarms.cancel_alarm(summoning_alarm_handle)
    summoning_alarm_handle = None
    summoned_sims = []
    current_zone = services.current_zone()
    current_zone.unregister_callback(zone_types.ZoneState.SHUTDOWN_STARTED, remove_alarm)


def perform_teleport(obj, sim_info):
    global summoning_alarm_handle
    orientation = obj._location.transform.orientation
    level = obj._location.level
    translation = obj._location.transform.translation
    pos = sims4.math.Vector3(translation.x, translation.y, translation.z)
    zone_id = services.current_zone_id()
    routing_surface = SurfaceIdentifier(zone_id, level, SurfaceType.SURFACETYPE_WORLD)
    location = Location(Transform(pos, orientation), routing_surface)
    obj.destroy()
    if sim_info.is_instanced():
        sim = sim_info.get_sim_instance()
        sim.reset(ResetReason.RESET_EXPECTED, None, 'Teleporting')
        sim.location = location
    else:
        sim = sim_info.get_sim_instance(allow_hidden_flags=ALL_HIDDEN_REASONS_EXCEPT_UNINITIALIZED)
        if sim is None:
            SimSpawner.spawn_sim(sim_info, sim_location=location, from_load=True, spawn_point_option=SpawnPointOption.SPAWN_SAME_POINT)
            sim = sim_info.get_sim_instance(allow_hidden_flags=ALL_HIDDEN_REASONS)
            sim.location = location
        if sim.has_hidden_flags(HiddenReasonFlag.RABBIT_HOLE):
            sim.show(HiddenReasonFlag.RABBIT_HOLE)
            sim.reset(ResetReason.RESET_EXPECTED, None, 'Teleporting')
            sim.location = location
    if sim_info.is_npc:
        role_tracker = sim.autonomy_component._role_tracker
        role_tracker.reset()
        situation_manager = services.get_zone_situation_manager()
        situation_manager.create_visit_situation(sim)
        if is_reaper(sim_info):
            guest_role = services.role_state_manager().get(15702040331093877765)
        else:
            guest_role = services.role_state_manager().get(15862)
        sim.add_role(guest_role)
        summoned_sims.append(sim)
        if summoning_alarm_handle is None:
            ts = clock.interval_in_sim_minutes(1)
            summoning_alarm_handle = alarms.add_alarm(perform_teleport, ts, max_commodities)
            current_zone = services.current_zone()
            current_zone.register_callback(zone_types.ZoneState.SHUTDOWN_STARTED, remove_alarm)


@sims4.commands.Command('htv.doteleport', command_type=sims4.commands.CommandType.Live)
def do_teleport(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().instanced_sims_gen():
        if not sim_info.age != Age.TODDLER:
            if sim_info.age != Age.CHILD:
                sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
        sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2017451797)
    localized_text = lambda **_: sims4.localization._create_localized_string(2126035897)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.dosummon', command_type=sims4.commands.CommandType.Live)
def do_summon(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 0 and sim_info.species == Species.HUMAN:
            if sim_info.age == Age.YOUNGADULT:
                sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
            elif sim_info.age == Age.ADULT:
                sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
            elif sim_info.age == Age.ELDER:
                sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.ghost.dosummon', command_type=sims4.commands.CommandType.Live)
def ImportGhost(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 1 and sim_info.species == Species.HUMAN:
            sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.ja.dosummon', command_type=sims4.commands.CommandType.Live)
def ImportYoungAdult(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 0 and sim_info.species == Species.HUMAN and sim_info.age == Age.YOUNGADULT:
            sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.adult.dosummon', command_type=sims4.commands.CommandType.Live)
def ImportAdult(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 0 and sim_info.species == Species.HUMAN and sim_info.age == Age.ADULT:
            sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.elder.dosummon', command_type=sims4.commands.CommandType.Live)
def ImportElder(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 0 and sim_info.species == Species.HUMAN and sim_info.age == Age.ELDER:
            sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.teen.dosummon', command_type=sims4.commands.CommandType.Live)
def ImportTeen(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 0 and sim_info.species == Species.HUMAN and sim_info.age == Age.TEEN:
            sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.child.dosummon', command_type=sims4.commands.CommandType.Live)
def ImportChild(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 0 and sim_info.species == Species.HUMAN and sim_info.age == Age.CHILD:
            sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()


@sims4.commands.Command('htv.toddler.dosummon', command_type=sims4.commands.CommandType.Live)
def ImportToddler(obj_id:int, _connection=None):
    client = services.client_manager().get_first_client()
    object_manager = services.object_manager()
    if obj_id not in object_manager:
        return
    obj = object_manager.get(obj_id)
    sim_ids = []
    for sim_info in services.sim_info_manager().get_all():
        trait_tracker = sim_info.trait_tracker
        traits = trait_tracker.get_traits_of_type(TraitType.GHOST)
        if len(traits) == 0 and sim_info.species == Species.HUMAN and sim_info.age == Age.TODDLER:
            sim_ids.append((sim_info.sim_id, sim_info.last_name, sim_info.first_name))
    sim_ids.sort(key=lambda s: s[2])
    sim_ids.sort(key=lambda s: s[1])

    def get_simpicker_results_callback(dialog):
        if not dialog.accepted:
            return
        result_tags = dialog.get_result_tags()
        sim_info = services.sim_info_manager().get(result_tags[0])
        perform_teleport(obj, sim_info)

    localized_title = lambda **_: sims4.localization._create_localized_string(2684924381)
    localized_text = lambda **_: sims4.localization._create_localized_string(2015225929)
    dialog = UiSimPicker.TunableFactory().default(client.active_sim, text=localized_text, title=localized_title, min_selectable=1, should_show_names=True, hide_row_description=False)
    for s in sim_ids:
        dialog.add_row(SimPickerRow(s[0], False, tag=s[0]))
    dialog.add_listener(get_simpicker_results_callback)
    dialog.show_dialog()

